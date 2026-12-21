"""Create versioned patient-level split manifests for PI-CAI and run leakage checks.

Splits are built from the clinical table (all 1,500 exams), independent of
which images are on disk, so they never change when more data is downloaded.

Usage:
    python scripts/make_splits.py                  # writes <data_root>/splits/picai_*_v1.json

Stratification: csPCa label x centre at patient level. The PROSTATEx->PI-CAI
mapping from picai_labels is recorded so that PROSTATEx is never used as an
independent evaluation set.

If the Prostate-MRI-US-Biopsy records exist
(``interim/prostate_mri_us_biopsy/<tag>/exams.jsonl``), a second manifest
``picai_dev_<v>_external`` adds the *whole* dataset as ``external_test`` and an
eligibility list is written (complete bpMRI + biopsy label, earliest exam per
patient). Voxel-content hashes from every inspected tag are used for the
duplicate-image check.
"""

from __future__ import annotations

import argparse
import copy
import json
from collections import Counter

from prostate_vlm.data import contract, picai
from prostate_vlm.data import splitting as sp
from prostate_vlm.utils.config import load_config
from prostate_vlm.utils.paths import ProjectPaths


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", default="configs/base.yaml")
    ap.add_argument("--seed", type=int, default=20261221)
    ap.add_argument("--version", default="v1")
    ap.add_argument(
        "--external-tag", default="full", help="inspect_dataset.py tag of the external records"
    )
    args = ap.parse_args()

    paths = ProjectPaths.from_config(load_config(args.config))
    labels = paths.raw / "picai" / "labels" / "repo"
    marks = picai.load_marksheet(labels / "clinical_information" / "marksheet.csv")
    units = [
        sp.SplitUnit("picai", pid, sid, f"csPCa={row['case_csPCa'] == 'YES'}|{row['center']}")
        for (pid, sid), row in sorted(marks.items())
    ]
    multi_centre = [
        p
        for p in {u.patient_id for u in units}
        if len({u.stratum.split("|")[1] for u in units if u.patient_id == p}) > 1
    ]

    # 10 fixed patient folds -> train 60 % / val 10 % / test 30 % (EXPERIMENTAL_DESIGN 1.1).
    # Study 2 later divides the train folds (4-9) into patient-disjoint pretraining
    # and downstream pools using the fold manifest, so pools never change.
    dev = sp.make_development_split(
        units,
        seed=args.seed,
        n_folds=10,
        test_folds=(0, 1, 2),
        val_folds=(3,),
        name=f"picai_dev_{args.version}",
    )
    cv = sp.make_cv_split(units, seed=args.seed, n_folds=10, name=f"picai_folds10_{args.version}")

    mapping = json.loads((labels / "additional_resources" / "ProstateX-mapping.json").read_text())
    links = {
        f"prostatex:{k.split('_')[0]}:{k}": "picai:{}:{}".format(*v.split("_"))
        for k, v in mapping.items()
    }
    in_picai = sum(1 for v in links.values() if v in dev.assignments)

    out = {}
    for m in (dev, cv):
        path = m.save(paths.splits / f"{m.name}.json")
        report = sp.check_leakage(m, cross_dataset_links=links)
        out[m.name] = {
            "file": path.name,
            "sha256": m.content_hash(),
            "counts": m.counts(),
            "leakage": report.summary_lines(),
            "passed": report.passed,
        }
    # stratum balance in the dev split
    strata = Counter()
    for u in units:
        strata[(dev.assignments[u.exam_key], u.stratum.split("|")[0])] += 1
    out["dev_cspca_by_split"] = {f"{s}/{c}": n for (s, c), n in sorted(strata.items())}
    out["prostatex_mapping"] = {
        "entries": len(mapping),
        "unique_prostatex_subjects": len({k.split("_")[0] for k in mapping}),
        "mapped_exams_present_in_picai": in_picai,
        "policy": "PROSTATEx excluded from independent evaluation (contained in PI-CAI)",
    }
    out["patients_seen_at_multiple_centres"] = len(multi_centre)
    dates = {f"picai:{p}:{s}": row["mri_date"] for (p, s), row in marks.items()}
    selection = {}
    for split in ("val", "test"):
        kept, dropped = sp.one_exam_per_patient(dev, split, dates)
        selection[split] = {"kept": kept, "dropped": dropped}
        out[f"{split}_one_exam_per_patient"] = {"kept": len(kept), "dropped": len(dropped)}
    (paths.splits / f"picai_dev_{args.version}_eval_exam_selection.json").write_text(
        json.dumps({"rule": "earliest mri_date per patient", **selection}, indent=1),
        encoding="utf-8",
    )
    # ---- official PI-CAI challenge folds (kept separate from our research splits)
    official_dir = (
        paths.raw / "picai" / "baseline_repo" / "src" / "picai_baseline" / "splits" / "picai"
    )
    if official_dir.exists():
        off = sp.official_picai_folds(official_dir, name=f"picai_official_folds5_{args.version}")
        missing = sorted(set(dev.assignments) - set(off.assignments))
        extra = sorted(set(off.assignments) - set(dev.assignments))
        rep = sp.check_leakage(off, cross_dataset_links=links)
        spanning = {p: s for p, s in off.split_of_patient().items() if len(s) > 1}
        path = off.save(paths.splits / f"{off.name}.json")
        cs = Counter()
        for (pid, sid), row in marks.items():
            k = f"picai:{pid}:{sid}"
            if k in off.assignments:
                cs[(off.assignments[k], row["case_csPCa"] == "YES")] += 1
        out[off.name] = {
            "file": path.name,
            "sha256": off.content_hash(),
            "counts": off.counts(),
            "cspca_by_fold": {
                f: f"{cs[(f, True)]}/{cs[(f, True)] + cs[(f, False)]}"
                for f in sorted({f for f, _ in cs})
            },
            "marksheet_exams_not_in_official_folds": len(missing),
            "official_exams_not_in_marksheet": len(extra),
            "patients_with_exams_in_several_folds": len(spanning),
            "leakage": rep.summary_lines(),
            "passed": rep.passed,
        }

    # ---- external test (whole dataset; never train/val/thresholds/prompts)
    ext_records_path = (
        paths.data_root / "interim" / "prostate_mri_us_biopsy" / args.external_tag / "exams.jsonl"
    )
    if ext_records_path.exists():
        ext = list(contract.read_records(ext_records_path))
        combined = copy.deepcopy(dev)
        combined.name = f"picai_dev_{args.version}_external"
        sp.add_external_test(
            combined,
            [
                sp.SplitUnit(r.dataset, r.patient_id, r.exam_id, f"csPCa={r.case_cspca}")
                for r in ext
            ],
        )
        hashes: dict[str, list[str]] = {}
        for f in sorted((paths.data_root / "interim").glob("*/*/content_hashes.json")):
            for k, by_seq in json.loads(f.read_text(encoding="utf-8")).items():
                hashes.setdefault(k, [])
                hashes[k] = sorted(set(hashes[k]) | set(by_seq.values()))
        report = sp.check_leakage(combined, exam_content_hashes=hashes, cross_dataset_links=links)
        path = combined.save(paths.splits / f"{combined.name}.json")
        out[combined.name] = {
            "file": path.name,
            "sha256": combined.content_hash(),
            "counts": combined.counts(),
            "exams_with_content_hashes": len(hashes),
            "leakage": report.summary_lines(),
            "passed": report.passed,
        }
        # eligibility for the primary external endpoint
        complete = {"T2W", "HBV", "ADC"}
        eligible = {r.key for r in ext if complete <= set(r.sequences) and r.case_cspca is not None}
        reasons = Counter(
            "missing_bpmri" if not complete <= set(r.sequences) else "no_label"
            for r in ext
            if r.key not in eligible
        )
        sub = copy.deepcopy(combined)
        sub.assignments = {k: v for k, v in sub.assignments.items() if k in eligible}
        kept, dropped = sp.one_exam_per_patient(
            sub, sp.ROLE_EXTERNAL_TEST, {r.key: r.exam_date or "" for r in ext}
        )
        label = {r.key: r.case_cspca for r in ext}
        (paths.splits / f"picai_dev_{args.version}_external_eligibility.json").write_text(
            json.dumps(
                {
                    "rule": "T2W+HBV+ADC, biopsy label in window, earliest exam per patient",
                    "kept": kept,
                    "dropped_later_exams": dropped,
                },
                indent=1,
            ),
            encoding="utf-8",
        )
        out["external_eligibility"] = {
            "exams": len(ext),
            "patients": len({r.patient_id for r in ext}),
            "ineligible": dict(reasons),
            "eligible_exams": len(eligible),
            "one_exam_per_patient": len(kept),
            "dropped_later_exams": len(dropped),
            "cspca_in_kept": dict(Counter(str(label[k]) for k in kept)),
        }

    out["seed"] = args.seed
    summary = paths.splits / f"picai_splits_{args.version}_summary.json"
    summary.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
