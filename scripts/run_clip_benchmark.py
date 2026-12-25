"""3D CLIP benchmark on PI-CAI (frozen config ``configs/clip_benchmark.yaml``).

Stages:
  embed  per model x input strategy: gland-selected slices -> slice embeddings;
         stores per exam the mean image embedding, per-prompt-pair zero-shot
         slice-score aggregates (mean and max) and sequence-concept similarities.
         Local only: ``outputs/embeddings/<version>/<model>/<input>.npz``.
  eval   zero-shot (aggregation chosen on the development pool), prompt
         sensitivity, linear probe (regularization by 5-fold development CV,
         refit on the pool), sequence-concept alignment; the research test
         cohort is scored once with everything fixed. Aggregate report:
         ``outputs/reports/<version>.json``.

External data are never embedded or evaluated here.

    python scripts/run_clip_benchmark.py embed
    python scripts/run_clip_benchmark.py eval
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from prostate_vlm.evaluation import metrics as M
from prostate_vlm.evaluation.cohorts import load_cohorts
from prostate_vlm.training.cv import load_folds
from prostate_vlm.utils.config import load_config

ROOT = Path(__file__).resolve().parents[1]


def _cohorts(cfg):
    co = load_cohorts(cfg["data"]["cohorts"])
    d = cfg["data"]
    names = [d["dev_pool"], d["dev_train_pool"]] + ([d["test"]] if d.get("test") else [])
    for n in names:
        if co[n].role != "development":
            raise RuntimeError(f"{n}: CLIP benchmark uses PI-CAI development cohorts only")
    # test: null -> development-only benchmark (no test embedding or scoring)
    return co[d["dev_pool"]], co[d["dev_train_pool"]], (co[d["test"]] if d.get("test") else None)


# ------------------------------------------------------------------ embed
def embed(cfg: dict, out_dir: Path) -> None:
    import torch

    from prostate_vlm.models.clip_adapters import load_clip, load_hf_siglip, select_slices
    from prostate_vlm.training.data import VolumeCache

    if torch.cuda.is_available():
        free = torch.cuda.mem_get_info()[0] / 1e9
        if free < 4.0:
            raise SystemExit(f"only {free:.1f} GB GPU free; not stopping other services")
        print(f"GPU free at start: {free:.1f} GB")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    pool_eval, pool_all, test = _cohorts(cfg)
    test_keys = set(test.exam_keys) if test is not None else set()
    keys = sorted(set(pool_all.exam_keys) | set(pool_eval.exam_keys) | test_keys)
    cache = VolumeCache(cfg["data"]["cache"], in_memory=False)
    gl = json.loads(Path(cfg["data"]["gland_slices"]).read_text(encoding="utf-8"))
    sel = {k: select_slices(gl[k], cfg["slices"]["min_relative_gland_area"]) for k in keys}
    n_no_gland = sum(max(gl[k]) == 0 for k in keys)
    pairs = cfg["zero_shot"]["prompt_pairs"]
    concepts = cfg["zero_shot"]["concept_prompts"]["sequence"]
    meta = {"exam_keys": keys, "n_slices": [len(sel[k]) for k in keys], "no_gland": n_no_gland}
    for mspec in cfg["models"]:
        t0 = time.time()
        if device.type == "cuda":
            torch.cuda.reset_peak_memory_stats()
        if "hf_transformers" in mspec:
            if not mspec["hf_transformers"].get("revision"):
                raise SystemExit(f"{mspec['name']}: pin and commit the model revision first")
            cm = load_hf_siglip(mspec["name"], mspec["hf_transformers"], device)
        else:
            cm = load_clip(mspec["name"], mspec["open_clip"], device)
        pos = cm.encode_texts([p[0] for p in pairs])
        neg = cm.encode_texts([p[1] for p in pairs])
        con = cm.encode_texts(list(concepts.values()))
        for inp in cfg["inputs"]:
            ch = [cache.channels.index(c) for c in inp["channels"]]
            emb, zs_mean, zs_max, con_mean = [], [], [], []
            for k in keys:
                x = np.asarray(cache.images[cache.row[k]], np.float32)[ch][:, sel[k]]  # [3,s,H,W]
                e = cm.encode_images(np.transpose(x, (1, 0, 2, 3)))  # [s, d]
                pair = e @ pos.T - e @ neg.T  # [s, n_pairs]
                emb.append(e.mean(0))
                zs_mean.append(pair.mean(0))
                zs_max.append(pair.max(0))
                con_mean.append((e @ con.T).mean(0))
            path = out_dir / mspec["name"] / f"{inp['name']}.npz"
            path.parent.mkdir(parents=True, exist_ok=True)
            np.savez(
                path,
                emb=np.stack(emb).astype(np.float32),
                zs_mean=np.stack(zs_mean),
                zs_max=np.stack(zs_max),
                concept=np.stack(con_mean),
            )
            print(f"{mspec['name']} {inp['name']}: {len(keys)} exams")
        info = {
            "seconds": round(time.time() - t0, 1),
            "gpu_peak_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2)
            if device.type == "cuda"
            else None,
            "image_size": cm.image_size,
            "embed_dim": int(pos.shape[1]),
        }
        (out_dir / mspec["name"] / "info.json").write_text(json.dumps(info), encoding="utf-8")
        del cm
        if device.type == "cuda":
            torch.cuda.empty_cache()
    (out_dir / "meta.json").write_text(json.dumps(meta), encoding="utf-8")


# ------------------------------------------------------------------ eval
def _report(y, s, thr, prob, cfg, groups=None):
    e = cfg["eval"]
    return M.classification_report(
        y,
        s,
        thr,
        prob=prob,
        reference_prevalence=e["reference_prevalence"],
        n_boot=int(e["n_boot"]),
        seed=int(e["seed"]),
    )


def _platt_fit(s, y):
    from prostate_vlm.training.baseline import platt

    return platt(s, y)


def _probe_cv(x_all, y_all, pat_all, x_ev, y_ev, pat_ev, folds, c_grid, cw, seed):
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler

    k = max(folds.values()) + 1
    f_all = np.array([folds[p] for p in pat_all])
    f_ev = np.array([folds[p] for p in pat_ev])
    by_c, oof_by_c = {}, {}
    for c in c_grid:
        oof = np.zeros(len(y_ev))
        aucs = []
        for f in range(k):
            tr, ho = f_all != f, f_ev == f
            sc = StandardScaler().fit(x_all[tr])
            clf = LogisticRegression(
                alpha=1.0 / c, class_weight=cw, max_iter=5000, random_state=seed
            ).fit(sc.transform(x_all[tr]), y_all[tr])
            oof[ho] = clf.decision_function(sc.transform(x_ev[ho]))
            aucs.append(M.auroc(y_ev[ho], oof[ho]))
        by_c[c] = float(np.mean(aucs))
        oof_by_c[c] = (oof, aucs)
    best = max(c_grid, key=lambda c: by_c[c])
    sc = StandardScaler().fit(x_all)
    clf = LogisticRegression(
        alpha=1.0 / best, class_weight=cw, max_iter=5000, random_state=seed
    ).fit(sc.transform(x_all), y_all)
    return best, by_c, oof_by_c[best], (sc, clf)


def evaluate(cfg: dict, emb_dir: Path) -> dict:
    pool_eval, pool_all, test = _cohorts(cfg)
    meta = json.loads((emb_dir / "meta.json").read_text(encoding="utf-8"))
    row = {k: i for i, k in enumerate(meta["exam_keys"])}
    folds = load_folds(cfg["data"]["folds"])["folds"]
    target = float(cfg["eval"]["target_sensitivity"])
    y_ev, y_all = (np.asarray(c.labels) for c in (pool_eval, pool_all))
    i_ev = [row[k] for k in pool_eval.exam_keys]
    i_all = [row[k] for k in pool_all.exam_keys]
    has_test = test is not None
    y_te = np.asarray(test.labels) if has_test else None
    i_te = [row[k] for k in test.exam_keys] if has_test else []
    seqs = list(cfg["zero_shot"]["concept_prompts"]["sequence"])
    n_sl = np.asarray(meta["n_slices"])
    report: dict = {
        "version": cfg["version"],
        "dev_pool": {
            "name": pool_eval.name,
            "sha256": pool_eval.content_hash()[:16],
            "n": len(y_ev),
            "pos": int(y_ev.sum()),
        },
        "test": {
            "name": test.name,
            "sha256": test.content_hash()[:16],
            "n": len(y_te),
            "pos": int(y_te.sum()),
        }
        if has_test
        else "not evaluated (development-only benchmark)",
        "slices_per_exam": {
            "median": float(np.median(n_sl)),
            "min": int(n_sl.min()),
            "max": int(n_sl.max()),
            "exams_without_gland_mask": meta["no_gland"],
        },
        "results": {},
    }
    for mspec in cfg["models"]:
        info = json.loads((emb_dir / mspec["name"] / "info.json").read_text(encoding="utf-8"))
        res_m: dict = {"compute": info, "inputs": {}}
        for inp in cfg["inputs"]:
            z = np.load(emb_dir / mspec["name"] / f"{inp['name']}.npz")
            r: dict = {}
            # ---- zero-shot: aggregation chosen on the development pool
            agg_auc = {
                a: M.auroc(y_ev, z[f"zs_{a}"][i_ev].mean(1))
                for a in cfg["zero_shot"]["aggregations"]
            }
            agg = max(agg_auc, key=agg_auc.get)
            s_ev = z[f"zs_{agg}"][i_ev].mean(1)
            s_te = z[f"zs_{agg}"][i_te].mean(1) if has_test else None
            thr = M.threshold_for_sensitivity(y_ev, s_ev, target)
            cal = _platt_fit(s_ev, y_ev)
            r["zero_shot"] = {
                "aggregation_chosen_on_dev": agg,
                "dev_auroc_by_aggregation": {a: round(v, 4) for a, v in agg_auc.items()},
                "dev_auroc_ensemble": round(M.auroc(y_ev, s_ev), 4),
                "dev_auroc_by_pair": [
                    round(M.auroc(y_ev, z[f"zs_{agg}"][i_ev][:, p]), 4)
                    for p in range(z["zs_mean"].shape[1])
                ],
            }
            if has_test:
                r["zero_shot"]["test_auroc_by_pair"] = [
                    round(M.auroc(y_te, z[f"zs_{agg}"][i_te][:, p]), 4)
                    for p in range(z["zs_mean"].shape[1])
                ]
                r["zero_shot"]["test"] = _report(
                    y_te, s_te, thr, cal.predict_proba(s_te.reshape(-1, 1))[:, 1], cfg
                )
            else:
                r["zero_shot"]["dev"] = _report(
                    y_ev, s_ev, thr, cal.predict_proba(s_ev.reshape(-1, 1))[:, 1], cfg
                )
            # ---- linear probe: C by development CV, refit on pool, test once
            x = z["emb"]
            best, by_c, (oof, aucs), (sc, clf) = _probe_cv(
                x[i_all],
                y_all,
                pool_all.patient_keys,
                x[i_ev],
                y_ev,
                pool_eval.patient_keys,
                folds,
                cfg["probe"]["c_grid"],
                cfg["probe"]["class_weight"],
                int(cfg["eval"]["seed"]),
            )
            thr_p = M.threshold_for_sensitivity(y_ev, oof, target)
            cal_p = _platt_fit(oof, y_ev)
            r["probe"] = {
                "c_chosen_by_dev_cv": best,
                "dev_cv_mean_fold_auroc_by_c": {str(c): round(v, 4) for c, v in by_c.items()},
                "dev_cv_per_fold_auroc": [round(a, 4) for a in aucs],
                "dev_pooled_oof_auroc": round(M.auroc(y_ev, oof), 4),
            }
            if has_test:
                s_tp = clf.decision_function(sc.transform(x[i_te]))
                r["probe"]["test"] = _report(
                    y_te, s_tp, thr_p, cal_p.predict_proba(s_tp.reshape(-1, 1))[:, 1], cfg
                )
            else:
                r["probe"]["dev_oof"] = _report(
                    y_ev, oof, thr_p, cal_p.predict_proba(oof.reshape(-1, 1))[:, 1], cfg
                )
            # ---- descriptive: which sequence prompt is most similar (dev + test)
            con = z["concept"][i_ev + i_te]
            pick = np.argmax(con, 1)
            r["sequence_concept_alignment"] = {
                "share_most_similar": {
                    s: round(float((pick == j).mean()), 3) for j, s in enumerate(seqs)
                },
                "note": "descriptive only; for RGB-mapped input there is no single correct answer",
            }
            res_m["inputs"][inp["name"]] = r
            # predictions stay local for paired comparisons
            if has_test:
                np.savez(
                    emb_dir / mspec["name"] / f"{inp['name']}_test_scores.npz",
                    zero_shot=s_te,
                    probe=s_tp,
                )
        report["results"][mspec["name"]] = res_m
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("stage", choices=["embed", "eval"])
    ap.add_argument("--config", default="configs/clip_benchmark.yaml")
    args = ap.parse_args()
    cfg = load_config(args.config, [])
    emb_dir = ROOT / "outputs" / "embeddings" / cfg["version"]
    if args.stage == "embed":
        embed(cfg, emb_dir)
    else:
        rep = evaluate(cfg, emb_dir)
        out = ROOT / "outputs" / "reports" / f"{cfg['version']}.json"
        out.write_text(json.dumps(rep, indent=1), encoding="utf-8")
        for m, rm in rep["results"].items():
            for i, r in rm["inputs"].items():
                where = "test" if "test" in r["zero_shot"] else "dev"
                zs = r["zero_shot"][where]["auroc"]["estimate"]
                pk = "test" if "test" in r["probe"] else "dev_oof"
                print(
                    f"{m:26s} {i:16s} zero-shot {where} AUROC {zs:.3f}"
                    f" | probe {pk} AUROC {r['probe'][pk]['auroc']['estimate']:.3f}"
                    f" (dev CV {np.mean(r['probe']['dev_cv_per_fold_auroc']):.3f})"
                )
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
