# S01 statistical plan (draft v0.1, for review)

**Status: PROPOSED.**
- These rules extend the external evaluation protocol v0.3 (§5), so that
  S01 results can be compared with the existing locked CNN results.
- They are fixed **before** any S01 result exists.

## 1. Units and uncertainty

- **Unit of analysis:** the patient. In each external cohort this is the
  earliest eligible exam.
- **Uncertainty:** 2,000 patient-level bootstrap resamples per cohort, shared
  by every model and comparator.
  - **UCLA:** the existing index matrix (seed 20261224; hash recorded in v1),
    so that new models pair exactly with the stored CNN results.
  - **UCSF:** a new matrix, generated once at cohort lock (seed 20261224).
- **CIs:** 95% percentile intervals.
- **CNN seed variability:** the mean of the 3 per-seed AUROCs, as in v1.
- **Probes:** deterministic given the lock, so there is one score per patient.

## 2. Primary analysis (Q1), per external cohort

**Primary family.** For each eligible encoder arm k:

> Δ_k = AUROC(locked primary probe_k) − AUROC(gland volume)

- **Statistics:** a paired bootstrap CI, and a two-sided bootstrap p-value of
  2 × min(P(Δ* ≤ 0), P(Δ* ≥ 0)), with a floor of 1/2000.
- **Multiplicity:** Holm adjustment across the encoder arms that reach the
  cohort. At most 5: DINOv2, OpenCLIP, BiomedCLIP, MedSigLIP and one prostate
  FM, if one becomes eligible.
- **Claim rule:** "better than gland volume" only if Holm-adjusted p < 0.05
  **and** the CI excludes 0. Otherwise: "not shown to differ".
- **Supportive:** DeLong test per comparison.

**Why gland volume.**
- It is the simplest interpretable image-derived comparator.
- It matched or beat every model we have tested so far.
- A model that cannot beat it has not been shown to use image evidence beyond
  gland size.

## 3. Secondary analyses (descriptive CIs; no claims beyond the stated rule)

| # | Comparison | Method |
|---|---|---|
| S-a | Each probe vs the locked HBV CNN (mean of seeds) | Paired bootstrap CI. **UCLA:** stored v1 predictions (needs G5 confirmation). **UCSF:** new locked-CNN inference at the single look |
| S-b | Each model vs PSA density, complete-case subset | Paired bootstrap CI. Missingness reported by outcome class, to show possible bias |
| S-c | Zero-shot AUROC (CLIP family) | CI; compared with 0.5 |
| S-d | Internal → external change per model | Development CV, research test and external AUROC side by side. **Not tested.** Differences reflect case mix as well as domain shift |
| S-e | Threshold metrics at the locked threshold | Sensitivity, specificity, PPV, NPV with CIs; scenario PPV/NPV at prevalences 0.28 and 0.51 |
| S-f | Calibration | Brier, ECE, intercept and slope with CIs. No recalibration |
| S-g | AUPRC | With chance level |

## 4. Exploratory analyses ([X]; no claims)

- **Representations:** all non-primary representations (R1–R4) per encoder.
- **Gland-size dependence:**
  - Spearman correlation between model score and gland volume.
  - AUROC within **within-cohort** volume tertiles. Cut points come from
    each cohort's own volume distribution, with no outcomes involved.
- **Subgroups:**
  - **UCLA:** the locked v1 definitions S1–S7.
  - **UCSF:** b600 vs b1350; coil yes/no; GG0 vs GG1 negatives; prior-cancer
    flag (sensitivity analysis).
  - **Reporting rule:** AUROC only when there are ≥ 20 positives and ≥ 20
    negatives. No interaction tests.
- **Label-free score-shift diagnostic** for every model.
- **Radiologist score** as context: never pooled, never compared formally.

## 5. Missing and unscored exams

**Unscored exams** (failed preprocessing or embedding) stay in the
denominator.
- In the primary analysis they get the least favourable score, as in v1 rule
  E3.
- An "as scored" analysis is also reported.

**Missing clinical variables** are not imputed in S01. PSA-density analyses
are complete-case and labelled as such.

## 6. Sample size and precision (planning only)

**UCLA `external_primary`** (750 patients, 382 positive).
- Hanley–McNeil SE of an AUROC near 0.60 is about 0.021.
- For a paired difference with a between-model correlation of about 0.3,
  SE ≈ 0.024.
- **Minimum detectable difference at 80% power:**
  - about 0.07 at two-sided α = 0.05;
  - about 0.08 after Holm with 4 arms (α = 0.0125 for the first test).
- This matches the v1 CI width for HBV − volume ([−0.082, 0.009]).
- **Implication:** S01 can detect only large advantages over volume. Smaller
  true differences would appear as "not shown to differ". The report must say
  this.

**UCSF** (up to 921 patients).
- Similar or slightly better precision, depending on prevalence.
- Prevalence is **not** taken from published tables (unopened rule).
- For planning, assume 0.3–0.6: the minimum detectable difference is about
  0.07–0.09.

**PI-CAI research test** (444 patients, 126 positive).
- Wider intervals: a paired-difference minimum detectable difference of
  about 0.09–0.10.

## 7. What changes nothing

- No result from the research test or an external cohort may change:
  - a locked configuration, threshold or calibration;
  - the model list;
  - this plan.
- Post-hoc analyses are labelled [PH] and reported separately.
