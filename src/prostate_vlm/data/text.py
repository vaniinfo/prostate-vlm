"""Annotation-derived clinical text (Track B1). Schema: docs/ANNOTATION_TEXT_SCHEMA.md.

This module turns verified, structured dataset annotations into short
standardized sentences. It is **not** a radiology report generator and its
output must always be called *annotation-derived clinical text*.

Guarantees:

* Every statement records the contract fields it was generated from
  (``source_fields``) and the kind of evidence (radiology / pathology /
  clinical / expert mask).
* Only concepts present in the record are expressed. Imaging features the
  datasets do not annotate (T2 hypointensity, restricted diffusion,
  enhancement, extraprostatic extension, zone unless annotated, ...) are never
  produced -- see :data:`NOT_REPRESENTABLE`.
* Missing information is said to be *not available*, never turned into a
  negative finding.
* PI-RADS sentences and pathology sentences are separate statements.
* Paraphrases of the same facts share a ``canonical_key`` so that clinically
  equivalent descriptions can be treated as positives (multi-positive /
  supervised contrastive losses) rather than as negatives.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from typing import Any

from prostate_vlm.data.contract import ExamRecord

SCHEMA_VERSION = "b1-0.1"
LABEL_NAME = "annotation-derived clinical text"

#: Concepts that can be expressed from PI-CAI public annotations.
REPRESENTABLE = {
    "sequences_available": "which bpMRI sequences exist (file convention)",
    "max_pirads": "highest routine-practice PI-RADS of reported MRI lesions (radiology)",
    "n_mri_lesions": "number of lesions listed in the clinical table (radiology)",
    "lesion_pirads": "PI-RADS per listed lesion (radiology)",
    "lesion_histopathology_only": "a lesion found on histopathology but not seen on MRI",
    "lesion_other_score": "suspicion score on a non-PI-RADS scale, named explicitly (e.g. UCLA)",
    "histopath_type": "tissue sampling procedure (biopsy type / prostatectomy)",
    "case_isup": "highest ISUP grade group of the exam (pathology)",
    "cspca": "clinically significant cancer by the dataset definition (derived label)",
    "n_mask_lesions": "number of expert-delineated csPCa lesions (expert mask)",
    "mask_lesion_volume": "volume of each delineated lesion (measured from expert mask)",
    "psa": "PSA as stated in the source report field (clinical)",
    "psad": "PSA density as stated in the source (clinical)",
    "prostate_volume": "prostate volume as stated in the source (clinical)",
    "age": "patient age (clinical)",
}

#: Concepts that must NOT be generated from PI-CAI public annotations.
NOT_REPRESENTABLE = {
    "t2_signal": "T2 hypo/hyperintensity is not annotated",
    "diffusion_restriction": "restricted diffusion / ADC value judgement is not annotated",
    "enhancement": "no DCE in PI-CAI; enhancement is not annotated",
    "extraprostatic_extension": "EPE/ECE is not annotated",
    "seminal_vesicle_invasion": "not annotated",
    "lesion_zone": "PZ/TZ of a lesion is not annotated by experts (only AI zonal masks)",
    "lesion_side_sector": "PI-RADS sector map is not provided",
    "lesion_size_on_report": "reported lesion diameter is not provided",
    "lesion_to_table_link": "which mask component matches which marksheet lesion is unknown",
}

TEXT_VARIANTS = ("full", "target_free", "radiology_only")
#: Concepts removed in the ``target_free`` variant (= B1-noTarget in
#: docs/EXPERIMENTAL_DESIGN.md 3.1): the outcome (csPCa/ISUP), anything revealing
#: whether or how tissue was sampled, expert csPCa masks, and **suspicion scores**
#: (PI-RADS / UCLA), which are strongly correlated with the outcome.
TARGET_CONCEPTS = {
    "case_isup",
    "cspca",
    "n_mask_lesions",
    "mask_lesion_volume",
    "histopath_type",
    "lesion_histopathology_only",
    "max_pirads",
    "lesion_pirads",
    "lesion_other_score",
}
PATHOLOGY_CONCEPTS = {"case_isup", "cspca", "histopath_type", "lesion_histopathology_only"}

_HISTO = {
    "MRBx": "MRI-targeted biopsy",
    "SysBx": "systematic biopsy",
    "SysBx+MRBx": "systematic and MRI-targeted biopsy",
    "RP": "radical prostatectomy",
}

# Paraphrase templates. Several templates per concept give clinically
# equivalent wordings; all share the concept/value canonical form.
TEMPLATES: dict[str, list[str]] = {
    "sequences_available": [
        "Biparametric MRI with {value}.",
        "Available sequences: {value}.",
    ],
    "n_mri_lesions_zero": [
        "No suspicious lesion was listed on MRI.",
        "The MRI assessment listed no suspicious lesion.",
    ],
    "n_mri_lesions": [
        "{value} lesion(s) listed on MRI.",
        "The MRI assessment listed {value} lesion(s).",
    ],
    "max_pirads": [
        "Highest PI-RADS score: {value}.",
        "Maximum radiologist PI-RADS assessment: {value}.",
    ],
    "lesion_pirads": [
        "MRI lesion {index}: PI-RADS {value}.",
        "Lesion {index} on MRI was scored PI-RADS {value}.",
    ],
    "lesion_pirads_not_on_mri": [
        "Lesion {index} was found on histopathology but was not identified on MRI.",
    ],
    "histopath_type": [
        "Tissue was obtained by {value}.",
        "Histopathology from {value}.",
    ],
    "histopath_none": [
        "No tissue sampling was performed.",
        "No biopsy or prostatectomy was recorded.",
    ],
    "case_isup": [
        "Highest ISUP grade group on histopathology: {value}.",
        "Histopathology grade group (ISUP): {value}.",
    ],
    "case_isup_benign": [
        "Histopathology showed no cancer (ISUP 0).",
        "No cancer on histopathology.",
    ],
    "cspca_true": [
        "Clinically significant prostate cancer present (ISUP 2 or higher).",
        "csPCa: present.",
    ],
    "cspca_false_histo": [
        "No clinically significant prostate cancer on histopathology.",
        "csPCa: absent (histopathology).",
    ],
    "cspca_false_mri": [
        "No clinically significant prostate cancer by MRI assessment (no histopathology).",
        "csPCa: absent (MRI-negative, not biopsied).",
    ],
    "n_mask_lesions": [
        "{value} expert-delineated csPCa lesion(s).",
        "Expert annotation outlines {value} csPCa lesion(s).",
    ],
    "mask_lesion_volume": [
        "Delineated lesion {index} volume: {value} mL.",
    ],
    "psa": ["PSA {value} ng/mL.", "Serum PSA: {value} ng/mL."],
    "psad": ["PSA density {value} ng/mL/mL.", "PSA density: {value}."],
    "prostate_volume": ["Prostate volume {value} mL.", "Gland volume: {value} mL."],
    "age": ["Age {value} years.", "Patient age: {value}."],
    "lesion_other_score": [
        "MRI target {index}: {scale} suspicion score {value}.",
        "Target {index} on MRI was scored {value} on the {scale} scale.",
    ],
    "not_available": ["{label} not available."],
}


@dataclass
class Statement:
    concept: str
    value: Any
    text: str
    evidence: str  # radiology | pathology | clinical | expert_mask | acquisition
    source_fields: list[str]
    status: str = "reported"  # reported | not_available

    def canonical(self) -> tuple[str, str]:
        return (self.concept, json.dumps(self.value, sort_keys=True))


@dataclass
class AnnotationText:
    exam_key: str
    variant: str
    statements: list[Statement]
    schema_version: str = SCHEMA_VERSION
    label: str = LABEL_NAME
    meta: dict[str, Any] = field(default_factory=dict)

    @property
    def text(self) -> str:
        return " ".join(s.text for s in self.statements)

    @property
    def canonical_key(self) -> str:
        """Same facts -> same key, whatever the wording or statement order."""
        payload = json.dumps(sorted(s.canonical() for s in self.statements))
        return hashlib.sha256(payload.encode()).hexdigest()[:16]

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["text"] = self.text
        d["canonical_key"] = self.canonical_key
        return d


def _pick(key: str, rng_state: int, **kw) -> str:
    options = TEMPLATES[key]
    return options[rng_state % len(options)].format(**kw)


def _fmt(x: float) -> str:
    return f"{x:g}"


def generate(
    rec: ExamRecord,
    variant: str = "full",
    template_seed: int = 0,
    include_clinical: bool = True,
    include_missing: bool = True,
) -> AnnotationText:
    """Generate annotation-derived text for one exam.

    Args:
        variant: ``full`` (all representable concepts; B1-full, leakage upper
            bound), ``target_free`` (drops outcome, sampling, expert-mask and
            suspicion-score statements; B1-noTarget, the main Study 2
            condition), ``radiology_only`` (acquisition + MRI lesion listing
            with PI-RADS/UCLA scores; for a "radiology text" comparison).
        template_seed: selects paraphrase templates (same facts, different words).
        include_missing: emit "X not available" for clinical fields that are
            missing, instead of silently omitting them.
    """
    if variant not in TEXT_VARIANTS:
        raise ValueError(f"variant must be one of {TEXT_VARIANTS}")
    s: list[Statement] = []
    k = template_seed

    def add(concept, fact, key, evidence, fields, status="reported", **kw):
        if variant == "target_free" and concept in TARGET_CONCEPTS:
            return
        if variant == "radiology_only" and evidence not in ("radiology", "acquisition"):
            return
        s.append(Statement(concept, fact, _pick(key, k, **kw), evidence, fields, status))

    seq_present = [q for q in ("T2W", "HBV", "ADC") if q in rec.sequences]
    if seq_present:
        names = {"T2W": "axial T2-weighted", "HBV": "high b-value DWI", "ADC": "ADC map"}
        add(
            "sequences_available",
            seq_present,
            "sequences_available",
            "acquisition",
            ["sequences"],
            value=", ".join(names[q] for q in seq_present),
        )

    # Radiology (PI-RADS) -- never mixed with pathology in one sentence.
    on_mri = [les for les in rec.lesions if les.pirads is not None]
    scored = [les for les in rec.lesions if les.other_score is not None]
    if scored:  # non-PI-RADS scale (e.g. UCLA): named, never converted to PI-RADS
        add(
            "n_mri_lesions",
            len(scored),
            "n_mri_lesions",
            "radiology",
            ["lesions"],
            value=len(scored),
        )
        for les in scored:
            scale = (les.other_score_scale or "other").split(" (")[0]
            add(
                "lesion_other_score",
                [les.index + 1, scale, les.other_score],
                "lesion_other_score",
                "radiology",
                [f"lesions[{les.index}].other_score"],
                index=les.index + 1,
                value=les.other_score,
                scale=scale,
            )
    elif not rec.lesions:
        add("n_mri_lesions", 0, "n_mri_lesions_zero", "radiology", ["lesions"])
    else:
        add(
            "n_mri_lesions",
            len(on_mri),
            "n_mri_lesions",
            "radiology",
            ["lesions"],
            value=len(on_mri),
        )
        if rec.max_pirads is not None:
            add(
                "max_pirads",
                rec.max_pirads,
                "max_pirads",
                "radiology",
                ["max_pirads"],
                value=rec.max_pirads,
            )
        for les in rec.lesions:
            if les.pirads is not None:
                add(
                    "lesion_pirads",
                    [les.index + 1, les.pirads],
                    "lesion_pirads",
                    "radiology",
                    [f"lesions[{les.index}].pirads"],
                    index=les.index + 1,
                    value=les.pirads,
                )
            elif les.pirads_status == "not_identified_on_mri":
                # Reveals a histopathology finding -> pathology evidence, target concept.
                add(
                    "lesion_histopathology_only",
                    les.index + 1,
                    "lesion_pirads_not_on_mri",
                    "pathology",
                    [f"lesions[{les.index}].pirads_status"],
                    index=les.index + 1,
                )

    # Pathology
    if rec.histopath_type:
        add(
            "histopath_type",
            rec.histopath_type,
            "histopath_type",
            "pathology",
            ["histopath_type"],
            value=_HISTO.get(rec.histopath_type, rec.histopath_type),
        )
        if rec.case_isup is not None:
            if rec.case_isup == 0:
                add("case_isup", 0, "case_isup_benign", "pathology", ["case_isup"])
            else:
                add(
                    "case_isup",
                    rec.case_isup,
                    "case_isup",
                    "pathology",
                    ["case_isup"],
                    value=rec.case_isup,
                )
    elif rec.label_provenance == "mri_negative_no_histopathology":
        add("histopath_type", None, "histopath_none", "pathology", ["histopath_type"])
    if rec.case_cspca is True:
        add("cspca", True, "cspca_true", "pathology", ["case_cspca", "cspca_definition"])
    elif rec.case_cspca is False:
        key = "cspca_false_histo" if rec.histopath_type else "cspca_false_mri"
        add(
            "cspca",
            [False, rec.label_provenance],
            key,
            "pathology",
            ["case_cspca", "label_provenance"],
        )

    # Expert lesion masks (spatial annotation; volume is measured, not reported)
    if rec.lesion_mask_source and "human_expert" in rec.lesion_mask_source:
        add(
            "n_mask_lesions",
            len(rec.mask_lesions),
            "n_mask_lesions",
            "expert_mask",
            ["mask_lesions"],
            value=len(rec.mask_lesions),
        )
        for m in rec.mask_lesions:
            add(
                "mask_lesion_volume",
                [m.component + 1, round(m.volume_ml, 2)],
                "mask_lesion_volume",
                "expert_mask",
                [f"mask_lesions[{m.component}].volume_ml"],
                index=m.component + 1,
                value=_fmt(round(m.volume_ml, 2)),
            )

    # Clinical covariates (as stated in the source; never imputed)
    if include_clinical:
        for concept, attr, status_attr, label in (
            ("psa", "psa", "psa_status", "PSA"),
            ("psad", "psad", "psad_status", "PSA density"),
            ("prostate_volume", "prostate_volume_ml", "prostate_volume_status", "Prostate volume"),
        ):
            val = getattr(rec, attr)
            if val is not None:
                add(concept, val, concept, "clinical", [attr], value=_fmt(val))
            elif include_missing:
                add(
                    concept,
                    None,
                    "not_available",
                    "clinical",
                    [status_attr],
                    status="not_available",
                    label=label,
                )
        if rec.age is not None:
            add("age", rec.age, "age", "clinical", ["age"], value=_fmt(rec.age))

    return AnnotationText(rec.key, variant, s, meta={"template_seed": template_seed})


def find_equivalence_groups(texts: list[AnnotationText]) -> dict[str, list[str]]:
    """canonical_key -> exam keys sharing identical facts (potential false
    negatives for InfoNCE; use as multi-positive groups)."""
    groups: dict[str, list[str]] = {}
    for t in texts:
        groups.setdefault(t.canonical_key, []).append(t.exam_key)
    return groups


def duplicate_text_stats(texts: list[AnnotationText]) -> dict[str, Any]:
    """How repetitive is the corpus? (exact string and canonical duplicates)."""
    exact: dict[str, int] = {}
    for t in texts:
        exact[t.text] = exact.get(t.text, 0) + 1
    groups = find_equivalence_groups(texts)
    sizes = sorted((len(v) for v in groups.values()), reverse=True)
    n = len(texts)
    return {
        "n_texts": n,
        "n_unique_strings": len(exact),
        "n_canonical_groups": len(groups),
        "largest_group": sizes[0] if sizes else 0,
        "share_in_groups_gt1": round(sum(s for s in sizes if s > 1) / n, 4) if n else 0.0,
    }
