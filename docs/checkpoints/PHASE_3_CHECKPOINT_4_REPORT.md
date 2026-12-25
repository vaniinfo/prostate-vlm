# Prostate-VLM: Phase 3 checkpoint 4 report (2026-12-25)

**For:** the project lead and the independent research supervisor.
Aggregate numbers only; no patient-level data.

**State:** stopped for approval **before external inference**, as the lead
instructed: "Stop after the threshold-correction experiments and revised
external evaluation protocol. Provide a consolidated checkpoint for my
approval before external inference."

**Not done:**
- any model run on a UCLA image;
- the write-once external lock;
- re-scoring of the research test set;
- Phase 4;
- ProViCNet;
- Hugging Face models.

**Labels in this report:**
- **[V]** verified result;
- **[E]** exploratory or descriptive;
- **[P]** proposal, not done.

## Executive summary

- **[V] Threshold correction.** The nested CV ran on development data only (36
  jobs), under the rule committed before any run (D-24.21).
  - Retrained fold models reproduce the stored predictions **bitwise** (6/6).
  - **HBV: method C is selected.** C is a threshold-centred ensemble of fold
    models.
    - Mean distance from the 0.90 sensitivity target: 0.038, against 0.077
      for the current method A.
    - Range of achieved sensitivity: 0.86–0.98, against 0.71–1.00 for A.
  - **Full bpMRI: method A is kept.** Its gain (0.018) is below the
    pre-declared 0.03. Its threshold metrics stay "not reliably
    transferable".
  - C is **not applied anywhere yet** (decision 2 below).
- **[V] Combined volume + CNN predictor: omitted.** UCLA's "reported" volume
  is the segmentation volume itself, so there is no independent anchor for
  comparing UCLA's masks with the PI-CAI AI masks. The pre-declared criterion
  C4 therefore applies (D-24.23).
  - **[E]** On development data, the combination would have been feasible:
    +0.076 AUROC over volume, positive in 15/15 replicates. Feasibility does
    not fix the measurement problem.
- **[V] External protocol v0.2 is complete,** with your decisions (D-24.22).
  - Primary result: mean ± SD of the per-seed HBV AUROCs, with a CI from
    resamples shared across seeds and models.
  - Secondary: the 3-seed ensemble, locked as the mean of raw logits.
  - 2 Holm-adjusted comparisons.
  - Scenario PPV/NPV at 0.28 and 0.51.
  - Exploratory subgroups; 5 sensitivity analyses.
- **[V] Every preparation and reproducibility check passed:**
  - external cache built twice with identical hashes;
  - all 6 locked checkpoints reproduce their predictions;
  - statistics engine tested;
  - development dry run;
  - full rehearsal with random scores;
  - draft manifest generated from a clean tree.
- **[V] MedGemma full-text review.** For MedSigLIP, MedGemma 1, MedGemma 1.5
  and Gemma 3, overlap with PI-CAI or UCLA is **"not named; insufficient
  disclosure"**. It is **not "confirmed absent"**: unnamed internal MRI sets,
  PMC-OA figures and web images are possible routes.
- **[P]** The MedSigLIP and MedGemma-vs-Gemma pilots are prepared. They wait
  for your Hugging Face access. ProViCNet stays blocked. Phase 4 has not
  started.

## Decisions needed

1. **Approve external protocol v0.2 and the draft manifest**
   (`configs/locks/external_eval_v1.manifest.json`). Then I write the
   write-once lock and run inference **once**.
2. **HBV method C as a secondary external operating point: yes or no.**
   - **If yes:** first retrain the 15 HBV CV fold models with saved weights
     (about 1.5–2.5 GPU job-hours, under 1 h wall time). Each must reproduce
     its stored OOF logits, or C is withdrawn. Then regenerate the manifest
     and lock.
     - C is reported **next to** A, per seed, with the same qualification.
       It does not replace A, and the two are not compared on external
       data.
     - The primary AUROC analysis is unchanged.
   - **If no:** threshold metrics are reported for A only, labelled "operating
     point not reliably transferable".
   - **My recommendation is yes.** The rule selected C under conditions fixed
     in advance, and showing both operating points makes the instability
     visible rather than hiding it. But C overshoots the target on average
     (mean sensitivity 0.93) and was only simulated at 60% → 80% of the pool,
     so it may still miss externally.
3. Unchanged from earlier:
   - the ProViCNet email (not sent);
   - HF access for MedSigLIP and Gemma/MedGemma (you accept the terms
     yourself);
   - Phase 4 after your talk with the radiologist;
   - no merge to `main`.

## 1. Threshold-correction experiment [V]

**Design (D-24.21, committed in `cbe9eaf` before any run).**
- Each configuration (HBV, full bpMRI) × 3 seeds × 5 outer folds has 4 inner
  models.
