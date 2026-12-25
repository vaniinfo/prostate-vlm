# S03 reference and evidence requirements (proposed, draft v0.1)

**Status: PROPOSED (2026-12-25).**

This file keeps three things apart that are easy to mix up:

| Kind | What it is | Used for |
|---|---|---|
| **Reference standard (R)** | The best available truth: expert annotations, reader consensus, histopathology | **Evaluation only.** It is never an input to the verifier. |
| **Validated evidence (V)** | Automated evidence whose accuracy has been measured **on the target data** against a reference, and meets a pre-set bar | Can produce SUPPORTS or REFUTES |
| **Unvalidated evidence (U)** | Any model output without that local validation (including published models, AI-distributed masks before validation, and all VLMs in v1) | Can only produce UNCERTAIN or flags |

## 1. Reference standards available (PI-CAI development data)

| Reference | Covers claim types | Limits |
|---|---|---|
| Expert csPCa lesion masks (E1) | K1 (presence of **csPCa** lesions), K2, K3, K4 (via mask geometry) | csPCa only. Non-significant lesions and PI-RADS 3 regions are unmarked, so "no mask" ≠ "no lesion". Masks are not linked to the marksheet lesion order. |
| Marksheet exam-level fields (csPCa, ISUP, PI-RADS, PSA, PSAD, volume) | K5 (stated volume, PSAD), K8 consistency | The routine PI-RADS may have used DCE (not released). Volume method not stated per exam. |
| Radiologist consensus (to be collected) | K1 non-csPCa lesions, K6 signal, K7 appropriateness, K8, K9 | Needs readers; agreement is reported |
| Histopathology | K10 only | Not an image-fidelity reference; not used for S03 verdicts |

**Not available:**
- expert zonal masks (PI-CAI has AI masks only);
- expert sector maps;
- radiology reports;
- prior exams.

## 2. Evidence sources and what makes each one "validated"

| Source | Validation needed before tier V | Proposed bar (placeholder; set with readers and the lead) |
|---|---|---|
| E2 gland mask | Compare with reader-verified gland outlines on a sample of development patients (not the evaluation set) | Volume agreement within the published inter-reader range (ICC ≥ 0.9); visual pass rate ≥ 95% |
| E3 zonal masks | Readers accept or reject zone labels at lesion sites on a validation sample | Zone agreement at lesion sites ≥ the reader–reader agreement |
| E4 lesion detector | Trained **without** the evaluation patients (cross-fitting on development folds, or a model whose training data are disclosed and disjoint); validated against E1 plus reader-marked non-csPCa lesions | A pre-set sensitivity at a pre-set false-positive rate per exam. **If none qualifies, K1 verdicts stay UNCERTAIN or INSUFFICIENT.** |
| E5 measurements | Inherit the mask tier. ADC margins come from published wCV (R04). | — |
| E6 metadata | Exact | — |
| E7 registration check | Readers rate alignment on a sample; tolerance set from that | — |
| E8 other VLMs | **Not eligible for tier V in v1** | — |

**Data-overlap rule (I2):**
- Many published prostate models were trained on PI-CAI.
- For each evidence model, the training data are recorded with the
  provenance classes used in
  [ENCODER_VLM_BENCHMARK_PREPARATION.md](../../../ENCODER_VLM_BENCHMARK_PREPARATION.md)
  §2.
- A model **confirmed** to be trained on the evaluation patients cannot be
  tier V for them.
- This applies to the PI-CAI-distributed AI masks too. Their training data
  must be checked before they are promoted.

## 3. Requirements per claim type

| Claim | Minimum reference (for evaluation) | Minimum evidence (for a decisive verdict) | Expected v1 status |
|---|---|---|---|
| K1 presence | E1 + reader-marked non-csPCa lesions | Tier V detector (E4) | Likely UNCERTAIN/INSUFFICIENT for "no lesion" claims, unless a detector qualifies |
| K2 level | E1 geometry + gland extent | E2 (tier V) | Decisive verdicts possible |
| K3 side | E1 geometry | E2 + E6 orientation | Decisive verdicts possible |
| K3 zone | Readers (no expert zonal masks) | E3 (tier V) | Decisive after E3 validation |
| K4 size | Readers re-measure on the PI-RADS sequence (on a sample), or E1 diameter | E1-equivalent region from E4 + E5 | Possible only where a tier V region exists |
| K5 volume | Reader ellipsoid on a sample; marksheet volume | E2 + E5 | Decisive verdicts possible |
| K6 signal | Reader consensus | E5 relative ADC (tier V once margins are set) | ADC direction possible; other terms INSUFFICIENT |
| K7 certainty | Reader judgement of whether certainty fits the evidence | Derived from the other verdicts | Flags only |

## 4. Tasks that need clinical expert review

| # | Task | Why an expert is needed |
|---|---|---|
| X1 | Set the tolerance values in [CLAIM_TAXONOMY.md](CLAIM_TAXONOMY.md) §3 | Clinical judgement on the variation that matters |
| X2 | Rank the harm of each error type | Decides which verifier misses matter most |
| X3 | Validate E2 and E3 on a sample | Promotion from tier U to V |
| X4 | Mark non-csPCa lesions and benign regions on the evaluation set | E1 marks csPCa only |
| X5 | Produce consensus verdicts on claims (blind to the verifier) | The reference for evaluation |
| X6 | Rate whether stated certainty fits the images (K7) | No automated truth |
| X7 | Check that synthetic false claims are realistic and correctly worded | Perturbation realism |
| X8 | Review a sample of `possible_omission` and `misregistration` flags | Detector over-calls; registration tolerance |
| X9 | Answer the [clinical questions](CLINICAL_QUESTIONS.md) | Design choices |
