"""Lesion-level detection metrics (lesion sensitivity, false positives per exam, FROC).

Only for models that output **lesion candidates** (a mask or detection map with
a confidence per candidate). Models that output one score per patient must be
evaluated with :mod:`prostate_vlm.evaluation.metrics` only; passing patient-level
outputs here raises :class:`NotLesionLevelError`.

Hit criterion (as in the PI-CAI challenge evaluation): a candidate counts as a
true positive for a reference lesion if their overlap IoU > ``min_iou``
(default 0.1). Each reference lesion can be matched once (the most confident
overlapping candidate); every other candidate is a false positive.

Reference lesions here are the PI-CAI expert csPCa delineations. The external
dataset's target ROIs are *suspicious regions*, not confirmed cancers, so they
are not valid csPCa references for lesion sensitivity.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from scipy import ndimage


class NotLesionLevelError(TypeError):
    """Raised when patient-level outputs are passed to lesion-level metrics."""


@dataclass
class Candidate:
    mask: np.ndarray  # bool [z, y, x], same grid as the reference
    confidence: float


@dataclass
class ExamDetections:
    exam_key: str
    reference: np.ndarray  # int label map or bool mask of csPCa lesions [z, y, x]
    candidates: list[Candidate]

    def __post_init__(self) -> None:
        if not isinstance(self.candidates, list | tuple):
            raise NotLesionLevelError(
                f"{self.exam_key}: lesion metrics need a list of Candidate objects, "
                f"got {type(self.candidates).__name__} (patient-level score?)"
            )


def reference_lesions(ref: np.ndarray) -> list[np.ndarray]:
    """Split a reference mask into lesions (26-connected components per label)."""
    ref = np.asarray(ref)
    out = []
    for v in np.unique(ref[ref > 0]):
        lab, n = ndimage.label(ref == v, structure=np.ones((3, 3, 3)))
        out += [lab == i for i in range(1, n + 1)]
    return out


def candidates_from_map(det_map: np.ndarray, min_voxels: int = 1) -> list[Candidate]:
    """Detection map (0 = background, >0 = confidence) -> candidates, one per
    connected component, confidence = max value inside the component."""
    det_map = np.asarray(det_map, float)
    lab, n = ndimage.label(det_map > 0, structure=np.ones((3, 3, 3)))
    out = []
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() >= min_voxels:
            out.append(Candidate(m, float(det_map[m].max())))
    return out


def _iou(a: np.ndarray, b: np.ndarray) -> float:
    inter = np.logical_and(a, b).sum()
    return float(inter / np.logical_or(a, b).sum()) if inter else 0.0


def match_exam(ex: ExamDetections, threshold: float, min_iou: float = 0.1) -> dict[str, int]:
    cands = sorted(
        (c for c in ex.candidates if c.confidence >= threshold), key=lambda c: -c.confidence
    )
    lesions = reference_lesions(ex.reference)
    hit = [False] * len(lesions)
    fp = 0
    for c in cands:
        best, best_iou = -1, min_iou
        for i, les in enumerate(lesions):
            if not hit[i]:
                iou = _iou(c.mask, les)
                if iou > best_iou:
                    best, best_iou = i, iou
        if best >= 0:
            hit[best] = True
        else:
            fp += 1
    return {"tp": sum(hit), "fn": len(lesions) - sum(hit), "fp": fp}


def froc(
    exams: Sequence[ExamDetections],
    thresholds: Sequence[float] | None = None,
    min_iou: float = 0.1,
    fp_levels: Sequence[float] = (0.25, 0.5, 1.0, 2.0),
) -> dict:
    """Lesion sensitivity vs mean false positives per exam over thresholds."""
    for ex in exams:
        if not isinstance(ex, ExamDetections):
            raise NotLesionLevelError("froc() needs ExamDetections objects")
    if thresholds is None:
        conf = sorted({c.confidence for ex in exams for c in ex.candidates}, reverse=True)
        thresholds = conf or [1.0]
    n_lesions = sum(len(reference_lesions(ex.reference)) for ex in exams)
    curve = []
    for t in thresholds:
        tp = fp = 0
        for ex in exams:
            m = match_exam(ex, t, min_iou)
            tp, fp = tp + m["tp"], fp + m["fp"]
        curve.append(
            {
                "threshold": float(t),
                "sensitivity": tp / n_lesions if n_lesions else float("nan"),
                "fp_per_exam": fp / len(exams),
            }
        )
    at = {}
    for level in fp_levels:
        ok = [p["sensitivity"] for p in curve if p["fp_per_exam"] <= level]
        at[str(level)] = max(ok) if ok else 0.0
    return {
        "n_exams": len(exams),
        "n_lesions": n_lesions,
        "curve": curve,
        "sensitivity_at_fp_per_exam": at,
    }
