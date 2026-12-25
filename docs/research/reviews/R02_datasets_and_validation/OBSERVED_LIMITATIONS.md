# R02: limitations we observed ourselves (not published literature)

**What this file is.**
- These are **our own measurements**, made in Phases 2–3 on our downloaded
  copies of PI-CAI public and Prostate-MRI-US-Biopsy.
- They are first-hand observations. They are **not** findings from the
  published literature, and should not be cited as such. In a manuscript
  they would be clearly labelled as "this work".
- Aggregate numbers only. No patient-level information.

| # | Observation | Dataset | Source in this repo |
|---|---|---|---|
| O1 | PROSTATEx is inside PI-CAI: 328 entries from 327 subjects per `picai_labels`, vs "all" 344 per TCIA | PI-CAI / PROSTATEx | [DATASETS_PHASE2.md](../../../DATASETS_PHASE2.md) §5 |
| O2 | 468 of 1,500 PI-CAI exams are MRI-negative **without histopathology** | PI-CAI | DATASETS_PHASE2.md §2 |
| O3 | 23 PI-CAI patients have 2–3 exams. Splitting must be by patient. | PI-CAI | DATASETS_PHASE2.md §2 |
| O4 | In our 180-day UCLA cohort, **more than half of "negatives" are GG1 cancer** (200 of 368) | UCLA | [EXTERNAL_COHORT_VALIDATION.md](../../../EXTERNAL_COHORT_VALIDATION.md) |
| O5 | 7 UCLA negatives are ambiguous: cancer reported in a core without a Gleason grade | UCLA | EXTERNAL_COHORT_VALIDATION.md §3 |
| O6 | The UCLA collection is described as "3 T Siemens", but it includes 1.5 T series and GE/Philips imports. The high-b image is mostly **calculated** b ≈ 1400. | UCLA | [EXTERNAL_DATASET_VERIFICATION.md](../../../EXTERNAL_DATASET_VERIFICATION.md), DATASETS_PHASE2.md |
| O7 | 46 UCLA targets have conflicting suspicion scores across spreadsheet rows. The UCLA score is not PI-RADS. | UCLA | DATASETS_PHASE2.md |
| O8 | ADC problems: 17 GE exams with negative background fill; 8 implausible gland medians (unstated units; non-diagnostic 1.5 T DWI) | UCLA | DATASETS_PHASE2.md |
| O9 | UCLA "reported" prostate volume equals the segmentation volume (Spearman 0.999). PI-CAI mask vs reported volume: 0.888. Volume comparability across datasets is **not established**. | Both | [EXTERNAL_EVALUATION_PROTOCOL.md](../../../EXTERNAL_EVALUATION_PROTOCOL.md) §4.1, D-24.23 |
| O10 | Text templated from labels collapses: 68 distinct texts for 1,037 UCLA exams (97% shared). Uniqueness comes only from numbers (PSA, volume). | UCLA (similar in PI-CAI) | DATASETS_PHASE2.md; [ANNOTATION_TEXT_SCHEMA.md](../../../ANNOTATION_TEXT_SCHEMA.md) |
| O11 | No identical images across the two datasets (voxel hash on 2,537 exams; 0 duplicate groups) | Both | DATASETS_PHASE2.md §8 |
| O12 | **Performance drop:** CNN HBV AUROC 0.713 on the PI-CAI research test vs 0.579 [0.542, 0.613] on UCLA. Thresholds did not transfer (specificity 0.12 at sensitivity 0.92). Gland volume alone: 0.613. | Both | [PHASE_3_CHECKPOINT_5_REPORT.md](../../../checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md), D-24.26 |
| O13 | Training-data disclosure of candidate encoders is often insufficient to rule out overlap with PI-CAI or UCLA | Both | [ENCODER_VLM_BENCHMARK_PREPARATION.md](../../../ENCODER_VLM_BENCHMARK_PREPARATION.md) §2 |

**How to use this in R02.** These observations motivate the framework
criteria (E2–E9). They show that the problems are real in widely used
collections. They do **not** show how common the problems are in the
literature; that comes from the literature inventory.