- Inner models train on 60% of the pool for 40 epochs.
- The epoch is chosen from the inner OOF only. The outer fold is never used
  for training, the epoch, the threshold or the method choice.

**Methods.**
- **A** = the CV model at that epoch, with the pooled-OOF threshold.
- **B** = the mean of the inner-model logits, with a threshold on their OOF.
- **C** = the mean of (logit_k − t_k); flag if > 0.

**Integrity.** CV fold 0 was retrained for every configuration and seed.
Per-epoch held-out logits equal the stored OOF in 6/6 cases (max |diff| 0.0).

| Config | Method | mean \|Δsens\| | SD sens | Sens range | Mean spec | Outer AUROC |
|---|---|---|---|---|---|---|
| HBV | A | 0.077 | 0.088 | 0.71–1.00 | 0.319 | 0.709 |
| HBV | B | 0.045 | 0.041 | 0.86–1.00 | 0.256 | 0.734 |
| HBV | **C (selected)** | **0.038** | **0.035** | 0.86–0.98 | 0.261 | 0.734 |
| Full bpMRI | **A (kept)** | 0.066 | 0.082 | 0.67–1.00 | 0.248 | 0.693 |
| Full bpMRI | B | 0.048 | 0.032 | 0.88–0.98 | 0.204 | 0.708 |
| Full bpMRI | C | 0.049 | 0.035 | 0.88–1.00 | 0.202 | 0.708 |

**Rule.** B or C replaces A only if all three hold:
- mean |Δsens| is lower by ≥ 0.03;
- SD is lower by ≥ 25%;
- AUROC is lower by no more than 0.01.

| Config | Result | Why |
|---|---|---|
| HBV | **C** | B and C both qualify (gains 0.032 and 0.039; SD reductions 54% and 61%). C is better by 0.007, which is more than the 0.005 tie margin. |
| Full bpMRI | **A kept** | Gains of only 0.018 (B) and 0.017 (C), although the SD fell by about 60%. |

**[E] Reading it carefully.**
- B and C hold the operating point more *consistently*, not more *exactly*.
  They overshoot to a sensitivity of about 0.93–0.95, at the cost of
  specificity (0.20–0.26 vs 0.25–0.32).
- Their higher AUROC comes from ensembling 4 models. It does not change the
  locked primary model (D-24.16).
- The research test was **not** re-scored with C (protocol §5).

**Compute.** 36 jobs, about 18 GPU job-hours (7.5 h HBV, 9.8 h full bpMRI,
1.1 h checks), with 3 in parallel. Wall time was about 6.5 h. The main tree
was not edited while the queue launched jobs, so D-24.19 was not repeated:
all preparation work was done on a separate git worktree and merged after the
queue finished.

## 2. Volume + CNN and mask sources [V]

The criteria were committed in `30c7aca` **before** anything was computed. The
check is label-free.

| | PI-CAI (AI mask vs reported) | UCLA (semi-automatic mask vs reported) |
|---|---|---|
| Pairs | 1,014 | 952 |
| Spearman | 0.888 | 0.999 |
| Median ratio mask / reported | 0.93 | 1.000 |
| Within 5% | 15% | 99.4% |

- C1–C3 pass numerically.
- **C4 is triggered.** UCLA's reported volume matches its own segmentation to
  0.08% (median), so it is derived from that segmentation. It cannot show
  whether the UCLA masks measure the gland the way PI-CAI's AI masks do.
- Comparability is therefore **not established**, and the combined predictor
  is omitted, as you instructed.
- The volume-alone baseline stays. AUROC is rank-based within a cohort, so a
  uniform scale difference between mask sources does not change it.
- **[E]** Development nested check (HBV, 15 replicates): volume 0.647, CNN
  0.709, combined 0.723; +0.076 over volume in 15/15.

## 3. External evaluation protocol v0.2 [V]

[EXTERNAL_EVALUATION_PROTOCOL.md](../EXTERNAL_EVALUATION_PROTOCOL.md).

**Cohort and models.**
- Primary cohort: 750 patients (382 csPCa), locked 2026-12-22. Unchanged.
- Models: the 6 locked final refits (HBV primary, full bpMRI comparator) and
  gland volume (score = −volume).

**Primary analysis.** Mean ± SD of the 3 per-seed HBV AUROCs. CI of the mean
from 2,000 patient resamples, shared across seeds and models (seed 20261224).

**Comparisons (Holm-adjusted).**
- (1) HBV − full bpMRI and (2) HBV − volume, each on the mean per-seed AUROC.
- A claim is made only if the Holm p < 0.05 **and** the CI excludes 0.
- Per-seed DeLong tests are supportive only.

**Secondary analyses.**
- The 3-seed ensemble (mean raw logit, locked before inference). No choice
  between ensemble and single models is based on external results.
- AUPRC.
- Threshold metrics at the locked threshold, always printed with the
  instability note.
