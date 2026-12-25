# S05 proposed case-review protocol (radiologist-assisted review of model disagreements)

**Status: PROPOSED (draft v0.1, 2026-12-25).**
- **No cases have been selected.**
- No reader has been recruited.
- This document defines the rules that a future selection would follow,
  after approval.

## 1. Purpose and limits

- **Purpose:** generate **exploratory hypotheses** about where the locked
  models fail, by having radiologists characterize a structured sample of
  errors and of correct cases.
- **Not purposes:**
  - to explain the UCLA decline;
  - to tune preprocessing or models;
  - to estimate error rates for a population.
- **Separation from confirmatory work:** findings are labelled
  **exploratory**. Any mechanism they suggest must be tested later on
  **untouched data** with a pre-specified protocol (§8).

## 2. Which cohort (lead decision D-24.35: R-dev is the proposed initial cohort; no UCLA review at this stage)

| Option | Data | Allowed? | Note |
|---|---|---|---|
| **R-dev (recommended first)** | PI-CAI development pool, **out-of-fold** predictions from the locked CV runs | Yes (development data) | No look-budget cost. Expert lesion masks and PI-RADS available. |
| R-ext | UCLA `external_primary`, **stored** locked predictions only (no re-scoring, no re-processing) | **Not at this stage (D-24.35).** Any later use needs explicit lead approval and stays exploratory. | UCLA is already observed by the locked CNNs. A case review does not change any model. But the review turns UCLA into an *exploratory* cohort for these mechanisms, so it cannot later confirm them. `scripts/evaluate_external.py run` is never re-run. |
| Not allowed | PI-CAI research test (444) | Only locked, approved configurations; every look logged | Not for exploratory case review |
| Not allowed | UCSF | Unopened | — |

## 3. Sampling frame and strata (rules fixed before any selection)

**Model and operating point:**
- The locked HBV model (method A threshold for R-dev OOF; the locked
  threshold for R-ext).
- Volume and full-bpMRI scores are recorded for disagreement strata.

**Strata:**

| Stratum | Definition | Planned n per cohort |
|---|---|---|
| S-FP-high | Negatives with scores in the top decile | 25 |
| S-FN-low | csPCa positives with scores in the bottom decile | 25 |
| S-DIS | Model disagreement: the HBV CNN and gland volume rank the patient in opposite thirds | 20 |
| S-TP | Correct positives (controls), score-matched to S-FN by volume tertile | 15 |
| S-TN | Correct negatives (controls), volume-matched to S-FP | 15 |
| **Total** | | **100 per cohort** |

**Selection procedure:**
- Within each stratum, select at random with a fixed seed (20261224), with
  the strata balanced by volume tertile where possible.
- Stratum membership is computed by a committed script **before** any
  reader sees a case.
- The selection list is stored locally only. It is never committed.
- No case is added or removed after selection, except under the
  pre-specified exclusion rules (missing sequence; corrupted file).
  Exclusions are counted and reported.

## 4. Reference standards per question

| Question | Reference |
|---|---|
| Is the patient csPCa positive? | Dataset pathology (PI-CAI marksheet; UCLA biopsy). This is never re-adjudicated by readers. |
| Where is the cancer? | PI-CAI expert masks; UCLA target ROIs and biopsy cores |
| What does the image show (quality, mimic, artefact, zone)? | **Reader consensus** (2 readers + adjudication) |
| Is there a visible lesion the reference missed? | A reader opinion only, recorded as "possible reference error". The label is never changed. |

## 5. Reader instructions (draft)

**Readers:** 2 radiologists with prostate MRI experience, plus 1
adjudicator.

**Blinding:**
- Readers are blinded to the model score, the stratum and the pathology
  **for the first pass**.
- The first pass rates image quality, anatomy and findings independently of
  the outcome.
- A **second pass** unblinds the pathology and the model output, and asks
  about the likely failure category.

| Pass | Items (structured form, local only) |
|---|---|
| **1 (blinded)** | PI-QUAL v2 per sequence (binary + 3-point); DWI distortion (none / mild / marked); T2W–ADC misalignment (none / < 5 mm / ≥ 5 mm); motion; gas artefact; gland size impression; BPH pattern; visible focal lesion(s) with zone, side and level; PI-RADS (bpMRI) of the most suspicious lesion; confidence |
| **2 (unblinded)** | For errors: the most likely contributing category from [FAILURE_TAXONOMY.md](FAILURE_TAXONOMY.md) (one primary, up to two secondary); mimic type for FPs (BPH nodule, prostatitis, haemorrhage, atrophy, central zone, AFMS, other); for FNs: lesion visible in retrospect (yes / subtle / no); "possible reference error" flag |

**Other conditions:**
- Readers use a local viewer. No images leave the machine.
- **Time estimate:** about 5–8 minutes per case for pass 1 and about 2
  minutes for pass 2, so about 12–17 hours per reader per 100-case cohort.
- **Calibration:** 10 practice cases from outside the sample, with a short
  answer guide.

## 6. Analysis of the review

- **Inter-reader agreement:** κ / Gwet's AC1 for pass-1 items.
- **Descriptive comparisons:** the frequency of each category in the error
  strata vs the control strata, with odds ratios and 95% CIs (a cluster
  bootstrap is not needed: one case per patient). These are reported as
  **exploratory associations**.
- Hypothesis-generating tools (e.g. slice-discovery methods) may be run on
  embeddings of R-dev only, and labelled as such.

## 7. What is forbidden in S05

- Selecting cases before approval.
- Re-running UCLA inference, re-processing UCLA images to change model
  inputs, or changing any locked model.
- Adjusting preprocessing, thresholds or models because of what is seen in
  UCLA cases.
- Stating that the UCLA decline is caused by scanner, protocol or any other
  factor.

## 8. Path to confirmation (future, separate approval)

1. Turn each promising exploratory association into a pre-specified
   hypothesis with a direction and an interaction test.
2. Test it on **untouched** data:
   - UCSF ProstateMR, only if its role is approved;
   - a partner cohort; or
   - PROMIS, only after application and approval.
3. Where possible, use a **within-patient** design for acquisition
   hypotheses (the same patients scanned twice, as in Yilmaz 2024).
4. Grade the credibility of any subgroup claim (ICEMAN).
