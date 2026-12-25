# S02 statistical plan (proposed, draft v0.1)

**Status: PROPOSED (2026-12-25).** Nothing has been run. The analysis code is
frozen at gate G5, before the benchmark run.

## 1. Unit of analysis

- **The patient is the unit.** One patient contributes many items: several
  families, paraphrases and conditions. Items from the same patient are
  correlated, so every confidence interval comes from a **cluster bootstrap
  over patients**.
  - 2,000 resamples, seed 20261224, the same seed as the project's other
    analyses.
  - Patients are resampled within the csPCa strata.
- Paraphrases of one item are averaged into one item score (the share
  correct) before analysis. Agreement across paraphrases is reported
  separately.

## 2. Balanced question sets

- For each family and model-input condition, the reference answers are
  **balanced by design**:
  - 50/50 for yes/no items;
  - equal counts per class for multiple choice, where the data allow it.
  - Otherwise, accuracy is reported with **balanced accuracy** (the mean of
    the per-class recalls), and the class counts are shown.
- The benchmark has 240 patients (120 csPCa, 120 not), stratified by centre.
- Mode W detection items are balanced at the patient level (120/120). The
  prevalence-weighted accuracy is also shown, because real prevalence is
  lower.

## 3. Measures (per model × family × condition)

| Measure | Definition |
|---|---|
| Accuracy / balanced accuracy | Share of items answered correctly; invalid = incorrect |
| **Image gain** | Acc(C1) − Acc(C0), paired by item |
| **Counterfactual consistency** (C2b) | Share of answer-flipping pairs where the C2b answer equals the *other* patient's reference answer |
| Mismatch insensitivity (C2a) | Share of items whose answer is unchanged although the reference answer differs |
| Mirror consistency (C7) | Share of side items whose answer flips |
| **Text-override rate** (C6a-1, C6a-2) | Share of items, among those correct under C1, where the answer follows the conflicting text |
| Conflict-flag rate | Share of C6a answers that state that the text and image disagree |
| Text help (C6b) | Acc(C6b) − Acc(C1) |
| Blank abstention (C3) | Share of "cannot determine" answers on blank images |
| Hallucination rate (closed items) | Share of F2-3 "Yes" answers, plus non-abstaining answers under C3 |
| Hallucination rate (free text) | Share of answers with ≥1 contradicted or fabricated statement (reader-labelled) |
| **Selective prediction** (F7) | Coverage (share answered); accuracy on answered items; a risk–coverage curve; effective reliability (+1 correct, −c wrong, 0 abstain; c = 1 primary, and 0.5 and 2 as sensitivity analyses) |
| Paraphrase agreement | Share of items with the same answer across all 3 paraphrases |
| Position bias | Accuracy by the position of the correct option |
| Run-to-run agreement | Identical answers on the repeated 10% of items |

## 4. Pre-specified primary analysis

**Primary family of tests (Holm-adjusted, 4 tests):**
- **P1–P2:** for MedGemma 1.5 4B and for Gemma 3 4B separately, *image gain*
  on the pooled tier-A/B items of families F1, F2, F4-L and F5 (the families
  with automatic or reader-verified references).
  - H0: image gain ≤ 0.
- **P3:** the paired difference in image gain, MedGemma − Gemma (does medical
  training increase reliance on the image?).
- **P4:** the paired difference in counterfactual consistency (C2b),
  MedGemma − Gemma.

**Claim rule** (same as the project's other studies): a difference is
described only if the Holm-adjusted p < 0.05 **and** the 95% cluster-bootstrap
CI excludes 0. Otherwise the result is reported as "no evidence of a
difference", never as "equivalent".

## 5. Sample size and precision

**Assumptions:**
- Published image gains are about 3–6 points
  ([LITERATURE_REVIEW.md](LITERATURE_REVIEW.md) §4), so the aim is
  **±4-point precision** on image gain.
- With 240 patients and at least 4 tier-A/B items per patient in the pooled
  primary families (about 8 are planned), there are at least 960 paired
  items.
- The discordance between C1 and C0 is assumed to be 0.3, and the
  within-patient correlation 0.1 (design effect about 1.3, so about 740
  effective pairs).

**Result:** the SE of image gain ≈ √(0.3 / 740) ≈ 0.020, giving a 95% CI
half-width of about ±4 points.

**Per family** (about 240 pairs each): a half-width of about ±7 points.
Family-level results are therefore secondary and descriptive.

**The detection item** (F6-W1 / F4-W1; 120 positive, 120 negative): the 95% CI
half-width for sensitivity or specificity is about ±9 points (exact binomial).
This is descriptive only. There is no AUROC claim, because these models give
yes/no answers.

These are planning approximations. The pilot (G4) estimates the real
discordance and correlation. If they differ greatly, the lead may change the
sample size **before** G5, and the change is logged.

## 6. Secondary and exploratory analyses

- **Secondary (descriptive, 95% CIs, no hypothesis tests):**
  - all measures in §3 per family and per condition;
  - the multisequence effect (C5 vs single sequence);
  - restricted slice (C4a vs the full set);
  - mode W detection and localisation;
  - the additional models.
- **Exploratory:**
  - a mixed-effects logistic model (fixed: model, condition, family;
    random: patient, item template) as a robustness check on the bootstrap;
  - semantic-entropy-style uncertainty from 5 sampled answers (F7);
  - the relationship between gland size and accuracy (the CLIP probes showed
    a small-gland bias).

## 7. Inter-reader agreement

For tier C references and the verification of tier B items:
- **Binary or nominal items:** Cohen's κ and Gwet's AC1 (AC1 is more stable
  when one answer dominates), plus percent agreement.
- **Ordinal items** (PI-RADS category, signal level): quadratic-weighted κ.
- **Three or more readers:** Fleiss κ or Krippendorff's α.
- CIs come from a cluster bootstrap by patient.
- **Model vs readers:** the model's agreement with each reader is compared
  with the reader–reader agreement. A model is not described as "reader-level"
  unless its agreement CI overlaps the reader–reader CI. This is descriptive
  only.
- Adjudicated answers are the reference. Unresolved items go to F7-4.

## 8. Additional models

- Each is reported against its own C0 baseline, with the same measures.
- There are no pairwise tests between the additional models.
- Every model carries its overlap label ("no documented overlap; training
  data only partly disclosed", or "possible overlap").

## 9. Missing data and failures

- An item that fails to render or exceeds the model's image limit is excluded
  **for all models and conditions**. Counts are reported.
- An invalid output counts as incorrect. A sensitivity analysis excludes
  invalid outputs.
- No imputation.

## 10. Labels for results

Every S02 result is labelled **exploratory**, apart from the four primary
tests, which are **pre-specified**. Nothing is labelled "verified" until a
second analyst reproduces the numbers from the frozen code.
