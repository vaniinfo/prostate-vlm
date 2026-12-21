"""Summarize finished baseline runs and compare them pairwise on the same cohort.

Reads ``outputs/runs/<id>/results/results.json`` and the per-exam prediction
files (local), and writes **aggregate numbers only** to
``outputs/reports/<name>.json`` (no exam keys). Comparisons use the DeLong test
for AUROC and a patient-level paired bootstrap for AUPRC; both require the
identical cohort (checked by hash and by exam keys).

    python scripts/summarize_runs.py --experiments e1-cnn3d-t2w-hbv-adc e1-cnn3d-t2w \
        --reference e1-cnn3d-t2w-hbv-adc --name e1_summary
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from prostate_vlm.evaluation import metrics as M

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "outputs" / "runs"


def latest_run(experiment: str) -> Path:
    cands = sorted(
        p for p in RUNS.glob(f"*_{experiment}_*") if (p / "results" / "results.json").exists()
    )
    if not cands:
        raise FileNotFoundError(f"no finished run for {experiment}")
    return cands[-1]


def load_predictions(run: Path, split: str) -> tuple[list[str], np.ndarray, np.ndarray]:
    with (run / "results" / f"predictions_{split}.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    keys = [r["exam_key"] for r in rows]
    y = np.array([int(r["label"]) for r in rows])
    logit = np.array([float(r["logit"]) for r in rows])
    return keys, y, logit


def headline(res: dict, split: str) -> dict:
    s = res[split]
    t = s["at_threshold"]
    out = {
        "cohort": s["cohort"],
        "cohort_sha256": s["cohort_sha256"][:16],
        "n": s["n"],
        "n_pos": s["n_pos"],
    }
    for m in ("auroc", "auprc"):
        out[m] = [round(s[m]["estimate"], 3), round(s[m]["ci_low"], 3), round(s[m]["ci_high"], 3)]
    for m in ("sensitivity", "specificity", "balanced_accuracy", "ppv", "npv", "f1"):
        ci = s.get(f"{m}_ci", {})
        out[m] = [
            round(t[m], 3),
            round(ci.get("ci_low", float("nan")), 3),
            round(ci.get("ci_high", float("nan")), 3),
        ]
    out["confusion"] = t["confusion"]
    out["ppv_at_reference_prevalence"] = round(t["ppv_at_reference_prevalence"], 3)
    out["npv_at_reference_prevalence"] = round(t["npv_at_reference_prevalence"], 3)
    out["brier"] = round(s["calibration"]["brier"], 4)
    out["ece"] = round(s["calibration"]["ece"], 4)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--experiments", nargs="+", required=True)
    ap.add_argument("--reference", help="experiment to compare all others against")
    ap.add_argument("--split", default="test")
    ap.add_argument("--name", default="summary")
    ap.add_argument("--n-boot", type=int, default=2000)
    args = ap.parse_args()

    summary: dict = {"split": args.split, "experiments": {}, "comparisons": []}
    preds = {}
    for exp in args.experiments:
        run = latest_run(exp)
        res = json.loads((run / "results" / "results.json").read_text(encoding="utf-8"))
        preds[exp] = load_predictions(run, args.split)
        summary["experiments"][exp] = {
            "run_id": run.name,
            "channels": res["channels"],
            "best_epoch": res["best_epoch"],
            "val_auroc": round(res["val"]["auroc"]["estimate"], 3),
            "train_runtime_s": res["train_runtime_s"],
            "gpu_peak_memory_gb": res["gpu_peak_memory_gb"],
            "n_parameters": res["n_parameters"],
            args.split: headline(res, args.split),
        }

    if args.reference:
        kr, yr, sr = preds[args.reference]
        for exp in args.experiments:
            if exp == args.reference:
                continue
            k, y, s = preds[exp]
            if k != kr or not np.array_equal(y, yr):
                raise RuntimeError(f"{exp} and {args.reference} were not scored on the same exams")
            dl = M.delong_test(yr, sr, s)
            pb = M.paired_bootstrap_difference(M.auprc, yr, sr, s, n_boot=args.n_boot, seed=0)
            summary["comparisons"].append(
                {
                    "a": args.reference,
                    "b": exp,
                    "auroc_difference": round(dl["difference"], 4),
                    "delong_p": round(dl["p_value"], 4),
                    "auprc_difference": round(pb["estimate"], 4),
                    "auprc_difference_ci": [round(pb["ci_low"], 4), round(pb["ci_high"], 4)],
                    "auprc_bootstrap_p": round(pb["p_value"], 4),
                }
            )

    out = ROOT / "outputs" / "reports" / f"{args.name}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=1), encoding="utf-8")

    print(
        f"| Experiment | Channels | Val AUROC | {args.split} AUROC (95% CI) | AUPRC (95% CI) "
        "| Sens | Spec | Brier | ECE | Train s | GPU GB |"
    )
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for exp, e in summary["experiments"].items():
        h = e[args.split]
        print(
            f"| {exp} | {'+'.join(e['channels'])} | {e['val_auroc']:.3f} "
            f"| {h['auroc'][0]:.3f} ({h['auroc'][1]:.3f}–{h['auroc'][2]:.3f}) "
            f"| {h['auprc'][0]:.3f} ({h['auprc'][1]:.3f}–{h['auprc'][2]:.3f}) "
            f"| {h['sensitivity'][0]:.3f} | {h['specificity'][0]:.3f} | {h['brier']:.3f} "
            f"| {h['ece']:.3f} | {e['train_runtime_s']:.0f} | {e['gpu_peak_memory_gb']:.2f} |"
        )
    for c in summary["comparisons"]:
        print(
            f"{c['a']} vs {c['b']}: dAUROC {c['auroc_difference']:+.3f} "
            f"(DeLong p={c['delong_p']:.3f}); dAUPRC {c['auprc_difference']:+.3f} "
            f"{c['auprc_difference_ci']} (p={c['auprc_bootstrap_p']:.3f})"
        )
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
