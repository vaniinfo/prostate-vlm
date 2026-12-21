"""Standardized examination-level data contract (Phase 2, docs/DATA_CONTRACT.md).

One :class:`ExamRecord` per MRI examination. Dataset adapters (e.g.
:mod:`prostate_vlm.data.picai`) fill it from the source files; nothing
downstream reads dataset-specific files directly.

Rules encoded here:

* **No inferred labels.** A value the source does not provide is ``None`` and
  its ``*_status`` field says why (``not_reported``, ``not_identified_on_mri``,
  ``not_sampled`` ...). ``None`` never means "negative".
* **Radiology vs pathology.** PI-RADS (a radiologist's suspicion score) and
  ISUP/Gleason (histopathology) live in separate fields with separate sources.
* **Provenance.** Every label and annotation carries where it came from.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Iterator
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any

CONTRACT_VERSION = "1.1"

# Status vocabularies (closed sets; validated in ExamRecord.validate).
VALUE_STATUS = {
    "reported",  # value present in the source
    "not_reported",  # source has the field but it is empty for this exam
    "not_identified_on_mri",  # lesion found on histopathology only (PI-RADS N/A)
    "not_sampled",  # lesion seen on MRI but not biopsied/graded (GS N/A)
    "not_available_in_dataset",  # dataset never provides this field
}
LABEL_PROVENANCE = {
    "histopathology",  # ISUP/Gleason from biopsy or prostatectomy
    "mri_negative_no_histopathology",  # negative by MRI (PI-RADS <= 2) without tissue
    "unknown",
}
ANNOTATION_ORIGIN = {"human_expert", "ai_model"}


@dataclass
class SequenceRecord:
    """One MRI series of an examination."""

    sequence: str  # canonical name, see prostate_vlm.data.sequences
    path: str  # relative to the dataset raw root (never absolute in reports)
    identified_by: str  # "filename_convention" | "dicom_header"
    size_xyz: list[int] | None = None
    spacing_xyz: list[float] | None = None
    origin: list[float] | None = None
    direction: list[float] | None = None
    orientation: str | None = None
    oblique_deg: float | None = None
    pixel_type: str | None = None
    file_sha256: str | None = None
    readable: bool | None = None
    error: str | None = None


@dataclass
class AnnotationRecord:
    """A segmentation file associated with an examination."""

    kind: str  # "lesion_mask" | "gland_mask" | "zonal_mask"
    path: str
    source: str  # e.g. "picai_labels/human_expert/resampled"
    origin: str  # "human_expert" | "ai_model"
    label_semantics: str  # how voxel values map to meaning
    reference_sequence: str | None = None  # grid the mask was drawn/resampled on, if known
    size_xyz: list[int] | None = None
    spacing_xyz: list[float] | None = None
    matches_reference_grid: bool | None = None


@dataclass
class ClinicalLesion:
    """A lesion as listed in the clinical table (marksheet), *without* location.

    Source tables list lesions by index; they do not say which mask component
    (if any) a row corresponds to. That link is never inferred.
    """

    index: int
    pirads: int | None
    pirads_status: str
    gleason: str | None  # e.g. "3+4"; "0+0" = benign as recorded in the source
    gleason_status: str
    isup: int | None  # 0 = benign / no cancer as recorded in the source
    isup_status: str
    # A suspicion score on a scale that is NOT PI-RADS (e.g. UCLA 1-5). Never
    # copied into ``pirads``.
    other_score: int | None = None
    other_score_scale: str | None = None
    roi_volume_ml: float | None = None
    notes: list[str] = field(default_factory=list)


@dataclass
class MaskLesion:
    """A connected component of a lesion mask (has location, no PI-RADS)."""

    component: int
    label_value: int  # raw voxel value
    label_meaning: str  # e.g. "ISUP 3" or "ISUP >= 2 (binary)"
    n_voxels: int
    volume_ml: float
    centroid_mm: list[float]  # physical (LPS) coordinates
    bbox_zyx: list[int]  # [z0, y0, x0, z1, y1, x1] (exclusive ends) on the mask grid


@dataclass
class ExamRecord:
    """Standardized record of one MRI examination."""

    dataset: str
    patient_id: str
    exam_id: str
    contract_version: str = CONTRACT_VERSION
    center: str | None = None
    exam_date: str | None = None  # as given by the source (may be shifted/anonymized)
    sequences: dict[str, SequenceRecord] = field(default_factory=dict)
    # Scanner / protocol facts read from headers (vendor, model, field strength,
    # 2D/3D, series description ...). Empty if the format carries none (PI-CAI .mha).
    acquisition: dict[str, Any] = field(default_factory=dict)
    missing_sequences: list[str] = field(default_factory=list)
    annotations: list[AnnotationRecord] = field(default_factory=list)
    # Clinical covariates (None + status when absent; never imputed)
    age: float | None = None
    psa: float | None = None
    psa_status: str = "not_reported"
    psad: float | None = None
    psad_status: str = "not_reported"
    prostate_volume_ml: float | None = None
    prostate_volume_status: str = "not_reported"
    # Radiology (suspicion) -- not pathology
    lesions: list[ClinicalLesion] = field(default_factory=list)
    max_pirads: int | None = None
    # Pathology / reference standard
    histopath_type: str | None = None  # e.g. "MRBx", "SysBx+MRBx", "RP"; None = no tissue
    case_isup: int | None = None
    case_cspca: bool | None = None  # derived: ISUP >= 2 (definition stored below)
    cspca_definition: str | None = None
    label_provenance: str = "unknown"
    # Spatial lesion annotations
    mask_lesions: list[MaskLesion] = field(default_factory=list)
    lesion_mask_source: str | None = None
    # Quality
    qa_flags: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def key(self) -> str:
        return f"{self.dataset}:{self.patient_id}:{self.exam_id}"

    def validate(self) -> list[str]:
        """Return a list of contract violations (empty if valid)."""
        problems: list[str] = []
        if not self.patient_id or not self.exam_id:
            problems.append("missing patient_id or exam_id")
        if self.label_provenance not in LABEL_PROVENANCE:
            problems.append(f"label_provenance {self.label_provenance!r} not in vocabulary")
        for name in ("psa_status", "psad_status", "prostate_volume_status"):
            if getattr(self, name) not in VALUE_STATUS:
                problems.append(f"{name}={getattr(self, name)!r} not in vocabulary")
        for les in self.lesions:
            for st in (les.pirads_status, les.gleason_status, les.isup_status):
                if st not in VALUE_STATUS:
                    problems.append(f"lesion {les.index}: status {st!r} not in vocabulary")
            if (les.pirads is None) == (les.pirads_status == "reported"):
                problems.append(f"lesion {les.index}: pirads/status inconsistent")
            if les.pirads is not None and not 1 <= les.pirads <= 5:
                problems.append(f"lesion {les.index}: PI-RADS {les.pirads} out of range")
            if les.isup is not None and not 0 <= les.isup <= 5:
                problems.append(f"lesion {les.index}: ISUP {les.isup} out of range")
        for ann in self.annotations:
            if ann.origin not in ANNOTATION_ORIGIN:
                problems.append(f"annotation origin {ann.origin!r} not in vocabulary")
        if self.case_cspca is not None and self.cspca_definition is None:
            problems.append("case_cspca set without cspca_definition")
        if self.case_cspca is not None and self.case_isup is not None:
            if self.case_cspca != (self.case_isup >= 2):
                problems.append(
                    f"case_cspca={self.case_cspca} inconsistent with case_isup={self.case_isup}"
                )
        if self.label_provenance == "histopathology" and not self.histopath_type:
            problems.append("histopathology provenance without histopath_type")
        return problems

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> ExamRecord:
        d = dict(d)
        d["sequences"] = {k: SequenceRecord(**v) for k, v in d.get("sequences", {}).items()}
        d["annotations"] = [AnnotationRecord(**a) for a in d.get("annotations", [])]
        d["lesions"] = [ClinicalLesion(**x) for x in d.get("lesions", [])]
        d["mask_lesions"] = [MaskLesion(**x) for x in d.get("mask_lesions", [])]
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in d.items() if k in known})


def write_records(records: Iterable[ExamRecord], path: str | Path) -> Path:
    """Write records as JSON Lines (one exam per line)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r.to_dict(), ensure_ascii=False) + "\n")
    return path


def read_records(path: str | Path) -> Iterator[ExamRecord]:
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield ExamRecord.from_dict(json.loads(line))


def contract_field_table() -> list[tuple[str, str]]:
    """(field, type) pairs of ExamRecord, used to keep docs/DATA_CONTRACT.md in sync."""
    return [(f.name, str(f.type)) for f in fields(ExamRecord)]
