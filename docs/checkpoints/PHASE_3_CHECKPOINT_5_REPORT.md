# Prostate-VLM: Phase 3 checkpoint 5 report: external validation (2026-12-25)

**For:** the project lead, the independent research supervisor and the
student team.

Aggregate numbers only; no patient-level data. Per-patient predictions stay
local and git-ignored.

**State:** the external evaluation was run **once**, under protocol v0.3 and
22 write-once locks (approval D-24.25). Work is now stopped for review.

**Not done:**
- any change to a model, threshold, calibration or preprocessing step after
  the results;
- re-scoring of the research test set;
- Phase 4;
- VLM experiments.

**Labels in this report:**
- **[P1]** primary;
- **[S]** pre-specified secondary;
- **[X]** exploratory;
- **[PH]** post hoc. Clearly labelled; it changes nothing.

## Executive summary

- **[P1] The HBV CNN generalizes poorly to the UCLA cohort.**
  - Mean per-seed AUROC **0.579 ± 0.033**, 95% CI **0.542–0.613**.
  - That is above chance, but a drop of about 0.13 from the PI-CAI research
    test (0.713 ± 0.030) and development CV (0.715).
- **[P1] Neither pre-declared comparison shows a difference.**
  - HBV − full bpMRI: +0.005 [−0.028, 0.036], Holm p 0.78.
  - HBV − gland volume: −0.034 [−0.082, 0.009], Holm p 0.26.
  - Gland volume alone reached 0.613 externally, numerically **higher** than
    the CNN. So the CNN has **not** been shown to add anything over gland
    size on this cohort.
- **[S] The operating points do not transfer.**
  - Method A (HBV): sensitivity 0.92, but specificity only **0.12**. The
    model flags 86–93% of patients.
  - Method C: sensitivity 0.96, specificity **0.06**. It flags about 95%.
  - So C's higher sensitivity is **not** an improvement: it comes from
    flagging almost everyone. The C − A specificity difference is −0.064
    [−0.083, −0.046].
  - C's AUROC (0.595) is close to A's (C − A +0.016 [−0.002, 0.033];
    descriptive).
- **[S] Ensembles and full bpMRI behave like HBV** (0.57–0.59). Calibration is
  poor. That is partly expected from the prevalence shift (0.51 vs 0.28), but
  the slopes (0.18–0.73) also show over-confident scores.
- **[X] The result is stable** across all 5 sensitivity analyses (0.578–0.592)
  and every subgroup large enough to analyse.
  - One pattern stands out. Against benign (GG0) negatives, gland volume
    (0.697) beats the CNN (0.603). Against GG1 negatives, both are near
    chance (0.54–0.56).
  - UCLA's own radiologist lesion score reaches 0.696. That is context only:
    the reference standard partly depends on it.
- **[PH] A label-free diagnostic** shows the external scores sit 1–2.5 logits
  above the research-test scores of the same models. This is consistent with
  a domain shift (scanner, protocol, calculated b ≈ 1400 HBV, mask source).
  No correction was attempted: it would need a new pre-specified protocol and
  must not be fitted on UCLA outcomes.
- **This is a negative external result, reported in full.** It is the most
  important finding of Phase 3: internal results (0.71) overstated how this
  CNN performs at another institution.

## Decisions needed

1. **Accept the external result as final** for the locked CNNs. Under the
   protocol, nothing is re-run or re-tuned on UCLA.
2. **Next direction (proposals, none started):**
   - (a) a domain-shift study on **development data only**, e.g. intensity
     normalization or HBV b-value harmonization, pre-specified, with a
     **new** external cohort or a new pre-registered look;
   - (b) the remaining encoder/VLM benchmarks (§9);
   - (c) Phase 4, after your discussion with the radiologist.
   - Any further look at UCLA by the CNNs would be a second look and needs
     its own justification.
3. The physician-discussion summary (§8): is it suitable to share with the
   radiologist?
4. Unchanged:
   - the ProViCNet email (not sent);
   - HF access;
   - no merge to `main`.

## 1. What was run [P1/S]

