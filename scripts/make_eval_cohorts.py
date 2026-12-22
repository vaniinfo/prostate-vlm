"""Build the locked evaluation cohorts for Phase 3 (both PI-CAI protocols + external).

Inputs (all produced in Phase 2 / follow-up):
* split manifests ``picai_dev_v1`` and ``picai_official_folds5_v1``
* PI-CAI records (labels) and AI gland-mask centres (``gland_mask_centres.json``)
* ``external_cohorts_v1.json`` from ``scripts/external_cohorts.py``

Exclusion rule (label-independent, applied to all 1,500 PI-CAI exams): the four
AI gland/zonal masks (Bosma22b, Guerbet23, HeviAI23, Yuan23) disagree on the
prostate centre by > 20 mm. Such an exam has no trustworthy automatic crop; it
is removed from training *and* evaluation of the primary experiments and kept
locally as a regression case.

Evaluation cohorts keep one exam per patient (earliest MRI). Training cohorts
keep all exams of the training patients.

Writes ``data/splits/eval_cohorts_v1.json`` and ``data/splits/exclusions_v1.json``
(git-ignored) and an aggregate summary to ``outputs/reports/eval_cohorts_v1.json``.
"""

from __future__ import annotations

import itertools
import json
from collections import Counter
from pathlib import Path

import numpy as np

from prostate_vlm.data import contract
from prostate_vlm.data import splitting as sp
from prostate_vlm.evaluation.cohorts import Cohort, save_cohorts

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
VERSION = "v1"
MAX_GLAND_DISAGREEMENT_MM = 20.0


def gland_disagreement(path: Path) -> dict[str, float]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for k, v in rows.items():
        c = [np.asarray(x[0]) for x in v["c"].values()]
        out[k] = max(
            (float(np.linalg.norm(a - b)) for a, b in itertools.combinations(c, 2)), default=0.0
        )
    return out


def earliest(keys, dates) -> list[str]:
    by: dict[str, list[str]] = {}
    for k in keys:
        by.setdefault(k.rsplit(":", 1)[0], []).append(k)
    return sorted(min(v, key=lambda k: (dates.get(k) or "9999", k)) for v in by.values())


def main() -> None:
    splits = DATA / "splits"
    recs = {r.key: r for r in contract.read_records(DATA / "interim/picai/full/exams.jsonl")}
    label = {k: int(bool(r.case_cspca)) for k, r in recs.items()}
    dates = {k: r.exam_date or "" for k, r in recs.items()}

    dis = gland_disagreement(DATA / "interim/picai/full/gland_mask_centres.json")
    excluded = {k: round(d, 1) for k, d in dis.items() if d > MAX_GLAND_DISAGREEMENT_MM}
    (splits / f"exclusions_{VERSION}.json").write_text(
        json.dumps(
            {
                "rule": f"AI gland/zonal mask centres disagree by > {MAX_GLAND_DISAGREEMENT_MM} mm",
                "label_independent": True,
                "exams": {
                    k: {"max_centre_disagreement_mm": d, "keep_locally_as": "regression case"}
                    for k, d in excluded.items()
                },
            },
            indent=1,
        ),
        encoding="utf-8",
    )

    dev = sp.SplitManifest.load(splits / f"picai_dev_{VERSION}.json")
    off = sp.SplitManifest.load(splits / f"picai_official_folds5_{VERSION}.json")
    cohorts: list[Cohort] = []

    def make(name, keys, role, protocol, desc):
        keys = sorted(k for k in keys if k not in excluded)
        cohorts.append(
            Cohort(name, tuple(keys), tuple(label[k] for k in keys), role, protocol, desc)
        )

    for split in ("train", "val", "test"):
        keys = [k for k, s in dev.assignments.items() if s == split]
        if split == "train":
            make(
                "picai_research_train",
                keys,
                "development",
                "research_split",
                "all exams of training patients",
            )
        else:
            make(
                f"picai_research_{split}",
                earliest(keys, dates),
                "development",
                "research_split",
                "earliest exam per patient",
            )
    # Development pool for cross-validated model selection (protocol v2):
    # research train + research val patients; the research test patients are
    # never part of it.
    pool = [k for k, s in dev.assignments.items() if s in ("train", "val")]
    make(
        "picai_dev_pool_all",
        pool,
        "development",
        "research_split",
        "all exams of research train + val patients (CV training side)",
    )
    make(
        "picai_dev_pool_eval",
        earliest(pool, dates),
        "development",
        "research_split",
        "earliest exam per research train + val patient (CV held-out side)",
    )
    for f in range(5):
        keys = [k for k, s in off.assignments.items() if s == f"fold{f}"]
        make(
            f"picai_official_fold{f}",
            earliest(keys, dates),
            "development",
            "official_folds",
            "official PI-CAI fold, earliest exam per patient (validation side)",
        )
        make(
            f"picai_official_fold{f}_trainside",
            [k for k, s in off.assignments.items() if s != f"fold{f}"],
            "development",
            "official_folds",
            "all exams of the other four official folds",
        )

    ext = json.loads((splits / f"external_cohorts_{VERSION}.json").read_text(encoding="utf-8"))
    for name in ("primary", "secondary"):
        keys = ext[name]
        cohorts.append(
            Cohort(
                f"external_{name}",
                tuple(keys),
                tuple(int(ext["labels"][k]["cspca"]) for k in keys),
                "external_test",
                "external",
                f"Prostate-MRI-US-Biopsy {name}, {ext['window']} biopsy window",
            )
        )

    for w, wc in ext.get("sensitivity_windows", {}).items():
        keys = wc["primary"]
        cohorts.append(
            Cohort(
                f"external_primary_{w}",
                tuple(keys),
                tuple(int(wc["labels"][k]["cspca"]) for k in keys),
                "external_test",
                "external",
                f"Prostate-MRI-US-Biopsy primary rules, {w} biopsy window "
                "(pre-specified sensitivity analysis)",
            )
        )

    meta = {
        "version": VERSION,
        "exclusion_rule": f"gland disagreement > {MAX_GLAND_DISAGREEMENT_MM} mm",
        "n_excluded": len(excluded),
    }
    save_cohorts(cohorts, splits / f"eval_cohorts_{VERSION}.json", meta)

    # where did the exclusion come from (counts only)
    ex_split = Counter(dev.assignments[k] for k in excluded)
    ex_fold = Counter(off.assignments[k] for k in excluded)
    ex_label = Counter(label[k] for k in excluded)
    summary = {
        **meta,
        "excluded_by_research_split": dict(ex_split),
        "excluded_by_official_fold": dict(ex_fold),
        "excluded_cspca": dict(ex_label),
        "exams_with_disagreement_gt_10mm": sum(d > 10 for d in dis.values()),
        "cohorts": {
            c.name: {
                "n": len(c.exam_keys),
                "patients": len(set(c.patient_keys)),
                "pos": sum(c.labels),
                "prevalence": round(c.prevalence, 4),
                "sha256_16": c.content_hash()[:16],
                "role": c.role,
                "protocol": c.protocol,
            }
            for c in cohorts
        },
    }
    out = ROOT / "outputs" / "reports" / f"eval_cohorts_{VERSION}.json"
    out.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
