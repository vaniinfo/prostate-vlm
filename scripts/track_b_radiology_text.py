"""Track B feasibility review: radiology-only text, label provenance and
quantitative-description feasibility (aggregate numbers only).

Regenerates every number in docs/TRACK_B_FEASIBILITY_REVIEW.md that is not
already produced by ``scripts/annotation_text_analysis.py``:

* PI-CAI ``radiology_only`` texts (schema b1): frequency table with csPCa rate,
  long tail, singletons, concept value distributions, numeric-vs-semantic
  diversity (how many texts collapse when lesion order / numbers are ignored);
* target-label proxies: text-only lookup AUROC (train -> research test), max
  PI-RADS-only AUROC, lesion-count-only AUROC, each also restricted to
  histopathology-verified exams;
* ``label_provenance`` counts and the PI-RADS of each provenance group;
* lesion-index gaps (a histopathology-only lesion hidden in the numbering);
* the label-free ("target_free", no numbers) texts and the InfoNCE
  same-text probability;
* external (Prostate-MRI-US-Biopsy) ``radiology_only`` texts, UCLA scores and
  vocabulary overlap with PI-CAI;
* feasibility facts for quantitative MRI-derived descriptions: AI gland-mask
  volume agreement between AI models and with the reported prostate volume,
  and whole-gland ADC medians by centre / dataset (development cohort only).

No image model is trained or evaluated. Nothing here is used for model
selection. Output: ``outputs/reports/track_b_radiology_text.json`` (aggregate,
no exam keys, no per-patient rows). CPU only.

Usage::

    CUDA_VISIBLE_DEVICES= python -X utf8 scripts/track_b_radiology_text.py
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from prostate_vlm.data import contract, text
from prostate_vlm.evaluation import metrics as M
from prostate_vlm.evaluation.cohorts import load_cohorts

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
N_BOOT = 2000
TOP_K = 15


def r3(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 3)


def auc_ci(y, s) -> dict:
    d = M.bootstrap(M.auroc, np.asarray(y), np.asarray(s, dtype=float), n_boot=N_BOOT).to_dict()
    return {k: (r3(v) if isinstance(v, float) else v) for k, v in d.items()}


def lookup_auc(key_of, label, train_keys, test_keys) -> dict:
    """Score each test exam with the training csPCa rate of its key (prior if unseen)."""
    rate = defaultdict(list)
    for k in train_keys:
        rate[key_of[k]].append(label[k])
    prior = float(np.mean([label[k] for k in train_keys]))
    s = [np.mean(rate[key_of[k]]) if key_of[k] in rate else prior for k in test_keys]
    y = [label[k] for k in test_keys]
    out = auc_ci(y, s)
    out["n"] = len(y)
    out["n_pos"] = int(sum(y))
    out["test_keys_unseen_in_train"] = int(sum(key_of[k] not in rate for k in test_keys))
    out["distinct_keys_in_train"] = len(rate)
    return out


def rate_table(values: dict, label: dict, keys) -> list[dict]:
    by = defaultdict(list)
    for k in keys:
        if label.get(k) is not None:
            by[values[k]].append(label[k])
    rows = []
    for v in sorted(by, key=lambda x: (x is None, str(x))):
        ys = by[v]
        rows.append(
            {"value": v, "n": len(ys), "n_cspca": int(sum(ys)), "cspca_rate": r3(np.mean(ys))}
        )
    return rows


def structure(t: text.AnnotationText) -> dict:
    """Concept-level views of one radiology_only text."""
    st = t.statements
    concepts = tuple(sorted({s.concept for s in st}))
    les = [s.value for s in st if s.concept in ("lesion_pirads", "lesion_other_score")]
    scores = [v[-1] for v in les]
    idx = [v[0] for v in les]
    n = next((s.value for s in st if s.concept == "n_mri_lesions"), None)
    mx = next((s.value for s in st if s.concept == "max_pirads"), None)
    seq = next((tuple(s.value) for s in st if s.concept == "sequences_available"), ())
    return {
        "concepts": concepts,
        "ordered_scores": tuple(scores),
        "sorted_scores": tuple(sorted(scores, reverse=True)),
        "n": n,
        "max": mx if mx is not None else (max(scores) if scores else None),
        "idx": tuple(idx),
        "seq": seq,
    }


def diversity(texts: dict, keys) -> dict:
    """How many distinct texts remain when information is progressively removed."""
    S = {k: structure(texts[k]) for k in keys}
    lv = {
        "L0_distinct_texts": {k: texts[k].canonical_key for k in keys},
        "L1_ignore_lesion_order_and_index": {
            k: (S[k]["seq"], S[k]["n"], S[k]["sorted_scores"]) for k in keys
        },
        "L2_lesion_count_and_max_score": {k: (S[k]["seq"], S[k]["n"], S[k]["max"]) for k in keys},
        "L3_max_score_only": {k: (S[k]["seq"], S[k]["max"]) for k in keys},
        "L4_concept_set_only": {k: (S[k]["seq"], S[k]["concepts"]) for k in keys},
    }
    return {name: len(set(m.values())) for name, m in lv.items()}, S


def freq_table(texts: dict, keys, label: dict, k_top: int) -> dict:
    ck = {k: texts[k].canonical_key for k in keys}
    freq = Counter(ck.values())
    example = {}
    for k in keys:
        example.setdefault(ck[k], texts[k].text)
    by = defaultdict(list)
    for k in keys:
        if label.get(k) is not None:
            by[ck[k]].append(label[k])
    n = len(keys)
    sizes = sorted(freq.values(), reverse=True)
    top = []
    cum = 0
    for rank, (c, m) in enumerate(freq.most_common(k_top), 1):
        cum += m
        top.append(
            {
                "rank": rank,
                "text": example[c],
                "n": m,
                "share": r3(m / n),
                "cum_share": r3(cum / n),
                "cspca_rate": r3(np.mean(by[c])) if by[c] else None,
                "n_labelled": len(by[c]),
            }
        )
    tail = [c for c, m in freq.items() if m <= 5]
    return {
        "n_exams": n,
        "distinct_texts": len(freq),
        "singletons": sum(1 for m in sizes if m == 1),
        "texts_with_n_le_5": len(tail),
        "exams_in_texts_with_n_le_5": int(sum(freq[c] for c in tail)),
        "texts_with_n_ge_10": sum(1 for m in sizes if m >= 10),
        "share_top1": r3(sizes[0] / n),
        "share_top5": r3(sum(sizes[:5]) / n),
        "share_top10": r3(sum(sizes[:10]) / n),
        "texts_covering_90pct_exams": int(np.searchsorted(np.cumsum(sizes) / n, 0.9) + 1),
        "same_text_pair_probability": r3(sum(m * m for m in sizes) / n**2),
        "label_mixed_texts": sum(1 for c in by if 0 < sum(by[c]) < len(by[c])),
        "label_pure_texts": sum(1 for c in by if sum(by[c]) in (0, len(by[c]))),
        "exams_in_label_pure_texts": int(
            sum(len(by[c]) for c in by if sum(by[c]) in (0, len(by[c])))
        ),
        "top": top,
    }


def picai_section(recs, co, excluded) -> dict:
    keys_all = [r.key for r in recs]
    R = {r.key: r for r in recs}
    lab = {r.key: int(bool(r.case_cspca)) for r in recs}
    tr = list(co["picai_research_train"].exam_keys)
    te = list(co["picai_research_test"].exam_keys)
    dev_eval = list(co["picai_dev_pool_eval"].exam_keys)
    out: dict = {"n_records": len(recs), "n_excluded_by_rule": len(excluded)}

    rad = {k: text.generate(R[k], "radiology_only", include_clinical=False) for k in keys_all}
    free = {k: text.generate(R[k], "target_free", include_clinical=False) for k in keys_all}

    # ---- A. label-free texts
    out["label_free"] = freq_table(free, keys_all, lab, 10)
    out["label_free_1499"] = {
        "distinct_texts": len({free[k].canonical_key for k in keys_all if k not in excluded}),
        "same_text_pair_probability": freq_table(
            free, [k for k in keys_all if k not in excluded], lab, 1
        )["same_text_pair_probability"],
    }
    # What a listed lesion means: PI-RADS of listed lesions by listed count
    lf_n = {k: structure(free[k])["n"] for k in keys_all}
    out["label_free_by_count"] = []
    for n in sorted(set(lf_n.values())):
        ks = [k for k in keys_all if lf_n[k] == n]
        out["label_free_by_count"].append(
            {
                "n_listed": n,
                "n_exams": len(ks),
                "cspca_rate": r3(np.mean([lab[k] for k in ks])),
                "max_pirads_le2": sum(
                    R[k].max_pirads is not None and R[k].max_pirads <= 2 for k in ks
                ),
                "max_pirads_ge3": sum(
                    R[k].max_pirads is not None and R[k].max_pirads >= 3 for k in ks
                ),
                "mri_negative_no_histopathology": sum(
                    R[k].label_provenance == "mri_negative_no_histopathology" for k in ks
                ),
            }
        )
    lp = Counter(les.pirads for k in keys_all for les in R[k].lesions if les.pirads is not None)
    out["listed_lesion_pirads_distribution"] = {str(k): v for k, v in sorted(lp.items())}
    out["exams_with_ge1_listed_lesion"] = sum(bool(R[k].lesions) for k in keys_all)
    out["label_free_lookup_auc_test"] = lookup_auc(
        {k: free[k].canonical_key for k in keys_all}, lab, tr, te
    )

    # ---- B. radiology-only texts
    out["radiology_only"] = freq_table(rad, keys_all, lab, TOP_K)
    out["radiology_only_1499_distinct"] = len(
        {rad[k].canonical_key for k in keys_all if k not in excluded}
    )
    div, S = diversity(rad, keys_all)
    out["diversity_levels"] = div
    out["concept_sets"] = {
        "|".join(c): n for c, n in Counter(S[k]["concepts"] for k in keys_all).items()
    }
    out["sequence_sets"] = {
        "|".join(c): n for c, n in Counter(S[k]["seq"] for k in keys_all).items()
    }
    # texts that differ only by lesion order (same sorted multiset, different order)
    grp = defaultdict(set)
    for k in keys_all:
        grp[S[k]["sorted_scores"]].add(S[k]["ordered_scores"])
    out["score_multisets_with_several_orders"] = sum(1 for v in grp.values() if len(v) > 1)
    out["texts_differing_only_by_order"] = sum(len(v) - 1 for v in grp.values())

    # concept value distributions
    out["max_pirads"] = rate_table({k: R[k].max_pirads for k in keys_all}, lab, keys_all)
    out["n_listed_on_mri"] = rate_table({k: S[k]["n"] for k in keys_all}, lab, keys_all)
    out["n_lesion_rows_in_marksheet"] = dict(
        sorted(Counter(len(R[k].lesions) for k in keys_all).items())
    )
    out["lesion_pirads_status"] = dict(
        Counter(les.pirads_status for k in keys_all for les in R[k].lesions)
    )
    out["distinct_ordered_score_lists"] = len({S[k]["ordered_scores"] for k in keys_all})
    out["distinct_sorted_score_multisets"] = len({S[k]["sorted_scores"] for k in keys_all})
    out["lesions_per_exam_with_pirads_ge3"] = dict(
        sorted(
            Counter(
                sum(1 for les in R[k].lesions if les.pirads is not None and les.pirads >= 3)
                for k in keys_all
            ).items()
        )
    )

    # label provenance
    prov = {k: R[k].label_provenance for k in keys_all}
    out["label_provenance"] = {
        p: {
            "n": sum(prov[k] == p for k in keys_all),
            "n_cspca": sum(prov[k] == p and lab[k] for k in keys_all),
            "max_pirads": dict(
                sorted(Counter(R[k].max_pirads for k in keys_all if prov[k] == p).items())
            ),
        }
        for p in sorted(set(prov.values()))
    }
    negs = [k for k in keys_all if not lab[k]]
    out["negatives_total"] = len(negs)
    out["negatives_mri_only"] = sum(prov[k] == "mri_negative_no_histopathology" for k in negs)
    out["histopath_type_counts"] = dict(
        Counter(str(R[k].histopath_type) for k in keys_all).most_common()
    )
    pir_le2 = [k for k in keys_all if R[k].max_pirads is not None and R[k].max_pirads <= 2]
    out["max_pirads_le2"] = {
        "n": len(pir_le2),
        "with_histopathology": sum(prov[k] == "histopathology" for k in pir_le2),
        "cspca_with_histopathology": sum(lab[k] for k in pir_le2),
        "unbiopsied": sum(prov[k] == "mri_negative_no_histopathology" for k in pir_le2),
    }
    pir_ge3 = [k for k in keys_all if R[k].max_pirads is not None and R[k].max_pirads >= 3]
    out["max_pirads_ge3_without_histopathology"] = sum(prov[k] != "histopathology" for k in pir_ge3)
    for name, ks in (("research_train", tr), ("research_test", te)):
        out[f"provenance_{name}"] = {
            "n": len(ks),
            "n_cspca": sum(lab[k] for k in ks),
            "n_negative": sum(1 - lab[k] for k in ks),
            "negatives_mri_only": sum(
                prov[k] == "mri_negative_no_histopathology" and not lab[k] for k in ks
            ),
        }

    # index gaps: a histopathology-only lesion shifts the numbering of MRI lesions
    gap = [
        k
        for k in keys_all
        if S[k]["idx"] and tuple(S[k]["idx"]) != tuple(range(1, len(S[k]["idx"]) + 1))
    ]
    hidden = [
        k
        for k in keys_all
        if any(les.pirads_status == "not_identified_on_mri" for les in R[k].lesions)
    ]
    out["histopathology_only_lesions"] = {
        "exams_with_any": len(hidden),
        "cspca_rate_of_those": r3(np.mean([lab[k] for k in hidden])) if hidden else None,
        "exams_with_visible_index_gap_in_radiology_text": len(gap),
        "cspca_in_gap_exams": int(sum(lab[k] for k in gap)),
        "gap_exams_in_research_test": sum(k in set(te) for k in gap),
    }

    # proxies: AUROC on research test (descriptive; no image model; no selection)
    ck = {k: rad[k].canonical_key for k in keys_all}
    mx = {k: R[k].max_pirads for k in keys_all}
    nl = {k: S[k]["n"] for k in keys_all}
    histo_te = [k for k in te if prov[k] == "histopathology"]
    histo_tr = [k for k in tr if prov[k] == "histopathology"]
    out["proxy_auroc_research_test"] = {
        "radiology_text_lookup": lookup_auc(ck, lab, tr, te),
        "max_pirads_raw": {**auc_ci([lab[k] for k in te], [mx[k] for k in te]), "n": len(te)},
        "max_pirads_lookup": lookup_auc(mx, lab, tr, te),
        "n_listed_lookup": lookup_auc(nl, lab, tr, te),
        "histopathology_only__radiology_text_lookup": lookup_auc(ck, lab, histo_tr, histo_te),
        "histopathology_only__max_pirads_raw": {
            **auc_ci([lab[k] for k in histo_te], [mx[k] for k in histo_te]),
            "n": len(histo_te),
            "n_pos": sum(lab[k] for k in histo_te),
        },
    }
    out["proxy_auroc_dev_pool_eval_max_pirads_raw"] = {
        **auc_ci([lab[k] for k in dev_eval], [mx[k] for k in dev_eval]),
        "n": len(dev_eval),
    }
    out["proxy_sensitivity_specificity_test_pirads_ge3"] = {
        "sensitivity": r3(np.mean([mx[k] >= 3 for k in te if lab[k]])),
        "specificity": r3(np.mean([mx[k] < 3 for k in te if not lab[k]])),
    }
    return out, rad


def external_section(recs, cohort_keys, picai_rad) -> dict:
    R = {r.key: r for r in recs}
    keys = [r.key for r in recs]
    lab = {r.key: (None if r.case_cspca is None else int(r.case_cspca)) for r in recs}
    rad = {k: text.generate(R[k], "radiology_only", include_clinical=False) for k in keys}
    out = {"n_records": len(recs)}
    out["radiology_only"] = freq_table(rad, keys, lab, 10)
    div, S = diversity(rad, keys)
    out["diversity_levels"] = div
    out["label_provenance"] = dict(Counter(R[k].label_provenance for k in keys))
    out["ucla_score_distribution_per_target"] = {
        str(k): v
        for k, v in sorted(
            Counter(les.other_score for k in keys for les in R[k].lesions).items(),
            key=lambda x: (x[0] is None, x[0]),
        )
    }
    out["targets_per_exam"] = dict(sorted(Counter(len(R[k].lesions) for k in keys).items()))
    mxu = {k: S[k]["max"] for k in keys}
    out["max_ucla_by_exam"] = rate_table(mxu, lab, keys)
    pk = set(cohort_keys)
    out["external_primary_max_ucla"] = rate_table(mxu, lab, [k for k in keys if k in pk])
    picai_strings = {t.text for t in picai_rad.values()}
    picai_ck = {t.canonical_key for t in picai_rad.values()}
    out["vocabulary_overlap_with_picai"] = {
        "external_texts_identical_to_a_picai_text": len(
            {rad[k].canonical_key for k in keys} & picai_ck
        ),
        "external_exams_with_text_seen_in_picai": sum(rad[k].text in picai_strings for k in keys),
    }
    lp = [k for k in keys if k in pk and lab[k] is not None and mxu[k] is not None]
    out["external_primary_max_ucla_auroc_descriptive"] = {
        **auc_ci([lab[k] for k in lp], [mxu[k] for k in lp]),
        "n": len(lp),
        "note": "radiologist score vs biopsy label; descriptive only, no model, no selection",
    }
    return out


def quantitative_feasibility(recs, ext, co) -> dict:
    R = {r.key: r for r in recs}
    gm = json.loads(
        (DATA / "interim/picai/full/gland_mask_centres.json").read_text(encoding="utf-8")
    )
    qa = json.loads((DATA / "interim/picai/full/qa_metrics.json").read_text(encoding="utf-8"))
    out: dict = {}
    models = sorted({m for v in gm.values() for m in v["c"]})
    vol = {m: {k: v["c"][m][1] for k, v in gm.items() if m in v["c"]} for m in models}
    out["ai_mask_models"] = {m: len(vol[m]) for m in models}

    def agree(a: dict, b: dict) -> dict:
        ks = [k for k in a if k in b and a[k] and b[k] and a[k] > 0 and b[k] > 0]
        x = np.array([a[k] for k in ks])
        y = np.array([b[k] for k in ks])
        lr = np.log(x / y)
        rel = np.abs(x - y) / ((x + y) / 2)
        return {
            "n": len(ks),
            "spearman": r3(spearmanr(x, y).statistic),
            "median_ratio": r3(np.exp(np.median(lr))),
            "ratio_95pct_limits": [
                r3(np.exp(np.percentile(lr, 2.5))),
                r3(np.exp(np.percentile(lr, 97.5))),
            ],
            "median_abs_rel_diff": r3(np.median(rel)),
            "share_rel_diff_gt_20pct": r3(np.mean(rel > 0.2)),
        }

    reported = {r.key: r.prostate_volume_ml for r in recs if r.prostate_volume_ml}
    out["picai_reported_volume_available"] = len(reported)
    out["picai_ai_vs_ai"] = {
        f"{a}_vs_{b}": agree(vol[a], vol[b]) for i, a in enumerate(models) for b in models[i + 1 :]
    }
    out["picai_ai_vs_reported"] = {m: agree(vol[m], reported) for m in models}
    out["picai_ai_volume_median_iqr"] = {
        m: [r3(np.percentile(list(vol[m].values()), q)) for q in (25, 50, 75)] for m in models
    }
    out["picai_reported_volume_median_iqr"] = [
        r3(np.percentile(list(reported.values()), q)) for q in (25, 50, 75)
    ]
    qvol = {k: v.get("gland_volume_ml") for k, v in qa.items()}
    out["picai_qa_gland_volume_equals_mask_model"] = {
        m: int(
            sum(
                k in vol[m] and qvol[k] is not None and abs(qvol[k] - vol[m][k]) < 0.05
                for k in qvol
            )
        )
        for m in models
    }

    # whole-gland ADC median by centre (acquisition variability), development cohort only
    dev = set(co["picai_research_train"].exam_keys)
    adc = defaultdict(list)
    for k in dev:
        v = qa.get(k, {}).get("adc_gland_median")
        if v:
            adc[R[k].center or "unknown"].append(v)
    out["picai_dev_adc_gland_median_by_centre"] = {
        c: {"n": len(v), "p25_p50_p75": [r3(np.percentile(v, q)) for q in (25, 50, 75)]}
        for c, v in sorted(adc.items())
    }
    eqa = json.loads(
        (DATA / "interim/prostate_mri_us_biopsy/full/qa_metrics.json").read_text(encoding="utf-8")
    )
    ev = [v["adc_gland_median"] for v in eqa.values() if v.get("adc_gland_median")]
    out["external_adc_gland_median"] = {
        "n": len(ev),
        "p25_p50_p75": [r3(np.percentile(ev, q)) for q in (25, 50, 75)],
    }
    erep = {r.key: r.prostate_volume_ml for r in ext if r.prostate_volume_ml}
    egv = {k: v.get("gland_volume_ml") for k, v in eqa.items() if v.get("gland_volume_ml")}
    out["external_semiauto_vs_reported"] = agree(egv, erep)

    # single-quantity association with csPCa on the research TRAIN cohort only
    lab = {r.key: int(bool(r.case_cspca)) for r in recs}
    trk = [k for k in co["picai_research_train"].exam_keys if qa.get(k, {}).get("adc_gland_median")]
    y = [lab[k] for k in trk]
    out["picai_train_single_quantity_auroc"] = {
        "n": len(trk),
        "n_pos": int(sum(y)),
        "lower_whole_gland_adc_median": auc_ci(y, [-qa[k]["adc_gland_median"] for k in trk]),
        "smaller_ai_gland_volume": auc_ci(y, [-qa[k]["gland_volume_ml"] for k in trk]),
        "note": "whole-gland, not lesion, quantities; train cohort; descriptive only",
    }
    # expert lesion masks exist only for csPCa-positive exams
    pos = [r for r in recs if r.case_cspca]
    neg = [r for r in recs if not r.case_cspca]
    out["expert_lesion_mask_components"] = {
        "positives_with_ge1_component": sum(bool(r.mask_lesions) for r in pos),
        "n_positives": len(pos),
        "negatives_with_ge1_component": sum(bool(r.mask_lesions) for r in neg),
        "n_negatives": len(neg),
    }
    return out


def main() -> None:
    co = load_cohorts(DATA / "splits" / "eval_cohorts_v1.json")
    excluded = set(
        json.loads((DATA / "splits" / "exclusions_v1.json").read_text(encoding="utf-8"))["exams"]
    )
    picai = list(contract.read_records(DATA / "interim/picai/full/exams.jsonl"))
    ext = list(contract.read_records(DATA / "interim/prostate_mri_us_biopsy/full/exams.jsonl"))
    res: dict = {"schema_version": text.SCHEMA_VERSION, "n_boot": N_BOOT}
    res["picai"], picai_rad = picai_section(picai, co, excluded)
    res["prostate_mri_us_biopsy"] = external_section(
        ext, co["external_primary"].exam_keys, picai_rad
    )
    res["quantitative_feasibility"] = quantitative_feasibility(picai, ext, co)
    out = ROOT / "outputs" / "reports" / "track_b_radiology_text.json"
    out.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