| Item | Detail |
|---|---|
| Protocol | [EXTERNAL_EVALUATION_PROTOCOL.md](../EXTERNAL_EVALUATION_PROTOCOL.md) v0.3 |
| Cohort | `external_primary`: 750 patients, 382 csPCa (ISUP ≥ 2), biopsy within 180 days. Locked 2026-12-22. 0 unscored exams. |
| Models | 3 HBV and 3 full-bpMRI final refits (locked 2026-12-24); 15 HBV fold models for method C; gland volume (score = −mL) |
| Locks | 22 write-once locks (manifest, 6 refits, 15 fold models). `run` re-verified every lock, checkpoint hash, script hash and cache hash before inference. |
| Statistics | 2,000 patient resamples, shared across all models and seeds (seed 20261224) |
| Compute | Inference and analysis took a few minutes on 1 GPU (not timed separately); the 15 fold models took 1.2 GPU job-hours |

**Method C preparation (D-24.25).**
- The 15 HBV fold models were retrained to e* (22/27/22).
- Their held-out logits are **bitwise identical** to the stored CV OOF logits
  at every epoch, 15/15.
- Their own thresholds t_f match the stored values, 15/15.
- Each reloads and repeats identically.
- C is a **distinct ensemble predictor** (5 fold models per seed; score =
  mean_f(logit_f − t_f), flag if > 0). It is not a recalibrated threshold for
  the final refit. Method A stays the original comparator.

## 2. Discrimination: external vs PI-CAI

| Cohort | n (csPCa) | Prevalence | HBV AUROC | Full bpMRI | Gland volume |
|---|---|---|---|---|---|
| PI-CAI development CV (pooled OOF, mean of seeds) | 1,031 (292) | 0.28 | 0.715 | 0.695 | 0.647* |
| PI-CAI research test (locked refits; already observed) | 444 (126) | 0.28 | 0.713 ± 0.030 | 0.701 ± 0.014 | 0.688 [0.638, 0.743] |
| **UCLA external [P1]** | **750 (382)** | **0.51** | **0.579 ± 0.033** [0.542, 0.613] | 0.574 ± 0.019 [0.539, 0.606] | **0.613** [0.572, 0.651] |

\* Mean over the nested development replicates.

| External, secondary [S] | Estimate |
|---|---|
| HBV 3-seed ensemble | 0.591 [0.551, 0.629] |
| Full-bpMRI 3-seed ensemble | 0.584 [0.541, 0.623] |
| HBV method C | 0.595 ± 0.010 [0.555, 0.633] |
| AUPRC, HBV / full bpMRI (chance 0.509) | 0.573 / 0.581 |

**Pre-declared comparisons [P1]** (Holm-adjusted; a claim needs Holm p < 0.05
**and** a CI that excludes 0):

| Comparison | Difference | 95% CI | Holm p | Claim |
|---|---|---|---|---|
| HBV − full bpMRI | +0.005 | −0.028 to 0.036 | 0.78 | none |
| HBV − gland volume | −0.034 | −0.082 to 0.009 | 0.26 | none |

The per-seed DeLong tests are supportive only, and they are mixed:
- HBV − full bpMRI: p = 0.23 / 0.68 / 0.027;
- HBV − volume: p = 0.011 / 0.26 / 0.86.

They do not change the pre-declared conclusion.

## 3. Prostate-volume baseline

- **Overall.** Volume (0.613) is numerically above the HBV CNN (0.579) and
  full bpMRI (0.574). On the research test, HBV − volume was +0.024 ± 0.030,
  also not significant. Neither cohort shows the CNN adding to gland size.
- **[X] By negative type.**

  | Negatives | HBV | Gland volume |
  |---|---|---|
  | Benign, GG0 (168 negatives) | 0.603 | **0.697** |
  | GG1 (200 negatives) | 0.559 | 0.543 |

  Separating clinically significant cancer from low-grade cancer is the hard
  part, and no image-based score here does it well. Over half the UCLA
  negatives are GG1. PI-CAI's are mostly benign or MRI-negative, and that
  explains part of the drop.
- **[X] Within volume tertiles** (which removes most of the size signal), HBV
  scores 0.52 / 0.61 / 0.55.

## 4. Method A vs method C [S]

