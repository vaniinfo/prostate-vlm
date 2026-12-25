# S01 research questions (protocol draft v0.1, for review)

**Status: PROPOSED. Not approved. Nothing in this folder has been run.**

## Background in one paragraph

Our locked 3D CNN reached AUROC 0.713 on the PI-CAI research test, but
**0.579 at UCLA**. Gland volume alone reached 0.613 at UCLA, so the CNN was
not shown to add anything over gland size there. The locked operating points
did not transfer: specificity was 0.06–0.12 (checkpoint 5, D-24.26).

Earlier, on PI-CAI only:
- frozen OpenCLIP and BiomedCLIP embeddings with a linear probe reached 0.64–0.71;
- zero-shot prompts were at chance;
- no probe beat gland volume;
- probe scores correlated with small glands (VLM_BENCHMARK_RESULTS.md).

S01 asks whether these findings hold across model classes and institutions.

## Terms used

| Term | Meaning |
|---|---|
| **External / independent cohort** | Patients from an institution that the model and its pretraining did not see. "Did not see" is judged with the provenance classes in [PROTOCOL.md](PROTOCOL.md) §3 |
| **Zero-shot** | Scoring images with text prompts and no training on our labels |
| **Linear probe** | The pretrained encoder is frozen. Only a simple logistic regression is trained on its image features, using PI-CAI development data |
| **Calibration** | Whether a predicted risk of, say, 30% means about 30% of such patients actually have csPCa |
| **Operating point / threshold** | The score cut-off used to call a scan positive |
| **Interpretable comparator** | A simple measurement a clinician already understands: gland volume, PSA density |

## Questions

| # | Question | Type |
|---|---|---|
| **Q1** | On an independent cohort, does any pre-specified pretrained encoder with a linear probe discriminate csPCa better than **gland volume alone**? | **Primary** (confirmatory, per cohort) |
| Q2 | How do the model classes compare with each other on the same external patients? The classes are: conventional CNN (locked; existing results), general vision foundation model, general and medical CLIP-style models, and eligible prostate-specific foundation models | Secondary |
| Q3 | How large is the internal → external change for each class, measured on PI-CAI development CV, then the PI-CAI research test, then the external cohort? | Secondary (descriptive) |
| Q4 | Does any model beat **PSA density** where PSA density is available, on the same patients? | Secondary |
| Q5 | Do zero-shot prompt scores carry any signal on external data? Prior evidence says no | Secondary |
| Q6 | Are calibration and pre-set operating points preserved externally for each class? | Secondary |
| Q7 | How do input representation and sequence coverage change results? Options: T2W, ADC, HBV, RGB-mapped, and concatenated per-sequence features | Exploratory |
| Q8 | How much of each model's signal is gland size? (correlation with volume; performance within volume strata) | Exploratory |
| Q9 | Can UCSF ProstateMR serve as a second, cleaner external cohort, and what would it need? | Feasibility (documentation only; see [PROTOCOL.md](PROTOCOL.md) §9) |

## What S01 will not claim

- Clinical validity or utility.
- That any model "understands" the prostate. That question belongs to S02.
- That a model is "unseen" by a cohort when its training data are only
  partly disclosed.
- Any new clinical threshold.
- That a difference exists, unless the pre-specified rule in
  [STATISTICAL_PLAN.md](STATISTICAL_PLAN.md) is met.
