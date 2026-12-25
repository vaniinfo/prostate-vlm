"""External evaluation (Prostate-MRI-US-Biopsy) under docs/EXTERNAL_EVALUATION_PROTOCOL.md.

Subcommands, in protocol order (§10):

    manifest           write configs/locks/external_eval_v1.manifest.json (no patient data)
    check-checkpoints  reload each locked final.pt and predict a fixed development subset
                       twice (identical outputs required); thresholds/Platt equal to CV
    dev-ensemble       development-only CV analogue of the 3-seed ensemble (§3.1)
    dry-run-dev        run the full analysis on development stand-in data (CV OOF logits)
    rehearse           post-inference analysis on RANDOM scores (code-path check; prints
                       structure and counts only, never a metric)
    lock               write-once external locks from the manifest - ONLY after the
                       lead's approval (requires --approval <decision id>)
    run                one external inference + analysis; refuses without valid locks

Method C (HBV only; D-24.25): per seed, the 5 CV fold models retrained to e* by
``train_cnn_cv.py fold-model``; score = mean_f(logit_f - t_f), flag if > 0.

Nothing here reads external labels except ``run``. ``manifest`` reads only hashes
and counts of the external cohorts (from the committed cohort-definition lock).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prostate_vlm.evaluation import external_analysis as X  # noqa: E402
from prostate_vlm.evaluation.cohorts import (  # noqa: E402
    load_cohorts,
    lock_external_protocol,
    require_external_lock,
    verify_cohort_definition,
)
from prostate_vlm.evaluation.cv_runs import SEEDS, experiment_name, find_run  # noqa: E402

DATA = ROOT / "data"
RUNS = ROOT / "outputs/runs"
REPORTS = ROOT / "outputs/reports"
CONFIGS = {"hbv": ["HBV"], "t2w-hbv-adc": ["T2W", "HBV", "ADC"]}
MANIFEST = ROOT / "configs/locks/external_eval_v1.manifest.json"
COHORT_LOCK = ROOT / "configs/locks/external_cohorts_v1.lock.json"
LOCK_DIR = ROOT / "outputs/locks"
EXT_CACHE = DATA / "processed/prostate_mri_us_biopsy/v1_ds2"
DEV_CACHE = DATA / "processed/picai/v1_ds2"
PREPROCESSING = "picai/v1 + ds2 (2x2 in-plane mean), per-volume normalization"
N_BOOT, BOOT_SEED = 2000, 20261224
VOLUME_TERTILES_ML = (41.0, 63.8)  # PI-CAI development cut points (protocol S2)
SUBGROUP_DEFS = {
    "S1": "csPCa+ vs GG0 negatives; csPCa+ vs GG1 negatives (180-day label session)",
    "S2": "gland volume tertiles at 41.0 / 63.8 mL",
    "S3": "1.5 T if any acquisition:{T2W,HBV,ADC}:1.5T flag, else 3 T",
    "S4": "non-Siemens if any acquisition:{T2W,HBV,ADC}:vendor= flag, else Siemens",
    "S5": "T2W 2D if acquisition:T2W:2D flag, else 3D",
    "S6": "histopath_type of the 180-day label session: SysBx+FusionBx / FusionBx / SysBx",
    "S7": "MRI-to-biopsy gap <= 90 d vs 91-180 d",
}
SENSITIVITY = [
    "external_primary_90d",
    "external_primary_365d",
    "coverage: exclude gland coverage < 0.95 or target coverage < 0.9",
    "external_secondary exams with usable HBV (HBV model only)",
    "exclude exams flagged in S3-S5",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def git_commit() -> tuple[str, bool]:
    c = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    d = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True)
    return c.stdout.strip(), bool(d.stdout.strip())


def _json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def final_models() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for cfg in CONFIGS:
        rows = []
        for s in SEEDS:
            d = find_run(RUNS, f"e1final-cnn3d-{cfg}-s{s}")
            cv = find_run(RUNS, experiment_name(cfg, s))
            if d is None or cv is None:
                raise SystemExit(f"missing final or CV run for {cfg}-s{s}")
            fr, cr = _json(d / "results/results.json"), _json(cv / "results/results.json")
            if fr["threshold_logit"] != cr["threshold_logit"] or fr["platt"] != cr["platt"]:
                raise SystemExit(f"{cfg}-s{s}: final threshold/Platt differ from the CV run")
            if fr["trained_epochs"] != cr["selected_epoch"] + 1 or fr["cv_run"] != cv.name:
                raise SystemExit(f"{cfg}-s{s}: final run does not match its CV run")
            ck = d / "checkpoints/final.pt"
            rows.append(
                {
                    "seed": s,
                    "final_run": d.name,
                    "cv_run": cv.name,
                    "checkpoint_sha256": sha256(ck),
                    "trained_epochs": fr["trained_epochs"],
                    "threshold_logit": fr["threshold_logit"],
                    "platt": fr["platt"],
                }
            )
        out[cfg] = rows
    return out


METHOD_C_CONFIG = "hbv"


def fold_models() -> dict[str, list[dict]]:
    """Method C fold models per seed; every material check must pass (else stop)."""
    out: dict[str, list[dict]] = {}
    for s in SEEDS:
        cv = find_run(RUNS, experiment_name(METHOD_C_CONFIG, s))
        cr = _json(cv / "results/results.json")
        rows = []
        for f in range(5):
            d = find_run(RUNS, f"e1fold-cnn3d-{METHOD_C_CONFIG}-s{s}-f{f}")
            if d is None:
                raise SystemExit(f"missing method C fold model s{s} f{f}")
            r = _json(d / "results/results.json")
            problems = [
                msg
                for bad, msg in (
                    (r.get("stage") != "fold_model", "not a fold-model run"),
                    (r["cv_run"] != cv.name, "built from a different CV run"),
                    (r["epoch"] != cr["selected_epoch"], "epoch differs from the CV e*"),
                    (r["fold"] != f or r["seed"] != s, "fold/seed mismatch"),
                    (not r["within_1e-5"], "held-out logits do not reproduce the stored OOF"),
                    (
                        r["fold_threshold_logit"] != r["fold_threshold_logit_from_stored_oof"],
                        "threshold differs from the stored-OOF threshold",
                    ),
                )
                if bad
            ]
            if problems:
                raise SystemExit(f"method C s{s} f{f}: {problems} - stop before inference")
            ck = d / r["checkpoint"]
            rows.append(
                {
                    "fold": f,
                    "run": d.name,
                    "checkpoint_sha256": sha256(ck),
                    "epoch": r["epoch"],
                    "fold_threshold_logit": r["fold_threshold_logit"],
                    "bitwise_identical": r["bitwise_identical"],
                    "max_abs_diff": r["max_abs_diff"],
                }
            )
        out[str(s)] = rows
    return out


# ------------------------------------------------------------------ manifest
def cmd_manifest(_args) -> None:
    commit, dirty = git_commit()
    cohort_lock = _json(COHORT_LOCK)
    cache = {}
    if (EXT_CACHE / "images.npy").exists():
        cache = {
            "images_npy_sha256": sha256(EXT_CACHE / "images.npy"),
            "index_json_sha256": sha256(EXT_CACHE / "index.json"),
        }
    comp = REPORTS / "volume_mask_comparability_v1.json"
    comparable = _json(comp)["comparability_established"] if comp.exists() else None
    tc = REPORTS / "threshold_correction_v1.json"
    tc_sel = (
        {k: v["decision"]["selected"] for k, v in _json(tc)["configs"].items() if v["decision"]}
        if tc.exists()
        else "pending"
    )
    man = {
        "name": "external_eval_v1",
        "status": "DRAFT manifest; the write-once lock is created only after the lead's approval",
        "protocol": "docs/EXTERNAL_EVALUATION_PROTOCOL.md",
        "protocol_sha256": sha256(ROOT / "docs/EXTERNAL_EVALUATION_PROTOCOL.md"),
        "code_commit": commit,
        "code_dirty_at_manifest": dirty,
        "script_sha256": sha256(Path(__file__)),
        "engine_sha256": sha256(ROOT / "src/prostate_vlm/evaluation/external_analysis.py"),
        "models": final_models(),
        "method_c": {
            "config": METHOD_C_CONFIG,
            "status": "pre-specified secondary analysis (D-24.25); distinct ensemble predictor, "
            "not a recalibrated threshold for the final refit; A stays the original comparator",
            "score": "per seed: mean over the 5 CV fold models of (logit_f - t_f)",
            "t_f": "fold model's own sensitivity-0.90 threshold on its held-out fold (dev only)",
            "flag": "score > 0",
            "reported": "AUROC (mean +/- SD over seeds, CI of mean), sensitivity, specificity, "
            "PPV, NPV, scenario PPV/NPV with CIs; C - A differences descriptive only",
            "models": fold_models(),
        },
        "statistics": {
            "primary": "mean and SD of the 3 per-seed HBV AUROCs; percentile CI of the mean",
            "comparisons": "HBV - full bpMRI and HBV - volume on mean per-seed AUROC; "
            "two-sided bootstrap p (floor 1/n_boot), Holm; claim only if Holm p < 0.05 and CI "
            "excludes 0; per-seed DeLong supportive",
            "missing_scores": "E3: unscored exam gets the least favourable score",
            "calibration": "Brier, ECE (10 quantile bins), calibration-in-the-large, slope; "
            "locked Platt, no recalibration",
            "subgroups": "exploratory; AUROC only if >= 20 per class, else counts",
        },
        "primary": "hbv: mean and SD of per-seed AUROCs; CI of the mean from shared resamples",
        "ensemble_rule": "arithmetic mean of the 3 seeds' raw logits (before Platt); no threshold",
        "comparisons_holm": ["hbv - t2w-hbv-adc (mean per-seed AUROC)", "hbv - volume"],
        "volume_baseline": "score = -gland_volume_ml (semi-automatic mask); sign from PI-CAI dev",
        "combined_volume_cnn": (
            "omitted: mask-source comparability not established (C4, anchor not independent)"
            if comparable is False
            else "pending feasibility"
        ),
        "threshold_correction_selected": tc_sel,
        "reference_prevalences": list(X.REFERENCE_PREVALENCES),
        "bootstrap": {"n_boot": N_BOOT, "seed": BOOT_SEED, "type": "patient, percentile 95%"},
        "subgroups": SUBGROUP_DEFS,
        "subgroup_min_per_class": X.MIN_PER_CLASS,
        "sensitivity_analyses": SENSITIVITY,
        "preprocessing": PREPROCESSING,
        "external_cache": cache or "not built",
        "cohorts": {
            k: {"sha256": v["sha256"], "n": v["n"], "pos": v["pos"]}
            for k, v in cohort_lock["cohorts"].items()
        },
    }
    MANIFEST.write_text(json.dumps(man, indent=1), encoding="utf-8")
    print(f"-> {MANIFEST}")


# ------------------------------------------------------------------ helpers
def _load_model(ck: Path, device):
    import torch

    from prostate_vlm.models.cnn3d import build_model

    blob = torch.load(ck, map_location="cpu", weights_only=True)
    m = build_model(blob["arch"], len(blob["channels"]))
    m.load_state_dict(blob["state_dict"])
    return m.to(device), blob


def _predict(ck: Path, x: np.ndarray, device) -> np.ndarray:
    from prostate_vlm.training.baseline import predict

    m, _ = _load_model(ck, device)
    return predict(m, x, device, amp=True)


def cmd_check_checkpoints(_args) -> None:
    import torch

    from prostate_vlm.training.data import VolumeCache

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    co = load_cohorts(DATA / "splits/eval_cohorts_v1.json")
    pool = co["picai_dev_pool_eval"]
    keep = sorted(range(len(pool.exam_keys)), key=lambda i: pool.exam_keys[i])[:64]
    sub = type(pool)(
        "dev_check64",
        tuple(pool.exam_keys[i] for i in keep),
        tuple(pool.labels[i] for i in keep),
        pool.role,
        pool.protocol,
        "first 64 development exams by key",
    )
    cache = VolumeCache(DEV_CACHE)
    out = {"subset": "64 picai_dev_pool_eval exams (training data of the refits)", "models": []}
    for cfg, rows in final_models().items():
        x, _ = cache.select(sub, CONFIGS[cfg])
        for r in rows:
            ck = RUNS / r["final_run"] / "checkpoints/final.pt"
            _, blob = _load_model(ck, device)
            a, b = _predict(ck, x, device), _predict(ck, x, device)
            out["models"].append(
                {
                    "config": cfg,
                    "seed": r["seed"],
                    "identical_repeat": bool(np.array_equal(a, b)),
                    "channels_match": blob["channels"] == CONFIGS[cfg],
                    "threshold_in_checkpoint_matches": blob["threshold_logit"]
                    == r["threshold_logit"],
                    "platt_in_checkpoint_matches": blob["platt"] == r["platt"],
                    "epoch_in_checkpoint": blob["epoch"],
                }
            )
    x, _ = cache.select(sub, CONFIGS[METHOD_C_CONFIG])
    out["method_c_fold_models"] = []
    for s, rows in fold_models().items():
        for r in rows:
            ck = RUNS / r["run"] / "checkpoints/fold_model.pt"
            _, blob = _load_model(ck, device)
            a, b = _predict(ck, x, device), _predict(ck, x, device)
            out["method_c_fold_models"].append(
                {
                    "seed": int(s),
                    "fold": r["fold"],
                    "identical_repeat": bool(np.array_equal(a, b)),
                    "channels_match": blob["channels"] == CONFIGS[METHOD_C_CONFIG],
                    "threshold_in_checkpoint_matches": blob["fold_threshold_logit"]
                    == r["fold_threshold_logit"],
                    "integrity_ok_in_checkpoint": bool(blob["integrity_ok"]),
                    "epoch_in_checkpoint": blob["epoch"],
                }
            )
    out["all_pass"] = all(
        m["identical_repeat"]
        and m["channels_match"]
        and m["threshold_in_checkpoint_matches"]
        and m["platt_in_checkpoint_matches"]
        for m in out["models"]
    ) and all(
        m["identical_repeat"]
        and m["channels_match"]
        and m["threshold_in_checkpoint_matches"]
        and m["integrity_ok_in_checkpoint"]
        for m in out["method_c_fold_models"]
    )
    p = REPORTS / "external_prep_checkpoint_check.json"
    p.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({"all_pass": out["all_pass"]}), "->", p)


def _dev_oof(cfg: str) -> tuple[np.ndarray, list[np.ndarray], list[float], list[dict]]:
    y, logits, thr, platt = None, [], [], []
    for s in SEEDS:
        d = find_run(RUNS, experiment_name(cfg, s))
        r = _json(d / "results/results.json")
        oof = np.load(d / "results/oof_logits_by_epoch.npy")[r["selected_epoch"]].astype(float)
        logits.append(oof)
        thr.append(r["threshold_logit"])
        platt.append(r["platt"])
    co = load_cohorts(DATA / "splits/eval_cohorts_v1.json")
    y = np.asarray(co["picai_dev_pool_eval"].labels, int)
    return y, logits, thr, platt


def cmd_dev_ensemble(_args) -> None:
    out = {}
    for cfg in CONFIGS:
        y, logits, _, _ = _dev_oof(cfg)
        per = [X.fast_auroc(y, s) for s in logits]
        ens = X.fast_auroc(y, np.mean(np.stack(logits), 0))
        out[cfg] = {
            "per_seed_pooled_oof_auroc": [round(p, 4) for p in per],
            "mean_per_seed": round(float(np.mean(per)), 4),
            "ensemble_pooled_oof_auroc": round(ens, 4),
            "note": "development CV OOF at each seed's e*; pooled over folds (descriptive)",
        }
    p = REPORTS / "external_prep_dev_ensemble.json"
    p.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def cmd_dry_run_dev(_args) -> None:
    """Full analysis on development stand-in data: exercises every code path."""
    co = load_cohorts(DATA / "splits/eval_cohorts_v1.json")
    pool = co["picai_dev_pool_eval"]
    qa = _json(DATA / "interim/picai/full/qa_metrics.json")
    vol = np.array([qa[k]["gland_volume_ml"] for k in pool.exam_keys], float)
    logits, thr, platt = {}, {}, {}
    y = None
    for cfg in CONFIGS:
        y, logits[cfg], thr[cfg], platt[cfg] = _dev_oof(cfg)
    lo, hi = VOLUME_TERTILES_ML
    subs = {"S2": {"low": vol < lo, "mid": (vol >= lo) & (vol < hi), "high": vol >= hi}}
    res = X.analyse(y, logits, vol, thr, platt, subs, n_boot=N_BOOT, seed=BOOT_SEED)
    res["NOTE"] = "DRY RUN on development CV OOF logits (stand-in); not an external result"
    p = REPORTS / "external_dry_run_dev.json"
    p.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res["primary"]), "->", p)


# ------------------------------------------------------------------ lock and run
def _lock_ids(man: dict) -> list[tuple[str, str, float]]:
    ids = [("external_v1_manifest", sha256(MANIFEST), 0.0)]
    for cfg, rows in man["models"].items():
        for r in rows:
            ids.append(
                (f"external_v1_{cfg}_s{r['seed']}", r["checkpoint_sha256"], r["threshold_logit"])
            )
    for s, rows in man.get("method_c", {}).get("models", {}).items():
        for r in rows:
            ids.append(
                (
                    f"external_v1_methodC_{METHOD_C_CONFIG}_s{s}_f{r['fold']}",
                    r["checkpoint_sha256"],
                    r["fold_threshold_logit"],
                )
            )
    return ids


def cmd_lock(args) -> None:
    if not args.approval:
        raise SystemExit("lock requires --approval <lead decision id>; not approved")
    man = _json(MANIFEST)
    if man["external_cache"] == "not built" or man["code_dirty_at_manifest"]:
        raise SystemExit("manifest incomplete (cache) or written from a dirty tree")
    cohort = load_cohorts(DATA / "splits/eval_cohorts_v1.json")["external_primary"]
    verify_cohort_definition(COHORT_LOCK, cohort)
    if "method_c" not in man:
        raise SystemExit("manifest has no method C section (protocol v0.3 requires it)")
    for eid, ref, thr in _lock_ids(man):
        lock_external_protocol(
            LOCK_DIR, eid, ref, thr, PREPROCESSING, cohort, notes=f"approval {args.approval}"
        )
    print(f"locks written to {LOCK_DIR}")


def _subgroups(keys: list[str], vol: np.ndarray) -> tuple[dict, np.ndarray, dict]:
    from prostate_vlm.data import contract, pmub

    recs = {
        r.key: r
        for r in contract.read_records(DATA / "interim/prostate_mri_us_biopsy/full/exams.jsonl")
    }
    labels = _json(DATA / "splits/external_cohorts_v1.json")["labels"]
    uid_of_path = {r["path"]: r["series_uid"] for r in pmub.read_series_index(DATA)}
    tables = pmub.load_clinical_tables(DATA)
    gg = np.array([labels[k]["case_isup"] for k in keys])
    gap = np.array([labels[k]["gap_days"] for k in keys])
    hist = []
    for k in keys:
        r = recs[k]
        lab = pmub.exam_label(
            uid_of_path[r.sequences["T2W"].path],
            pmub._parse_date(r.exam_date or ""),
            tables,
            window_days=(0, 180),
        )
        if lab["case_isup"] != labels[k]["case_isup"]:
            raise SystemExit("recomputed label session differs from the locked cohort labels")
        hist.append(lab["histopath_type"])
    hist = np.array(hist)
    flags = [set(recs[k].qa_flags) for k in keys]
    seqs = ("T2W", "HBV", "ADC")
    f15 = np.array([any(f"acquisition:{s}:1.5T" in f for s in seqs) for f in flags])
    vend = np.array(
        [any(x.startswith(f"acquisition:{s}:vendor=") for s in seqs for x in f) for f in flags]
    )
    t2d = np.array(["acquisition:T2W:2D" in f for f in flags])
    pos = gg >= 2
    lo, hi = VOLUME_TERTILES_ML
    subs = {
        "S1": {"pos_vs_GG0": pos | (gg == 0), "pos_vs_GG1": pos | (gg == 1)},
        "S2": {"low": vol < lo, "mid": (vol >= lo) & (vol < hi), "high": vol >= hi},
        "S3": {"3T": ~f15, "1.5T": f15},
        "S4": {"Siemens": ~vend, "non-Siemens": vend},
        "S5": {"T2W_3D": ~t2d, "T2W_2D": t2d},
        "S6": {h: hist == h for h in ("SysBx+FusionBx", "FusionBx", "SysBx")},
        "S7": {"le90d": gap <= 90, "91_180d": gap > 90},
    }
    ctx = np.array(
        [
            max((les.other_score for les in recs[k].lesions if les.other_score), default=np.nan)
            for k in keys
        ],
        float,
    )
    return subs, ctx, {"flag_any": f15 | vend | t2d, "recs": recs}


def cmd_run(_args) -> None:
    import torch

    from prostate_vlm.training.data import VolumeCache

    man = _json(MANIFEST)
    co = load_cohorts(DATA / "splits/eval_cohorts_v1.json")
    primary = co["external_primary"]
    for name in man["cohorts"]:
        verify_cohort_definition(COHORT_LOCK, co[name])
    for eid, ref, thr in _lock_ids(man):
        require_external_lock(LOCK_DIR, eid, ref, thr, PREPROCESSING, primary)
    if sha256(Path(__file__)) != man["script_sha256"]:
        raise SystemExit("script changed since the manifest")
    if sha256(EXT_CACHE / "images.npy") != man["external_cache"]["images_npy_sha256"]:
        raise SystemExit("external cache changed since the manifest")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    cache = VolumeCache(EXT_CACHE)
    union = sorted({k for c in man["cohorts"] for k in co[c].exam_keys})
    have = [k for k in union if k in cache.row]
    tmp = type(primary)("union", tuple(have), tuple([0] * len(have)), "external_test", "", "")
    scores: dict[str, list[dict[str, float]]] = {}
    for cfg, rows in man["models"].items():
        x, _ = cache.select(tmp, CONFIGS[cfg])
        scores[cfg] = []
        for r in rows:
            ck = RUNS / r["final_run"] / "checkpoints/final.pt"
            if sha256(ck) != r["checkpoint_sha256"]:
                raise SystemExit(f"checkpoint changed: {cfg}-s{r['seed']}")
            scores[cfg].append(dict(zip(have, _predict(ck, x, device).tolist(), strict=True)))
    x, _ = cache.select(tmp, CONFIGS[METHOD_C_CONFIG])
    scores[C_KEY] = []
    for s, rows in man["method_c"]["models"].items():
        parts = []
        for r in rows:
            ck = RUNS / r["run"] / "checkpoints/fold_model.pt"
            if sha256(ck) != r["checkpoint_sha256"]:
                raise SystemExit(f"method C checkpoint changed: s{s} f{r['fold']}")
            parts.append(_predict(ck, x, device).astype(float) - r["fold_threshold_logit"])
        c = np.mean(np.stack(parts), 0)
        scores[C_KEY].append(dict(zip(have, c.tolist(), strict=True)))
    report, keys, y, lg = analyse_scores(man, co, scores, have)
    report["manifest_sha256"] = sha256(MANIFEST)
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "external_v1_eval.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    with (REPORTS / "external_v1_predictions.csv").open("w", encoding="utf-8") as fh:  # local only
        fh.write("exam_key,label," + ",".join(f"{c}_s{s}" for c in lg for s in SEEDS) + "\n")
        # columns: per-seed raw logits (A configs), then per-seed method C scores
        for i, k in enumerate(keys):
            vals = ",".join(f"{lg[c][j][i]:.6f}" for c in lg for j in range(3))
            fh.write(f"{k},{y[i]},{vals}\n")
    print(json.dumps(report["primary_cohort"]["primary"]))


C_KEY = "hbv_methodC"


def analyse_scores(man: dict, co: dict, scores: dict, have: list[str]):
    """Everything after inference (protocol §5-6); ``scores[cfg][seed_idx][exam_key]``."""
    primary = co["external_primary"]
    have = set(have)
    qa = _json(DATA / "interim/prostate_mri_us_biopsy/full/qa_metrics.json")

    def build(cohort, cfgs=(*CONFIGS, C_KEY)):
        keys, y = list(cohort.exam_keys), np.asarray(cohort.labels, int)
        missing = [k for k in keys if k not in have]
        lg = {}
        for cfg in cfgs:
            lg[cfg] = []
            for sd in scores[cfg]:
                v = np.array([sd.get(k, np.nan) for k in keys], float)
                lo, hi = np.nanmin(v), np.nanmax(v)  # E3: least favourable score
                v[np.isnan(v) & (y == 1)] = lo
                v[np.isnan(v) & (y == 0)] = hi
                lg[cfg].append(v)
        vol = np.array([qa[k]["gland_volume_ml"] for k in keys], float)
        return keys, y, lg, vol, missing

    def split(lg):
        lg = dict(lg)
        return lg, lg.pop(C_KEY, None)

    thr = {c: [r["threshold_logit"] for r in rows] for c, rows in man["models"].items()}
    platt = {c: [r["platt"] for r in rows] for c, rows in man["models"].items()}
    keys, y, lg_all, vol, missing = build(primary)
    lg, c_scores = split(lg_all)
    subs, ctx, extra = _subgroups(keys, vol)
    report = {
        "protocol": man["protocol"],
        "E3_unscored_exams": len(missing),
        "analysis_levels": {
            "primary": "primary_cohort.primary",
            "pre_declared_comparisons": "primary_cohort.pre_declared_comparisons (Holm)",
            "secondary": "ensembles, AUPRC, threshold_metrics, calibration, method_c",
            "exploratory": "subgroups, context_score_auroc, sensitivity analyses",
        },
        "primary_cohort": X.analyse(
            y, lg, vol, thr, platt, subs, ctx, n_boot=N_BOOT, seed=BOOT_SEED, method_c=c_scores
        ),
        "sensitivity": {},
    }
    for name in ("external_primary_90d", "external_primary_365d"):
        k2, y2, lg2, v2, _ = build(co[name])
        lg2, c2 = split(lg2)
        report["sensitivity"][name] = X.analyse(
            y2, lg2, v2, thr, platt, n_boot=N_BOOT, seed=BOOT_SEED, method_c=c2
        )
    cov = {
        r["exam_key"]: r
        for r in _json(DATA / "processed/prostate_mri_us_biopsy/v1/crop_coverage.json")
    }
    keep = np.array(
        [
            (cov[k].get("prostate_cov_gland") or 1) >= 0.95
            and (cov[k].get("lesion_cov") or 1) >= 0.9
            for k in keys
        ]
    )
    noflag = ~extra["flag_any"]
    for name, m in (("coverage_exclusion", keep), ("exclude_acquisition_flags", noflag)):
        report["sensitivity"][name] = X.analyse(
            y[m],
            {c: [s[m] for s in v] for c, v in lg.items()},
            vol[m],
            thr,
            platt,
            n_boot=N_BOOT,
            seed=BOOT_SEED,
            method_c=[s[m] for s in c_scores] if c_scores is not None else None,
        )
    usab = _json(DATA / "splits/external_cohorts_v1.json")["usability"]
    sec = co["external_secondary"]
    hb = [i for i, k in enumerate(sec.exam_keys) if usab[k]["HBV"][0]]
    sub = type(sec)(
        "secondary_hbv",
        tuple(sec.exam_keys[i] for i in hb),
        tuple(sec.labels[i] for i in hb),
        "external_test",
        "",
        "",
    )
    k3, y3, lg3, v3, miss3 = build(sub, cfgs=["hbv"])
    report["sensitivity"]["secondary_hbv_usable"] = {
        "n": len(k3),
        "unscored": len(miss3),
        "hbv_per_seed_auroc": [round(X.fast_auroc(y3, s), 4) for s in lg3["hbv"]],
    }
    return report, keys, y, lg_all


def cmd_rehearse(_args) -> None:
    """Random scores through the full post-inference path; no metric is printed or saved."""
    man = _json(MANIFEST)
    co = load_cohorts(DATA / "splits/eval_cohorts_v1.json")
    union = sorted({k for c in man["cohorts"] for k in co[c].exam_keys})
    rng = np.random.default_rng(0)
    scores = {
        c: [dict(zip(union, rng.normal(size=len(union)).tolist(), strict=True)) for _ in SEEDS]
        for c in (*CONFIGS, C_KEY)
    }
    report, keys, _, lg = analyse_scores(man, co, scores, union)
    print(
        json.dumps(
            {
                "rehearsal": "random scores; metrics withheld",
                "primary_n": len(keys),
                "unscored": report["E3_unscored_exams"],
                "score_sets": {c: len(v) for c, v in lg.items()},
                "sections": sorted(report["primary_cohort"]),
                "method_c_sections": sorted(report["primary_cohort"].get("method_c", {})),
                "sensitivity_analyses": sorted(report["sensitivity"]),
            },
            indent=1,
        )
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "cmd",
        choices=[
            "manifest",
            "check-checkpoints",
            "dev-ensemble",
            "dry-run-dev",
            "rehearse",
            "lock",
            "run",
        ],
    )
    ap.add_argument("--approval", help="lead decision id authorizing the lock (lock only)")
    args = ap.parse_args()
    {
        "manifest": cmd_manifest,
        "check-checkpoints": cmd_check_checkpoints,
        "dev-ensemble": cmd_dev_ensemble,
        "dry-run-dev": cmd_dry_run_dev,
        "rehearse": cmd_rehearse,
        "lock": cmd_lock,
        "run": cmd_run,
    }[args.cmd](args)


if __name__ == "__main__":
    main()