| HBV, mean over 3 seeds [95% CI] | Method A (final refit, locked threshold) | Method C (fold ensemble, score > 0) | C − A (descriptive) |
|---|---|---|---|
| AUROC | 0.579 [0.542, 0.613] | 0.595 [0.555, 0.633] | +0.016 [−0.002, 0.033] |
| Sensitivity | 0.921 [0.899, 0.940] | 0.963 [0.946, 0.978] | +0.043 [0.026, 0.060] |
| Specificity | 0.122 [0.097, 0.149] | 0.058 [0.038, 0.079] | −0.064 [−0.083, −0.046] |
| Patients flagged | 86–93% | 95–96% | — |
| Seed SD of sensitivity | 0.038 | 0.011 | — |

**Reading it correctly.**
- On development data, C held the operating point more consistently. It does
  so here too (seed SD 0.011 vs 0.038). But both operating points sit at the
  "flag nearly everyone" end. A sensitivity of 0.96 at a specificity of 0.06
  is barely more useful than referring everyone.
- **C is not an improvement** over A, and A is not an improvement over C. As
  pre-specified, neither is selected.
- The **full-bpMRI warning holds**: its sensitivities are 0.91 / 0.97 / 0.78 (seeds 42 / 43 / 44)
  with specificities of 0.13 / 0.05 / 0.26. That operating point
  is not reliably transferable.
