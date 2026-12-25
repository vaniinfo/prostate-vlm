"""Label-free comparability of prostate-volume mask sources (external protocol §4.1).

Criteria C1-C4 were pre-declared in docs/EXTERNAL_EVALUATION_PROTOCOL.md v0.2
(commit 30c7aca) before this script was run.

* PI-CAI: ``picai_dev_pool_eval`` exams; mask volume = AI gland mask (QA
  ``gland_volume_ml``), anchor = reported ``prostate_volume_ml``.
* UCLA (Prostate-MRI-US-Biopsy): all exams with a T2W; mask volume =
  semi-automatic segmentation (QA ``gland_volume_ml``), anchor = reported
  ``Prostate Volume (CC)``.

Reads no outcome labels and no external cohort file. Aggregate output only:
``outputs/reports/volume_mask_comparability_v1.json``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prostate_vlm.data import contract  # noqa: E402
from prostate_vlm.evaluation.cohorts import load_cohorts  # noqa: E402

DATA = ROOT / "data"
OUT = ROOT / "outputs/reports/volume_mask_comparability_v1.json"


def pairs(dataset: str, keys: set[str] | None) -> tuple[np.ndarray, np.ndarray, int]:
    qa = json.loads((DATA / f"interim/{dataset}/full/qa_metrics.json").read_text("utf-8"))
    mask, rep, n_all = [], [], 0
    for r in contract.read_records(DATA / f"interim/{dataset}/full/exams.jsonl"):
        if keys is not None and r.key not in keys:
            continue
        m = (qa.get(r.key) or {}).get("gland_volume_ml")
        if m is None:
            continue
        n_all += 1
        if r.prostate_volume_ml and r.prostate_volume_ml > 0 and m > 0:
            mask.append(m)
            rep.append(r.prostate_volume_ml)
    return np.array(mask, float), np.array(rep, float), n_all


def describe(mask, rep, n_all) -> dict:
    lr = np.log(mask / rep)
    q1, q3 = np.percentile(lr, [25, 75])
    return {
        "n_with_mask_volume": n_all,
        "n_pairs": len(mask),
        "spearman": round(float(spearmanr(mask, rep).statistic), 4),
        "median_ratio_mask_over_reported": round(float(np.exp(np.median(lr))), 4),
        "iqr_log_ratio": round(float(q3 - q1), 4),
        "median_abs_log_ratio": round(float(np.median(np.abs(lr))), 4),
        "fraction_within_5pct": round(float(np.mean(np.abs(lr) < np.log(1.05))), 4),
        "mask_volume_median_iqr": [round(float(x), 1) for x in np.percentile(mask, [50, 25, 75])],
        "reported_volume_median_iqr": [
            round(float(x), 1) for x in np.percentile(rep, [50, 25, 75])
        ],
    }


def main() -> None:
    co = load_cohorts(DATA / "splits/eval_cohorts_v1.json")
    picai = describe(*pairs("picai", set(co["picai_dev_pool_eval"].exam_keys)))
    ucla = describe(*pairs("prostate_mri_us_biopsy", None))
    c1 = picai["spearman"] >= 0.80 and ucla["spearman"] >= 0.80
    scale = ucla["median_ratio_mask_over_reported"] / picai["median_ratio_mask_over_reported"]
    c2 = 0.90 <= scale <= 1.10
    spread = ucla["iqr_log_ratio"] / picai["iqr_log_ratio"]
    c3 = spread <= 1.5
    c4_invalid = ucla["median_abs_log_ratio"] < 0.02
    comparable = c1 and c2 and c3 and not c4_invalid
    out = {
        "criteria_commit": "30c7aca",
        "picai_dev_pool_eval": picai,
        "ucla_all_t2w_exams": ucla,
        "C1_spearman_both_ge_0.80": c1,
        "C2_scale_ratio": round(scale, 4),
        "C2_pass": c2,
        "C3_spread_ratio": round(spread, 4),
        "C3_pass": c3,
        "C4_anchor_not_independent": c4_invalid,
        "comparability_established": comparable,
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
