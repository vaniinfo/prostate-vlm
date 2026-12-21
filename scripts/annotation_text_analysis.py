"""Quantitative analysis of annotation-derived clinical text (schema b1).

For each dataset, text variant and with/without clinical numbers:
* distinct texts and their frequencies (canonical keys = sets of facts);
* distinct concept values (``concept=value`` pairs) actually used;
* csPCa prevalence per distinct text and a **text-only leakage test**: the
  csPCa rate of each text is estimated on the research *training* cohort and
  used as a score on the research *test* cohort (AUROC with bootstrap CI). A
  text that is truly label-free should give AUROC ~ 0.5.
* how often each clinical field is missing ("not available" statements).

Writes aggregate results to ``outputs/reports/annotation_text_analysis.json``
(no exam keys). Paraphrase templates are listed but never used to inflate the
number of distinct facts.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from prostate_vlm.data import contract, text
from prostate_vlm.evaluation import metrics as M
from prostate_vlm.evaluation.cohorts import load_cohorts

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def analyse(records, label, train_keys=None, test_keys=None) -> dict:
    out = {}
    for variant in text.TEXT_VARIANTS:
        for clinical in (False, True):
            texts = {r.key: text.generate(r, variant, include_clinical=clinical) for r in records}
            keys = {k: t.canonical_key for k, t in texts.items()}
            freq = Counter(keys.values())
            example = {}
            for t in texts.values():
                example.setdefault(t.canonical_key, t.text)
            by_text = defaultdict(list)
            for k, ck in keys.items():
                if label.get(k) is not None:
                    by_text[ck].append(label[k])
            concepts = Counter(
                f"{s.concept}={s.value}" for t in texts.values() for s in t.statements
            )
            missing = Counter(
                s.concept for t in texts.values() for s in t.statements if s.status != "reported"
            )
            entry = {
                "n_exams": len(texts),
                "distinct_texts": len(freq),
                "largest_group": max(freq.values()),
                "share_in_groups_gt1": round(
                    sum(v for v in freq.values() if v > 1) / len(texts), 4
                ),
                "distinct_concept_values": len(concepts),
                "distinct_concepts": len({c.split("=", 1)[0] for c in concepts}),
                "missing_statements": dict(missing),
                "label_mixed_exams": sum(len(v) for v in by_text.values() if 0 < sum(v) < len(v)),
            }
            if len(freq) <= 20:
                entry["texts"] = [
                    {
                        "text": example[ck],
                        "n": n,
                        "cspca_rate": round(float(np.mean(by_text[ck])), 3)
                        if by_text[ck]
                        else None,
                    }
                    for ck, n in freq.most_common()
                ]
            if train_keys is not None:
                rate = defaultdict(list)
                for k in train_keys:
                    rate[keys[k]].append(label[k])
                prior = float(np.mean([label[k] for k in train_keys]))
                score = np.array(
                    [np.mean(rate[keys[k]]) if keys[k] in rate else prior for k in test_keys]
                )
                y = np.array([label[k] for k in test_keys])
                entry["text_only_test_auroc"] = M.bootstrap(
                    M.auroc, y, score, n_boot=1000
                ).to_dict()
                entry["test_texts_unseen_in_train"] = int(
                    sum(keys[k] not in rate for k in test_keys)
                )
            out[f"{variant}|{'with' if clinical else 'without'}_numbers"] = entry
    return out


def main() -> None:
    co = load_cohorts(DATA / "splits" / "eval_cohorts_v1.json")
    res: dict = {
        "schema_version": text.SCHEMA_VERSION,
        "templates": text.TEMPLATES,
        "representable": sorted(text.REPRESENTABLE),
        "not_representable": sorted(text.NOT_REPRESENTABLE),
        "target_concepts": sorted(text.TARGET_CONCEPTS),
    }
    picai = list(contract.read_records(DATA / "interim/picai/full/exams.jsonl"))
    lab = {r.key: int(bool(r.case_cspca)) for r in picai}
    res["picai"] = analyse(
        picai, lab, co["picai_research_train"].exam_keys, co["picai_research_test"].exam_keys
    )
    ext = list(contract.read_records(DATA / "interim/prostate_mri_us_biopsy/full/exams.jsonl"))
    elab = {r.key: (None if r.case_cspca is None else int(r.case_cspca)) for r in ext}
    res["prostate_mri_us_biopsy"] = analyse(ext, elab)
    out = ROOT / "outputs" / "reports" / "annotation_text_analysis.json"
    out.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    for ds in ("picai", "prostate_mri_us_biopsy"):
        for k, v in res[ds].items():
            auc = v.get("text_only_test_auroc", {}).get("estimate")
            print(
                ds,
                k,
                v["distinct_texts"],
                v["largest_group"],
                v["distinct_concept_values"],
                v["label_mixed_exams"],
                None if auc is None else round(auc, 3),
            )


if __name__ == "__main__":
    main()
