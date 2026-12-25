# S05 proposed quantitative analyses

**Status: PROPOSED (2026-12-25). Nothing is run.**
- All analyses use **stored predictions** from locked models and existing
  dataset fields.
- No model is trained or re-run, and no preprocessing is changed.

## 1. What already exists (motivation only)

These are UCLA results from checkpoint 5, **exploratory unless marked**
([report](../../../checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md)):

| Observation | Value | Status |
|---|---|---|
| HBV AUROC: PI-CAI research test vs UCLA | 0.713 vs 0.579 [0.542, 0.613] | Pre-specified (verified) |
| Gland volume alone at UCLA | 0.613 [0.572, 0.651] | Pre-specified |
| HBV vs volume, by negative type (UCLA) | Benign negatives: 0.603 vs 0.697. GG1 negatives: 0.559 vs 0.543. | Exploratory |
| HBV within UCLA volume tertiles | 0.52 / 0.61 / 0.55 | Exploratory |
| Subgroups (3 T, Siemens, 3D T2W, biopsy type, timing) | 0.52–0.59; small subgroups too small for estimates | Exploratory |
| Specificity at locked thresholds | 0.06–0.12 | Pre-specified |

**What these data cannot tell us:**
- UCLA differs from PI-CAI at the same time in:
  - scanner and protocol (mostly 3D T2W; calculated b ≈ 1400);
  - mask source;
  - reference standard (biopsy-only);
  - prevalence (0.51 vs 0.28);
  - the spectrum of negatives (GG1-rich).
- **No single-cohort analysis can attribute the decline to any one of
  these.** The hypotheses below are framed accordingly.

## 2. Exploratory hypotheses (to examine, not to claim)

| ID | Hypothesis (direction stated, not assumed true) | Axis | Testable where |
|---|---|---|---|
| H1 | The CNN separates csPCa from benign negatives better than from GG1 negatives | D2, E1 | R-dev (OOF) now; external later |
| H2 | CNN discrimination within volume strata is lower than overall (much of the signal is size) | A1 | R-dev now |
| H3 | Errors are more common for TZ and small index lesions | A2, A3 | R-dev now (expert masks + AI zonal masks) |
| H4 | Errors are more common with inadequate DWI quality or T2W–ADC misalignment | B1, B2, C4 | R-dev after the reader review; automated descriptors on R-dev |
| H5 | Calculated vs acquired high-b changes score distributions | C2 | **Not testable** within PI-CAI (all acquired) or UCLA (all calculated). Needs data with both. |
| H6 | Reference-standard type changes the apparent specificity | E1 | R-dev: biopsied vs MRI-negative unbiopsied negatives |

## 3. Analyses on development data (R-dev; allowed once approved)

1. **Stratified OOF AUROC and calibration** by:
   - volume tertile;
   - index-lesion zone and size;
   - negative type (GG0 biopsied, GG1, MRI-negative unbiopsied);
   - centre and vendor;
   - field strength.
   
   95% CIs come from the shared bootstrap (2,000 resamples, seed 20261224).
2. **Interaction models (exploratory):** logistic regression of csPCa on the
   model score × stratum, with and without log gland volume. Report the
   interaction coefficients with CIs and **no significance claims**.
3. **Automated quality descriptors** (computed on development images only):
   - T2W–ADC gland-mask overlap and centroid shift (misregistration proxy);
   - background noise or SNR proxies per sequence;
   - ADC of normal-appearing PZ.
   
   These are **descriptors**, not quality labels. They are compared with
   the reader ratings from the case review.
4. **Error concentration:** the share of FPs and FNs per taxonomy category
   vs the category's share of the cohort (relative concentration, with CIs).

## 4. Analyses on UCLA stored predictions (only with explicit approval)

- Restricted to **existing stored predictions and existing dataset fields**:
  biopsy type, timing, Gleason, gland volume, DICOM header fields already
  extracted.
- **No new image processing of UCLA** for S05 without a separate decision,
  because it risks becoming tuning against external data.
- Any table is labelled "exploratory; UCLA already observed; not
  confirmatory".

## 5. Rules against tuning to external results

- No preprocessing, normalisation, threshold or model change is made in
  response to S05 findings on UCLA.
- If S05 suggests a fix (e.g. intensity harmonisation), it is developed on
  **development data only**. It is evaluated on external data only under a
  new pre-specified protocol, on a cohort not used to suggest it.