- **Scenario PPV/NPV** (illustrative, Bayes' rule, not clinical estimates):
  - at prevalence 0.28: PPV about 0.28–0.29 for every model, i.e. no better
    than the prevalence itself;
  - at 0.51: PPV 0.51–0.53.

## 5. Calibration [S]

| | Calibration-in-the-large | Slope | Brier |
|---|---|---|---|
| HBV | +0.55 to +0.79 | 0.18–0.53 | 0.26–0.29 |
| Full bpMRI | +0.71 to +0.91 | 0.26–0.73 | 0.28–0.29 |

- No recalibration was done, as pre-specified.
- The positive intercept was expected, because the prevalence is 0.51 instead
  of 0.28.
- Slopes far below 1 mean the scores spread out more than their weak
  separation justifies. Predicted probabilities from these models should
  **not** be used on UCLA-like data.

## 6. Subgroups and sensitivity analyses [X]

| Subgroup | HBV | Full bpMRI | Volume |
|---|---|---|---|
| 3T (725) / Siemens (735) / 3D T2W (732) | 0.58–0.59 | 0.57–0.58 | 0.61 |
| Fusion + systematic biopsy (649) | 0.580 | 0.568 | 0.615 |
| Fusion only (86) | 0.541 | 0.591 | 0.582 |
| Biopsy ≤ 90 d (702) / 91–180 d (48) | 0.584 / 0.515 | 0.582 / 0.466 | 0.616 / 0.580 |

- Counts only (< 20 per class): 1.5 T (17 / 8), non-Siemens (10 / 5),
  2D T2W (12 / 6), systematic biopsy only (9 / 6).
- Subgroup CIs are wide, and the results are exploratory. No subgroup shows
  good performance.

| Sensitivity analysis | n | HBV | Full bpMRI | Volume | Method C |
|---|---|---|---|---|---|
| 90-day window | 711 | 0.586 | 0.583 | 0.616 | 0.601 |
| 365-day window | 771 | 0.579 | 0.573 | 0.609 | 0.591 |
| Crop-coverage exclusion | 747 | 0.580 | 0.576 | 0.613 | 0.596 |
| Acquisition-flagged excluded | 707 | 0.592 | 0.585 | 0.613 | 0.609 |
| Secondary cohort, usable HBV | 754 | 0.578 | — | — | — |

No sensitivity analysis changes the conclusions, and no pre-declared
comparison becomes significant (smallest Holm p = 0.32).

## 7. Limitations and protocol deviations

**Protocol deviations: none.**
- Every step followed v0.3. The order was: method C fold models (verified),
  then the final manifest from a clean tree, then 22 locks, then one run.
- The label-free score-shift diagnostic is **post hoc**. It is labelled as
  such and was not used for anything.

**Limitations** (see also [RESEARCH_LIMITATIONS.md](../RESEARCH_LIMITATIONS.md)):
- **Domain and spectrum shift are mixed together.** UCLA differs in several
  ways at once: scanner protocol, a calculated b ≈ 1400 HBV, semi-automatic
  masks, biopsy-only labels, prevalence 0.51 and many GG1 negatives. This
  single run cannot say which difference causes the drop.
- **One external cohort, one look.** It is now "observed" for these CNNs.
- **The volume masks differ between datasets** (D-24.23). The volume
  baseline is rank-based within the cohort, but its absolute values are not
  comparable to PI-CAI.
- **UCLA lesion score as context.** The biopsy targets partly came from it,
  so it is not a fair comparator.
- **Small models trained from scratch** on one public dataset, with simple
  augmentation and no domain-robustness measures.

## 8. Preliminary physician discussion summary

*Draft for the lead to adapt before talking with the radiologist. No patient
information.*

> We trained a small 3D CNN on bi-parametric prostate MRI from the public
> PI-CAI dataset (Dutch centres) to predict clinically significant cancer
> (ISUP ≥ 2) per patient. Internally it reached AUROC about 0.71, similar to
> gland volume alone (0.69) and well below radiologist PI-RADS.
>
> We then tested it once, with everything fixed in advance, on 750 UCLA
> patients who all had MRI-ultrasound fusion and/or systematic biopsy. It
> reached AUROC 0.58 (95% CI 0.54–0.61). Gland volume alone reached 0.61. At
> its pre-set threshold it flagged almost everyone: sensitivity about 0.92,
> specificity about 0.12.
>
> Questions for you:
> 1. In your experience, how much do calculated high-b-value DWI and
>    different scanner protocols change how lesions look between
>    institutions?
> 2. The UCLA negatives are mostly GG1 cancers rather than benign cases.
>    Should a research model even aim to separate GG1 from GG2+ on MRI alone,
>    or is "benign vs csPCa" the more meaningful task?
> 3. Which clinical variables (e.g. PSA density) would you consider essential
>    in any future model?
> 4. Does the result change how you think about the annotation-derived clinical
>    text (Track B) plan?

## 9. Recommendations for the remaining encoder and VLM benchmarks

These follow from the earlier preparation (checkpoint 4) and from the
**protocol** lessons of this run. **They are not based on the CNN's UCLA
performance.** As instructed, the CNN external results do not influence VLM
model selection or protocol decisions. The UCLA cohort stays reserved for
separately pre-specified VLM evaluations.

1. **Pre-specify each VLM evaluation separately**, with its own lock, before
   any UCLA look: models, prompts, aggregation, thresholds and metrics.
2. **Develop on PI-CAI development folds only** (MedSigLIP config
   `clip-bench-v2-medsiglip` is already development-only). Choose prompts and
   probes there.
3. **Report alongside the same baselines** (gland volume; the UCLA score as
   context) and the same statistics engine. This is a reuse of methods; no
   result is reused.
4. **Keep the training-overlap caveat** on every result: "insufficient
   disclosure", not "confirmed absent".
5. **Pin model revisions** on first access. HF terms are accepted only by
   you, the lead.

## Evidence package

`docs/checkpoints/phase3_cp5_evidence/` (aggregate only):

| File | Contents |
|---|---|
| `external_v1_eval_aggregate.json` | Full aggregate report (no exam keys) |
| `external_discrimination.csv` | AUROC/AUPRC per seed, mean ± SD, CIs; ensembles; volume; context score |
| `external_comparisons.csv` | Pre-declared comparisons (Holm) and descriptive differences |
| `external_operating_points.csv` | Methods A and C per seed: sensitivity, specificity, PPV, NPV, scenario PPV/NPV, CIs |
| `external_method_a_vs_c.csv` | Mean over seeds of sensitivity and specificity, with CIs |
| `external_calibration.csv` | Brier, ECE, intercept, slope |
| `external_subgroups.csv` | S1–S7 (exploratory) |
| `external_sensitivity_analyses.csv` | 5 sensitivity analyses |
| `cross_cohort_comparison.csv` | Development vs research test vs external |
| `score_shift_diagnostic_posthoc.csv` | Label-free median-logit comparison (post hoc) |
| `method_c_fold_model_integrity.csv` | The 15 fold-model checks |

**Local only:**
- `outputs/reports/external_v1_eval.json`;
- `outputs/reports/external_v1_predictions.csv` (per patient);
- `outputs/locks/` (22 locks);
- run folders.

**Student-friendly explanation:**
[STUDENT_EXPLAINER_EXTERNAL_RESULTS.md](STUDENT_EXPLAINER_EXTERNAL_RESULTS.md).