- Scenario PPV/NPV at 0.28 and 0.51. These are illustrative only, not
  clinical prevalences.
- Calibration (Brier, ECE, intercept and slope), with no recalibration.

**Exploratory.**
- Subgroups S1–S7. Groups with fewer than 20 per class report counts only.
  This applies to 1.5 T (25), non-Siemens (15), 2D T2W (18) and SysBx-only
  (15).
- 5 sensitivity analyses: 90 d, 365 d, coverage, secondary cohort, excluding
  acquisition-flagged exams.

**Missing scores.** An unscored exam gets the least favourable score, so no
exam is silently dropped.

## 4. Preparation and reproducibility checks [V]

| Check | Result |
|---|---|
| External `ds2` cache, built twice | Identical `images.npy` and `index.json` hashes; 1,016 exams; all 4 cohorts covered |
| 6 locked `final.pt` | Reload and predict 64 development exams twice: identical. Channels, threshold and Platt equal the CV runs. Epochs 22/27/22 and 27/25/25. |
| Statistics engine | 6 unit tests on synthetic data |
| Development dry run | HBV per-seed pooled OOF AUROC 0.715 ± 0.014 (CI of the mean 0.685–0.746) |
| **[E]** Development ensemble | HBV ensemble 0.745 vs per-seed mean 0.715; full bpMRI 0.720 vs 0.695 |
| Rehearsal | Full post-inference analysis on the external structure with **random** scores; 0 unscored; no metric printed or saved |
| Draft manifest | Clean tree (`code_dirty_at_manifest: false`). Records checkpoint SHA-256s, thresholds, Platt, cache, cohort, protocol, script and engine hashes; `combined_volume_cnn: omitted`; `threshold_correction_selected: {hbv: C, t2w-hbv-adc: A}` |
| Leakage guards | No external image, prediction or label used for any model, threshold or method choice. `lock` and `run` have not been executed. |

## 5. Encoder and VLM preparation [V]/[P]

[ENCODER_VLM_BENCHMARK_PREPARATION.md](../ENCODER_VLM_BENCHMARK_PREPARATION.md).

- **[V] Full-text overlap review.** None of the four model reports names
  PI-CAI or Prostate-MRI-US-Biopsy. Their disclosures are too coarse to rule
  either out, so the status is "insufficient disclosure", not "confirmed
  absent". Results with these models will carry that caveat.
- **[V] MedSigLIP.**
  - Development-only CV config: no test cohort.
  - Hugging Face adapter, unit-tested.
  - It refuses an unpinned model revision.
- **[P] MedGemma 1.5 vs Gemma 3 pilot.**
  - Frozen question set: detection and sequence identification, 3
    paraphrases each, with controls.
  - Fixed 50-patient development sample (25 positive and 25 negative,
    deterministic).
  - The lesion-centred setting was dropped, because PI-CAI masks mark csPCa
    lesions only.
  - The generation runner is written after model access.
- ProViCNet stays blocked; ProFound stays deferred.

## 6. Limitations (updated)

[RESEARCH_LIMITATIONS.md](../RESEARCH_LIMITATIONS.md). This checkpoint
changed three entries:
- **Mask-source comparability not established.** The combined predictor is
  omitted.
- **Threshold transfer.**
  - HBV: A ranged 0.71–1.00 in development. C narrows the range but
    overshoots.
  - Full bpMRI: stays unreliable.
- **Training-data overlap.** For the four Google models it is "insufficient
  disclosure".

## Evidence package

`docs/checkpoints/phase3_cp4_evidence/` (aggregate only):

| File | Contents |
|---|---|
| `threshold_correction_summary.csv` | The method table and the decision criteria |
| `threshold_correction_replicates.csv` | Per configuration × seed × outer fold: selected inner epoch; sensitivity, specificity, flagged fraction and AUROC for A/B/C; volume and combined AUROCs |
| `threshold_integrity_checks.csv` | The 6 fold-0 reproductions |
| `volume_mask_comparability.json` | C1–C4 statistics |
| `dev_ensemble_check.csv` | Per-seed and ensemble development AUROCs |
| `external_subgroup_counts.csv` | Subgroup sizes (no outcomes) |

**Committed artifacts:**
- `configs/locks/external_eval_v1.manifest.json`;
- `configs/queues/e1nest_v1.json`;
- `scripts/threshold_correction_report.py`;
- `scripts/evaluate_external.py`;
- `scripts/volume_mask_comparability.py`;
- `src/prostate_vlm/evaluation/external_analysis.py`;
- `src/prostate_vlm/training/nested.py`.

**Local only (git-ignored):**
- `outputs/reports/threshold_correction_v1.json`;
- `outputs/reports/volume_mask_comparability_v1.json`;
- run folders `outputs/runs/*e1nest-*` and `*e1verify-*`.

**Decision log:** D-24.21 to D-24.24 in [DECISIONS.md](../../DECISIONS.md).
