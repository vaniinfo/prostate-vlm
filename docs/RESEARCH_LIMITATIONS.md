# Research limitations (consolidated)

**Last updated:** 2026-12-25 (checkpoint 5: external validation).

This page collects the limitations from across the project, with a pointer to
where each is documented in detail. Whenever results are presented, read it
alongside them.

## 1. Data and reference standard

| Limitation | Effect | Detail |
|---|---|---|
| One public development dataset (PI-CAI, Dutch centres) | Every internal estimate comes from one population and scanner fleet | [DATASETS_PHASE2.md](DATASETS_PHASE2.md) |
| Mixed reference standard: 44% of PI-CAI negatives were not biopsied (MRI or follow-up only) | Labels partly depend on the MRI read, so PI-RADS has an advantage and CNN errors are confounded with label noise | [REFERENCE_STANDARD.md](REFERENCE_STANDARD.md) |
| The biopsy-verified subset is not representative (biopsied because suspicious) | Subset AUROCs are 0.03–0.08 lower and must not be read as "true" performance | same |
| The external cohort (UCLA) is biopsy-only, has prevalence 0.51, and over half its negatives are GG1 | Spectrum shift as well as domain shift; PPV, NPV and AUPRC are not comparable | [EXTERNAL_COHORT_VALIDATION.md](EXTERNAL_COHORT_VALIDATION.md) |
| Different gland-mask sources (PI-CAI AI masks vs UCLA semi-automatic masks) | Crop centring may differ. Measurement comparability **could not be established**: UCLA's "reported" volume is the segmentation volume itself (C4), so there is no independent anchor. The combined volume + CNN predictor is therefore omitted (D-24.23). The volume baseline is kept, because it is rank-based within each cohort. | [EXTERNAL_EVALUATION_PROTOCOL.md](EXTERNAL_EVALUATION_PROTOCOL.md) §3–4.1 |

## 2. Evaluation

| Limitation | Effect | Detail |
|---|---|---|
| The research test set (444) has been observed several times (v1 E1, the CLIP benchmark, v2 final refits) | It is not untouched; it gives no fully independent internal estimate | [EVALUATION_PROTOCOL.md](EVALUATION_PROTOCOL.md) §4.5; registry |
| The official PI-CAI folds overlap the research split; the fixed epochs were chosen on overlapping data | They are not an independent check; not comparable to the leaderboard | registry "E1-official protocol v2" |
| Patient-sampling CI width is about 0.10 per run; seed SD on test is 0.014–0.037 | The inputs cannot be ranked on test; the CV-selected HBV is not shown to be superior | [checkpoints/PHASE_3_CHECKPOINT_3_REPORT.md](checkpoints/PHASE_3_CHECKPOINT_3_REPORT.md) |
| **Threshold instability:** the CV sensitivity-0.90 threshold gave test sensitivity 0.68–1.00 across refits, because the refit's logit scale shifts | Threshold-dependent metrics (sensitivity, specificity, PPV, NPV) are **not reliable** estimates. AUROC is the primary metric. In nested development CV, the current method A ranged 0.71–1.00 (HBV) and 0.67–1.00 (full bpMRI). The fold-ensemble method C kept HBV within 0.86–0.98, but it overshoots on average (0.93) and was tested only at 60% → 80% of the pool. Full bpMRI stays "not reliably transferable". | D-24.18, D-24.24; [THRESHOLD_CORRECTION_PROTOCOL.md](THRESHOLD_CORRECTION_PROTOCOL.md) §9 |
| Calibration was transferred from CV; the external prevalence differs | Calibration-in-the-large will be off externally | external protocol §5.3 |
| The UCLA cohort has now been observed once by the CNNs (external v1) | Any further CNN look at UCLA is a second look. VLM evaluations need their own pre-specification and must not be shaped by the CNN results. | D-24.25, D-24.26 |
| Patient-level classification only; lesion masks unused | Not comparable to lesion-level detectors or the PI-CAI challenge metric | [BASELINE_MODELS.md](BASELINE_MODELS.md) §8 |

## 3. Model and interpretation

| Limitation | Effect | Detail |
|---|---|---|
| **Poor external generalization:** UCLA AUROC 0.579 [0.542, 0.613] vs 0.713 on the PI-CAI research test. Domain shift (scanner protocol, calculated b ≈ 1400 HBV, mask source) and spectrum shift (GG1-heavy negatives, prevalence 0.51) are confounded. | Internal estimates overstate performance at another institution. No clinical or cross-site claim is possible for these CNNs. | [checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md](checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md) |
| CNN vs gland volume externally: −0.034 (Holm p 0.26); volume 0.613 | Not shown to add to gland size on either test cohort | same; D-24.26 |
| Operating points do not transfer externally: A specificity 0.12, C 0.06 (86–96% flagged); calibration slopes 0.18–0.73 | Threshold metrics and probabilities are not usable on UCLA-like data | same |
| The CNN's gain over gland volume is not confirmed on test (HBV − volume +0.024 ± 0.030, not significant) | We cannot claim image information beyond gland size, nor absence of shortcut learning | registry; checkpoint 3 report §3 |
| All CNNs are far below the radiologist's PI-RADS on biopsy-verified patients (0.63–0.68 vs 0.776) | No clinical-utility claims | same |
| Random-init 3D ResNet-18; no hyperparameter search; simple augmentation | The results are a baseline, not a ceiling | [BASELINE_MODELS.md](BASELINE_MODELS.md) |
| Late fusion looked better on development but is exploratory | It cannot be promoted without a new pre-declaration | D-24.15; [FUTURE_SEQUENCE_FUSION.md](FUTURE_SEQUENCE_FUSION.md) |

## 4. Pretrained models

| Limitation | Effect | Detail |
|---|---|---|
| Training data of the foundation models is only partly disclosed | Full-text review: for MedSigLIP, MedGemma 1, MedGemma 1.5 and Gemma 3, overlap with PI-CAI or UCLA is **"not named; insufficient disclosure"**. This is **not** "confirmed absent": unnamed internal MRI sets, PMC-OA figures and web images are possible routes. | [ENCODER_VLM_BENCHMARK_PREPARATION.md](ENCODER_VLM_BENCHMARK_PREPARATION.md) §2 |
| ProViCNet provenance unresolved; ProFound and Triad pretrained on our data | ProViCNet blocked; ProFound deferred; Triad excluded | [PROVICNET_PROVENANCE_EVIDENCE.md](PROVICNET_PROVENANCE_EVIDENCE.md) |

## 5. Process

| Limitation | Effect | Detail |
|---|---|---|
| Three official-fold runs had a docs-only dirty tree (D-24.19) | Accepted by the lead; the code was verified identical to the commit; the flag is kept in the outputs | DECISIONS D-24.19 |
| Annotation-derived clinical text (Track B) | Its strategy is unchanged until the lead has discussed it with the radiologist; Phase 4 not started | [TRACK_B_OPTION_B_SUMMARY.md](TRACK_B_OPTION_B_SUMMARY.md) |
