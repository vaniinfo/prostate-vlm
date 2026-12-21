"""MRI sequence identification.

Order of evidence (docs/ARCHITECTURE.md §4): dataset naming conventions first,
DICOM header text second. Ambiguous series are *flagged*, never guessed: the
result then has ``sequence = UNKNOWN`` and a reason.

Canonical sequence names used throughout the project:

========  =====================================================================
``T2W``   axial T2-weighted
``T2W_SAG`` / ``T2W_COR``  sagittal / coronal T2-weighted
``HBV``   high b-value diffusion-weighted image (b >= ~800 s/mm^2; PI-CAI: >= 1000)
``DWI``   diffusion-weighted image whose b-value is low or unknown
``ADC``   apparent diffusion coefficient map (quantitative, typically 1e-6 mm^2/s)
``DCE``   dynamic contrast-enhanced
========  =====================================================================
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

T2W = "T2W"
T2W_SAG = "T2W_SAG"
T2W_COR = "T2W_COR"
HBV = "HBV"
DWI = "DWI"
ADC = "ADC"
DCE = "DCE"
UNKNOWN = "UNKNOWN"

#: Biparametric MRI core sequences (no contrast). PI-CAI guarantees all three.
BPMRI = (T2W, HBV, ADC)

#: PI-CAI filename suffix -> canonical sequence (from the dataset README, Zenodo 6624726).
PICAI_SUFFIX_MAP = {
    "t2w": T2W,
    "hbv": HBV,
    "adc": ADC,
    "sag": T2W_SAG,
    "cor": T2W_COR,
}

_PICAI_NAME = re.compile(r"^(?P<patient>\d+)_(?P<study>\d+)_(?P<suffix>[a-z0-9]+)\.mha$")


@dataclass(frozen=True)
class SequenceMatch:
    sequence: str
    source: str  # "filename_convention" | "dicom_header" | "none"
    reason: str

    @property
    def ambiguous(self) -> bool:
        return self.sequence == UNKNOWN


def parse_picai_filename(path: str | Path) -> tuple[str, str, SequenceMatch] | None:
    """Parse ``<patient>_<study>_<suffix>.mha``. Returns ``None`` if the name does
    not follow the convention."""
    m = _PICAI_NAME.match(Path(path).name)
    if not m:
        return None
    suffix = m["suffix"]
    seq = PICAI_SUFFIX_MAP.get(suffix)
    match = (
        SequenceMatch(seq, "filename_convention", f"PI-CAI suffix '_{suffix}'")
        if seq
        else SequenceMatch(UNKNOWN, "none", f"unrecognised PI-CAI suffix '_{suffix}'")
    )
    return m["patient"], m["study"], match


# DICOM header heuristics. Text is lower-cased and "_"/"-" become spaces, so
# word boundaries work for names such as "AX_T2" or "..._std_ADC_DFC".
_ADC_PAT = re.compile(r"\badc\b|apparent diffusion|\bdadc\b")
_DWI_PAT = re.compile(
    r"\bs?dwi\b|\bedwi\b|diffusion|\bdiff\b|advdiff|\bep2d\b|\bresolve\b|\btrace\w*"
    r"|\bcalc bval\w*|\bbval\b|b ?value"
)
_T2_PAT = re.compile(r"\bt2\b|\bt2w\b|\btse\b|\bspc\b|\bspace\b|\bfse\b|\bblade\b")
_DCE_PAT = re.compile(r"\bdce\b|dynamic|perfusion|\bvibe\b|\btwist\b|\bdyn\b|ktrans")
_EXCLUDE_PAT = re.compile(r"localizer|scout|survey|\bloc\b|calibration|\bt1\b|\bt1w\b|\bpd\b")
# b-values written in descriptions: "b1400", "1400bval", "b value 1400", "b-1500"
_BVAL_PATS = [
    re.compile(r"\bb ?(\d{3,4})\b"),
    re.compile(r"\b(\d{3,4}) ?bval"),
    re.compile(r"b ?value ?(\d{3,4})\b"),
]


def _norm(text: str) -> str:
    return re.sub(r"[_\-]+", " ", text.lower())


def b_values_in_text(text: str) -> list[int]:
    """b-values mentioned in a description (``b0_100_400_800`` gives []: a list
    of acquired b-values without a 'b' prefix on each is not parsed)."""
    t = _norm(text)
    found = {int(m) for pat in _BVAL_PATS for m in pat.findall(t)}
    return sorted(found)


def _plane_from_iop(iop: list[float] | None) -> str | None:
    """Acquisition plane from ImageOrientationPatient (row, column cosines)."""
    if not iop or len(iop) != 6:
        return None
    import numpy as np

    row, col = np.asarray(iop[:3], float), np.asarray(iop[3:], float)
    normal = np.abs(np.cross(row, col))
    axis = int(np.argmax(normal))
    if normal[axis] < 0.8:  # > ~37 deg from any plane: treat as oblique
        return "oblique"
    return ("sagittal", "coronal", "axial")[axis]


def identify_from_dicom(
    series_description: str = "",
    protocol_name: str = "",
    sequence_name: str = "",
    image_type: str | list[str] = "",
    b_value: float | None = None,
    image_orientation: list[float] | None = None,
    hb_threshold: float = 800.0,
) -> SequenceMatch:
    """Classify a DICOM series from header fields.

    Order of evidence: (1) ``ImageType`` values ``ADC`` / ``CALC_BVALUE`` /
    ``TRACEW`` (written by the scanner), (2) description/protocol text patterns,
    (3) b-value from the DiffusionBValue tag, else from the description.
    Conservative: if text patterns of more than one sequence family match, or
    none do, the series is flagged ``UNKNOWN``.
    """
    if isinstance(image_type, list | tuple):
        image_type = "\\".join(str(x) for x in image_type)
    itype = {t.strip().upper() for t in image_type.replace("\\", "|").split("|") if t.strip()}
    text = _norm(" | ".join([series_description, protocol_name, sequence_name]))
    plane = _plane_from_iop(image_orientation)

    if "ADC" in itype:
        return SequenceMatch(ADC, "dicom_header", "ImageType contains ADC")
    if "CALC_BVALUE" in itype:
        return SequenceMatch(HBV, "dicom_header", "ImageType CALC_BVALUE (scanner-computed high b)")

    if _EXCLUDE_PAT.search(text) and not (_ADC_PAT.search(text) or _DWI_PAT.search(text)):
        return SequenceMatch(UNKNOWN, "dicom_header", f"excluded series type: {text!r}")

    def _families(t: str) -> list[str]:
        is_adc = bool(_ADC_PAT.search(t))
        fam = {
            ADC: is_adc,
            DWI: (bool(_DWI_PAT.search(t)) or "TRACEW" in itype or "DIFFUSION" in itype)
            and not is_adc,
            T2W: bool(_T2_PAT.search(t)),
            DCE: bool(_DCE_PAT.search(t)),
        }
        return [k for k, v in fam.items() if v]

    # The series description describes this series; the protocol name often
    # names the whole exam (e.g. "DYNAMIC PROSTATE" on a T2 series), so it is
    # only consulted when the description and sequence name match nothing.
    hits = _families(_norm(" | ".join([series_description, sequence_name])))
    if not hits:
        hits = _families(text)
    if len(hits) != 1:
        why = "no pattern matched" if not hits else f"several families matched {hits}"
        return SequenceMatch(UNKNOWN, "dicom_header", f"{why}: {text!r}")

    family = hits[0]
    if family == T2W:
        if plane == "sagittal":
            return SequenceMatch(T2W_SAG, "dicom_header", f"T2 pattern, plane={plane}")
        if plane == "coronal":
            return SequenceMatch(T2W_COR, "dicom_header", f"T2 pattern, plane={plane}")
        if plane in ("axial", None):
            return SequenceMatch(T2W, "dicom_header", f"T2 pattern, plane={plane}")
        return SequenceMatch(UNKNOWN, "dicom_header", f"T2 pattern but plane={plane}")
    if family == DWI:
        if "calc bval" in text:
            return SequenceMatch(HBV, "dicom_header", "description CALC_BVAL (computed high b)")
        if b_value is not None:
            seq = HBV if b_value >= hb_threshold else DWI
            return SequenceMatch(seq, "dicom_header", f"DWI, DiffusionBValue={b_value:g}")
        bvals = b_values_in_text(text)
        if len(bvals) == 1:
            seq = HBV if bvals[0] >= hb_threshold else DWI
            return SequenceMatch(seq, "dicom_header", f"DWI, b={bvals[0]} from description")
        why = "several b-values in description" if bvals else "b-value unknown"
        return SequenceMatch(DWI, "dicom_header", f"DWI, {why}: {bvals}")
    return SequenceMatch(family, "dicom_header", f"{family} pattern")
