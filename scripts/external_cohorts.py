"""External cohort (Prostate-MRI-US-Biopsy): sequence usability, biopsy-window
sensitivity analysis and the locked evaluation cohorts.

Sequence usability is decided from QA metrics only (never from labels or model
outputs):

* T2W usable: present and readable.
* ADC usable: present; field of view covers >= 50 % of the T2W grid; gland
  median ADC within [400, 2500] x 1e-6 mm^2/s; <= 30 % of gland voxels zero.
* HBV usable: present; field of view >= 50 %; and the diffusion acquisition is
  not non-diagnostic. HBV and ADC come from the same acquisition, so when the
  ADC shows the no-signal pattern (gland zero fraction > 30 %) HBV is marked
  unusable too. A unit problem of the ADC alone does not affect HBV.

Labels: for each window (0-90, 0-180, 0-365 days after MRI) the earliest
biopsy session in the window gives the exam label (max grade group over all its
cores). A negative label is **ambiguous** when the session contains a core with
cancer reported (length or % > 0) but no Gleason grade, because that cancer
could be grade group >= 2.

Cohorts (180-day window, provisional primary definition):
* ``external_primary``: complete usable T2W + HBV + ADC, unambiguous label,
  earliest eligible exam per patient.
* ``external_secondary``: any exam with T2W and an unambiguous label, earliest
  per patient, sequences possibly missing or unusable (robustness experiments).

Per-exam outputs (patient IDs) go to ``data/splits/`` (git-ignored); the report
in ``outputs/reports/`` has counts only.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from prostate_vlm.data import contract, pmub

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
WINDOWS = {"90d": (0, 90), "180d": (0, 180), "365d": (0, 365)}
PRIMARY_WINDOW = "180d"


def usability(rec: contract.ExamRecord, metrics: dict) -> dict[str, tuple[bool, str]]:
    m = metrics.get(rec.key, {})
    out: dict[str, tuple[bool, str]] = {}
    out["T2W"] = (True, "present") if "T2W" in rec.sequences else (False, "missing")
    if "ADC" not in rec.sequences:
        out["ADC"] = (False, "missing")
    else:
        med, zf = m.get("adc_gland_median"), m.get("adc_gland_zero_fraction")
        fov = m.get("fov_overlap_ADC")
        if fov is not None and fov < 0.5:
            out["ADC"] = (False, "fov<50%")
        elif zf is not None and zf > 0.30:
            out["ADC"] = (False, "no_signal")
        elif med is not None and not 400 <= med <= 2500:
            out["ADC"] = (False, "implausible_values")
        elif med is None:
            out["ADC"] = (True, "unchecked(no gland mask)")
        else:
            out["ADC"] = (True, "ok")
    if "HBV" not in rec.sequences:
        out["HBV"] = (False, "missing")
    elif (m.get("fov_overlap_HBV") or 1.0) < 0.5:
        out["HBV"] = (False, "fov<50%")
    elif out["ADC"][1] == "no_signal":
        out["HBV"] = (False, "dwi_non_diagnostic")
    else:
        out["HBV"] = (True, "ok")
    return out


def ambiguous(t2_uid: str, gap: int | None, tables: dict, mri_date) -> bool:
    """Negative label but the labelling session has graded-less cancer."""
    ci = {c: i for i, c in enumerate(tables["cores_columns"])}
    for r in tables["cores_by_mri"].get(t2_uid, []):
        d = tables["us_date"].get(r[ci["Series Instance UID (US)"]])
        if d is None or mri_date is None or (d - mri_date).days != gap:
            continue
        g = r[ci["Primary Gleason"]]
        length = r[ci["Cancer Length (mm)"]]
        pct = r[ci["% Cancer in Core"]]
        has_cancer = any(
            v is not None and not (isinstance(v, float) and np.isnan(v)) and v > 0
            for v in (length, pct)
        )
        if has_cancer and (g is None or (isinstance(g, float) and np.isnan(g))):
            return True
    return False


def earliest_per_patient(keys: list[str], dates: dict[str, str]) -> list[str]:
    by_p: dict[str, list[str]] = defaultdict(list)
    for k in keys:
        by_p[k.rsplit(":", 1)[0]].append(k)
    return sorted(min(v, key=lambda k: (dates.get(k) or "9999", k)) for v in by_p.values())


def quantiles(v: list[float]) -> dict:
    if not v:
        return {}
    a = np.asarray(v, float)
    return {
        "n": int(a.size),
        "min": int(a.min()),
        "q1": float(np.percentile(a, 25)),
        "median": float(np.median(a)),
        "q3": float(np.percentile(a, 75)),
        "max": int(a.max()),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tag", default="full")
    ap.add_argument("--version", default="v1")
    args = ap.parse_args()

    interim = DATA / "interim" / pmub.DATASET / args.tag
    records = list(contract.read_records(interim / "exams.jsonl"))
    metrics = json.loads((interim / "qa_metrics.json").read_text(encoding="utf-8"))
    uid_of_path = {r["path"]: r["series_uid"] for r in pmub.read_series_index(DATA)}
    tables = pmub.load_clinical_tables(DATA)
    dates = {r.key: r.exam_date or "" for r in records}

    use = {r.key: usability(r, metrics) for r in records}
    complete = {k for k, u in use.items() if all(u[s][0] for s in ("T2W", "HBV", "ADC"))}

    report: dict = {"n_exams": len(records), "n_patients": len({r.patient_id for r in records})}
    report["sequence_usability"] = {
        s: dict(Counter(u[s][1] for u in use.values())) for s in ("T2W", "HBV", "ADC")
    }
    report["complete_usable_bpmri_exams"] = len(complete)

    # all MRI->session gaps (direction check)
    all_gaps = []
    labels: dict[str, dict[str, dict]] = {w: {} for w in WINDOWS}
    for r in records:
        if "T2W" not in r.sequences:
            continue
        uid = uid_of_path[r.sequences["T2W"].path]
        mri_date = pmub._parse_date(r.exam_date or "")
        for w, win in WINDOWS.items():
            lab = pmub.exam_label(uid, mri_date, tables, window_days=win)
            if w == PRIMARY_WINDOW:
                all_gaps.extend(lab.get("gaps_days", []))
            if lab["status"] == "labelled":
                lab["ambiguous"] = lab["case_isup"] < 2 and ambiguous(
                    uid, lab["gap_days"], tables, mri_date
                )
            labels[w][r.key] = lab
    g = np.asarray(all_gaps)
    report["mri_to_biopsy_gaps_all_linked_sessions"] = {
        "sessions": int(g.size),
        "biopsy_before_mri": int((g < 0).sum()),
        "same_day": int((g == 0).sum()),
        "1-90": int(((g > 0) & (g <= 90)).sum()),
        "91-180": int(((g > 90) & (g <= 180)).sum()),
        "181-365": int(((g > 180) & (g <= 365)).sum()),
        ">365": int((g > 365).sum()),
    }

    cohorts: dict[str, dict] = {}
    report["windows"] = {}
    for w in WINDOWS:
        lab = labels[w]
        status = Counter(v["status"] for v in lab.values())
        amb = [k for k, v in lab.items() if v.get("ambiguous")]
        ok = [k for k, v in lab.items() if v["status"] == "labelled" and not v.get("ambiguous")]
        prim = earliest_per_patient([k for k in ok if k in complete], dates)
        sec = earliest_per_patient(ok, dates)
        pos = [k for k in prim if lab[k]["case_isup"] >= 2]
        neg_gg = Counter(lab[k]["case_isup"] for k in prim if lab[k]["case_isup"] < 2)
        report["windows"][w] = {
            "window_days": list(WINDOWS[w]),
            "exams_with_t2w": len(lab),
            "label_status": dict(status),
            "ambiguous_negative_labels": len(amb),
            "labelled_exams": len(ok),
            "labelled_exams_complete_usable_bpmri": len([k for k in ok if k in complete]),
            "primary_patients": len(prim),
            "primary_cspca_pos": len(pos),
            "primary_cspca_neg": len(prim) - len(pos),
            "primary_prevalence": round(len(pos) / max(1, len(prim)), 4),
            "primary_negatives_by_grade_group": {str(k): v for k, v in sorted(neg_gg.items())},
            "primary_gap_days": quantiles([lab[k]["gap_days"] for k in prim]),
            "primary_sampling": dict(Counter(lab[k]["histopath_type"] for k in prim)),
            "secondary_patients": len(sec),
            "secondary_cspca_pos": sum(lab[k]["case_isup"] >= 2 for k in sec),
        }
        cohorts[w] = {"primary": prim, "secondary": sec}

    # label agreement between windows on the primary-window cohort
    base = cohorts[PRIMARY_WINDOW]["primary"]
    for w in WINDOWS:
        if w == PRIMARY_WINDOW:
            continue
        both = [k for k in base if labels[w].get(k, {}).get("status") == "labelled"]
        changed = sum(
            (labels[w][k]["case_isup"] >= 2) != (labels[PRIMARY_WINDOW][k]["case_isup"] >= 2)
            for k in both
        )
        report["windows"][w]["label_changes_vs_180d_on_180d_primary"] = changed

    # primary cohort reconciliation: flagged DWI exams vs the 764-exam set of Phase 2
    old = json.loads(
        (DATA / "splits" / f"picai_dev_{args.version}_external_eligibility.json").read_text(
            encoding="utf-8"
        )
    )["kept"]
    unusable_dwi = [k for k, u in use.items() if not (u["ADC"][0] and u["HBV"][0])]
    report["reconciliation_with_phase2_selection"] = {
        "phase2_selected_patients": len(old),
        "phase2_selected_with_unusable_adc_or_hbv": sum(
            k in set(old) and k in set(unusable_dwi) for k in old
        ),
        "detail": dict(
            Counter(
                f"ADC:{use[k]['ADC'][1]}|HBV:{use[k]['HBV'][1]}"
                for k in old
                if k in set(unusable_dwi)
            )
        ),
        "phase2_selected_with_ambiguous_label": sum(
            labels[PRIMARY_WINDOW].get(k, {}).get("ambiguous", False) for k in old
        ),
    }

    out = {
        "definition": __doc__,
        "window": PRIMARY_WINDOW,
        "primary": cohorts[PRIMARY_WINDOW]["primary"],
        "secondary": cohorts[PRIMARY_WINDOW]["secondary"],
        "labels": {
            k: {
                "cspca": v["case_isup"] >= 2,
                "case_isup": v["case_isup"],
                "gap_days": v["gap_days"],
            }
            for k, v in labels[PRIMARY_WINDOW].items()
            if v["status"] == "labelled" and not v.get("ambiguous")
        },
        "usability": {k: {s: list(x) for s, x in u.items()} for k, u in use.items()},
        # pre-specified biopsy-window sensitivity cohorts (same rules, other windows)
        "sensitivity_windows": {
            w: {
                "primary": cohorts[w]["primary"],
                "labels": {
                    k: {"cspca": v["case_isup"] >= 2, "case_isup": v["case_isup"]}
                    for k, v in labels[w].items()
                    if v["status"] == "labelled" and not v.get("ambiguous")
                },
            }
            for w in WINDOWS
            if w != PRIMARY_WINDOW
        },
    }
    (DATA / "splits" / f"external_cohorts_{args.version}.json").write_text(
        json.dumps(out, indent=0), encoding="utf-8"
    )
    rep = ROOT / "outputs" / "reports" / pmub.DATASET / f"external_cohorts_{args.version}.json"
    rep.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
