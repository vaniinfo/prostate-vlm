"""Pre-flight checks before (re)starting GPU experiments.

Read-only. Verifies the code version, data/split hashes, GPU, RAM and disk,
and writes a machine-readable report. Never stops other processes.

    python scripts/preflight_check.py --reference-run outputs/runs/<completed cv run> \
        --out outputs/queue/preflight_<name>.json

Exit code 1 if a hard check fails (dirty tree, hash mismatch, too little GPU
memory or disk).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prostate_vlm.evaluation.cohorts import load_cohorts, verify_cohort_definition  # noqa: E402
from prostate_vlm.training.cv import load_folds  # noqa: E402

TEST_COHORT_SHA16 = "4be8ea72c3ce654d"  # picai_research_test, recorded in EXPERIMENT_REGISTRY.md


def sh(*cmd: str) -> str:
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False).stdout.strip()


def file_sha256(path: Path, chunk: int = 1 << 24) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while b := fh.read(chunk):
            h.update(b)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--reference-run", type=Path, required=True)
    ap.add_argument("--data-root", type=Path, default=ROOT / "data")
    ap.add_argument("--min-gpu-gb", type=float, default=4.0)
    ap.add_argument("--min-disk-gb", type=float, default=50.0)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    checks: list[dict] = []

    def check(name: str, ok: bool, detail, hard: bool = True) -> None:
        checks.append({"check": name, "ok": bool(ok), "hard": hard, "detail": detail})

    # code version
    commit = sh("git", "rev-parse", "HEAD")
    dirty = sh("git", "status", "--porcelain")
    check("git_clean_tree", not dirty, {"commit": commit, "dirty_entries": len(dirty.splitlines())})

    # splits and cohorts vs the hashes recorded by the reference (completed) run
    ref = json.loads((args.reference_run / "results" / "results.json").read_text("utf-8"))
    folds = load_folds(args.data_root / "splits" / ref["folds"]["file"])  # verifies own hash
    check("cv_folds_hash", folds["sha256"] == ref["folds"]["sha256"], folds["sha256"][:16])
    cohorts = load_cohorts(args.data_root / "splits" / "eval_cohorts_v1.json")  # verifies hashes
    for key in ("train_pool", "eval_pool"):
        c = cohorts[ref[key]["name"]]
        check(
            f"{key}_hash",
            c.content_hash() == ref[key]["sha256"],
            {
                "cohort": c.name,
                "n": len(c.labels),
                "pos": int(sum(c.labels)),
                "sha16": c.content_hash()[:16],
            },
        )
    t = cohorts["picai_research_test"]
    check(
        "research_test_hash",
        t.content_hash()[:16] == TEST_COHORT_SHA16,
        {"n": len(t.labels), "pos": int(sum(t.labels))},
    )
    lock = ROOT / "configs" / "locks" / "external_cohorts_v1.lock.json"
    for name in (
        "external_primary",
        "external_secondary",
        "external_primary_90d",
        "external_primary_365d",
    ):
        try:
            verify_cohort_definition(lock, cohorts[name])
            check(f"external_lock_{name}", True, "matches lock")
        except Exception as e:  # noqa: BLE001
            check(f"external_lock_{name}", False, str(e))

    # tensor cache (no hash was recorded at build time: record one now as a baseline)
    cache = args.data_root / "processed" / "picai" / "v1_ds2"
    t0 = time.time()
    cache_info = {
        "images_npy_sha256": file_sha256(cache / "images.npy"),
        "index_json_sha256": file_sha256(cache / "index.json"),
        "images_npy_mtime_utc": time.strftime(
            "%Y-%m-%dT%H:%M:%SZ", time.gmtime((cache / "images.npy").stat().st_mtime)
        ),
        "reference_run_created_utc": json.loads(
            (args.reference_run / "metadata.json").read_text("utf-8")
        )["created_at_utc"],
        "hash_seconds": round(time.time() - t0, 1),
    }
    check(
        "tensor_cache_older_than_reference_run",
        cache_info["images_npy_mtime_utc"] < cache_info["reference_run_created_utc"],
        cache_info,
    )

    # training code unchanged since the reference run (cv stage)
    ref_meta = json.loads((args.reference_run / "metadata.json").read_text("utf-8"))
    ref_commit = ref_meta["git"]["commit"]
    paths = [
        "src/prostate_vlm/training",
        "src/prostate_vlm/models/cnn3d.py",
        "src/prostate_vlm/data",
        "configs/cv_cnn3d.yaml",
        "configs/baseline_cnn3d.yaml",
        "configs/base.yaml",
    ]
    changed = sh("git", "diff", "--name-only", ref_commit, "HEAD", "--", *paths).splitlines()
    check(
        "training_code_vs_reference_commit",
        True,
        {
            "reference_commit": ref_commit[:7],
            "changed_files": changed,
            "note": "changes must be additive only (reviewed manually)",
        },
        hard=False,
    )

    # resources
    try:
        import torch

        free, total = torch.cuda.mem_get_info()
        check(
            "gpu_free_memory",
            free / 1e9 >= args.min_gpu_gb,
            {
                "free_gb": round(free / 1e9, 1),
                "total_gb": round(total / 1e9, 1),
                "device": torch.cuda.get_device_name(0),
            },
        )
    except Exception as e:  # noqa: BLE001
        check("gpu_free_memory", False, str(e))
    smi = sh("nvidia-smi", "--query-gpu=memory.used,utilization.gpu", "--format=csv,noheader")
    check("gpu_utilization", True, smi, hard=False)
    du = shutil.disk_usage(ROOT)
    check(
        "disk_free_repo_drive",
        du.free / 1e9 >= args.min_disk_gb,
        {"drive": str(ROOT.drive or ROOT.anchor), "free_gb": round(du.free / 1e9, 1)},
    )
    try:
        import psutil

        vm = psutil.virtual_memory()
        check(
            "ram_available",
            vm.available / 1e9 >= 16,
            {"available_gb": round(vm.available / 1e9, 1), "total_gb": round(vm.total / 1e9, 1)},
        )
    except ImportError:
        pass

    ok = all(c["ok"] for c in checks if c["hard"])
    report = {
        "time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "ok": ok,
        "reference_run": args.reference_run.name,
        "checks": checks,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    for c in checks:
        tag = ("OK  " if c["ok"] else "FAIL") + ("" if c["hard"] else " (info)")
        print(f"{tag} {c['check']}: {c['detail']}")
    print("PREFLIGHT", "PASSED" if ok else "FAILED", "->", args.out)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
