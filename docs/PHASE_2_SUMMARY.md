# Phase 2 summary: data pipeline, quality control and splits

Date: 2026-12-21. Status: **complete, awaiting review.** Phase 3 (model
benchmarking) and Phase 4 (training) have **not** started. No model weights
were downloaded and no GPU was used: everything ran on CPU.

Deliverables:
- [DATASETS_PHASE2](DATASETS_PHASE2.md): measured dataset characteristics, QA, splits, leakage, overlap;
- [DATA_CONTRACT](DATA_CONTRACT.md): machine-readable exam records;
- [PREPROCESSING](PREPROCESSING.md): pipeline, parameters, alignment noise floor;
- [ANNOTATION_TEXT_SCHEMA](ANNOTATION_TEXT_SCHEMA.md): annotation-derived clinical text (B1);
- [EXTERNAL_DATASET_VERIFICATION](EXTERNAL_DATASET_VERIFICATION.md): licence, access, labels, overlap of the external set;
- package `src/prostate_vlm/data/`, scripts `inspect_dataset.py`, `preprocess.py`,
  `make_splits.py`, `download_prostate_mri_us_biopsy.py`,
  `check_cross_dataset_duplicates.py`;
- tests in `tests/test_data.py`;
- onboarding: Modules 9 and 10 updated, new exercise P1
  (`docs/onboarding/exercises/phase2_mri_data.py`).

Per-exam outputs (records, QA tables, manifests, figures, preprocessed arrays)
contain patient identifiers or images. They are in the git-ignored `data/` and
`outputs/` folders and are **not committed**.

## 1. What was done, by section of the authorization

| Request | Done | Where |
|---|---|---|
| §3 Download PI-CAI | All 5 image folds (md5 verified) + labels repo at a fixed commit | DATASETS_PHASE2 §1 |
| §3 Verify, then download Prostate-MRI-US-Biopsy | Licence, access, IDs, sequences, pathology, csPCa definition, label levels and overlap checked first; then all MR + SEG series from IDC v26 | EXTERNAL_DATASET_VERIFICATION; DATASETS_PHASE2 §1, §6 |
| §3 PROSTATEx overlap | Verified: all 328 mapped exams are in PI-CAI; excluded from independent evaluation; encoded as leakage links | DATASETS_PHASE2 §5 |
| §4.1 Inventory + data contract | `ExamRecord` JSONL, radiology and pathology fields kept separate, explicit missing-value statuses, label provenance; no label inferred | DATA_CONTRACT |
| §4.2 Loaders | MHA, NIfTI, DICOM series, DICOM-SEG; 2D, 2.5D, 3D, lesion-centred views; reorientation, physical-space resampling, sequence-specific normalization, raw ADC kept | PREPROCESSING |
| §4.2 Alignment validated | Visual (checkerboards) and quantitative (translation screen + measured noise floor) | PREPROCESSING §2 |
| §4.3 QA | All listed checks, on every exam of both datasets; visual QA figures for normal, abnormal and problem cases | DATASETS_PHASE2 §6–§8 |
| §4.4 Splits | Patient-level, stratified, hashed manifests, fixed seed; external dataset isolated; leakage checks pass | DATASETS_PHASE2 §3 |
| §4.5 Evaluation settings | Patient detection, oracle lesion characterization, anatomy VQA; using lesion masks to pick inputs for detection raises `LeakageError` | PREPROCESSING §5 |
| §5 Text schema | Implemented and measured; no training | ANNOTATION_TEXT_SCHEMA |
| §6 Compute | CPU only; no gated models; no services stopped; no cloud | — |
| §7 Onboarding | Modules 9, 10 + exercise P1 with solutions | docs/onboarding |
| §8 Subset first | 42 PI-CAI + 36 external exams validated before scaling to all exams | PREPROCESSING §6 |

## 2. Actual dataset characteristics

Measured on **every** exam of both datasets (details: DATASETS_PHASE2 §2, §6, §7).

| | PI-CAI public (development) | Prostate-MRI-US-Biopsy (external test) |
|---|---|---|
| Exams / patients | 1,500 / 1,476 | 1,037 / 842 (153 patients with repeat MRI) |
| Images on disk | 7,495 `.mha`, 26.9 GB | 3,057 MR + 2,328 SEG DICOM series, 13.1 GB |
| Complete bpMRI (T2W + HBV + ADC) | 1,500 (100%) | 981 (95%); 21 without T2W |
| csPCa (ISUP / GG ≥ 2) | 425 (28%) | 485 of 952 labelled (51%); 85 without a label |
| Reference standard | Biopsy or prostatectomy; **468 MRI-negative exams without histopathology** | Systematic + fusion biopsy (earliest session within 180 days) |
| Suspicion score | PI-RADS (routine) | UCLA score (never converted to PI-RADS) |
| Lesion masks | 459 csPCa lesions on 425 exams (expert), median 1.07 mL | 1,312 radiologist target ROIs (suspicious, not confirmed), median 0.34 mL |
| T2W | 2D axial, median 0.5 mm in-plane, 3.0 mm slices, median 15.8° oblique (max 42°) | Mostly 3D (960), 0.66 mm in-plane, 1.5 mm slices; 56 exams 2D |
| HBV / ADC | Mostly 2 × 2 × 3–3.6 mm | Mostly 1.62 × 1.62 × 3.6 mm (calculated high b) |
| ADC gland median (10⁻⁶ mm²/s) | 1,420 (IQR 1,335–1,533) | 1,508 (IQR 1,430–1,578), 992 exams; GE background −1/−256; 2 Philips maps in other units |
| Scanners | Siemens + Philips, 3 Dutch centres | Mostly Siemens 3 T; 44 exams at 1.5 T; 26 GE, 9 Philips |
| Clinical data | PSA, PSAD, volume, age (some missing) | PSA, volume; **no age, no PSAD** |
| QA status | 1,377 OK, 123 warning, **0 error** | 805 OK, 211 warning, 21 error (no T2W) |
| Identical images | 0 within, 0 across datasets | 0 within |

## 3. Preprocessing results

Subset first (42 PI-CAI + 36 external exams), then every exam.

| | PI-CAI (`v1`) | Prostate-MRI-US-Biopsy (`v1`) |
|---|---|---|
| Exams processed | 1,500: 1,499 OK, 1 warning | 1,037: 1,016 OK, 21 errors (no T2W; expected) |
| Output | `[3, 24, 256, 256]` float32 (T2W, HBV, ADC at 0.5 × 0.5 × 3 mm) + `adc_raw` + masks | same |
| Reproducibility (re-run, byte-identical) | 3/3 | 3/3 |
| Lesion volume after vs before (mL ratio) | 425 exams: median 1.00, p5–p95 0.84–1.09, max 1.73; **1 exam 0.0** (below) | 1,013 exams: median 1.00, p5–p95 0.78–1.23, range 0.36–2.02 (tiny target ROIs, 1.5 → 3 mm slices) |
| Runtime (CPU, alignment screen off) | 21 min (0.85 s/exam) | 19 min (1.1 s/exam) |
| Disk | 26 GB | 20 GB |

**The one PI-CAI failure.** In one exam the AI gland mask used to centre the
crop (Bosma22b) outlines bowel above the bladder, 78 mm from the prostate. The
crop therefore misses the prostate and the csPCa lesion. A second gland model
(Guerbet23) makes the same mistake; both zonal models (HeviAI23, Yuan23) and
the AI lesion detector find the prostate. Comparing the centres of the four AI
masks on **all 1,500 exams**, this is the only exam where they differ by more
than 20 mm (2 exams > 10 mm). It is detected automatically (preprocessing
status `warning`) but not corrected. **Decision needed:** exclude this exam or
re-centre it by hand. A 2-vs-2 model disagreement has no principled automatic
answer.

Alignment between sequences was screened on the subsets (it is too noisy to be
a measurement: median 2–3 mm, p90 5–7 mm even for HBV vs ADC, which share an
acquisition). See [PREPROCESSING](PREPROCESSING.md) §2.

## 4. Splits and leakage

| Manifest | Content | SHA-256 (first 16) | Leakage checks |
|---|---|---|---|
| `picai_dev_v1` | train 896 / val 151 / test 453 exams (884 / 148 / 444 patients) | `be41f7e89699e2b5` | all pass |
| `picai_folds10_v1` | 10 patient folds | `09a88fff167e8869` | all pass |
| `picai_dev_v1_external` | dev + all 1,037 external exams as `external_test` | `da4664205d6a0ec4` | all pass, including the voxel-hash duplicate check |

Primary external test set: **764 patients** (389 csPCa / 375 not), one exam
each, complete bpMRI, biopsy label within 180 days.

## 5. Test results

| Check | Result |
|---|---|
| `pytest` (whole repository) | **106 passed**, 0 failed (49 in `tests/test_data.py`, on synthetic phantoms; no patient data needed, so they run in CI) |
| `ruff check` / `ruff format --check` on `src`, `scripts`, `tests` | clean |
| Links in `docs/`, `README.md`, `data/README.md` | 0 broken |
| Onboarding exercise P1 solution | runs end to end (about 3 s), output matches the documented expected output |
| Privacy scan of files to be committed | no patient IDs, study/series UIDs or data paths with IDs |

What the data tests cover: sequence identification (including real external
series descriptions that once failed), Gleason → ISUP, data-contract round
trip, resampling keeps label values, preprocessing shapes, missing sequences,
ADC background handling, byte-identical reproducibility, detection of a 6 mm
misalignment, QA flags, split leakage (patient overlap, external isolation,
tampered manifests), `LeakageError` for lesion-based input selection in
detection, text variants (no PI-RADS/UCLA in `target_free`, missing ≠
negative, equivalence keys), and grid matching.

## 6. Unresolved issues

| # | Issue | Impact | Proposed handling |
|---|---|---|---|
| 1 | Our splits differ from the official PI-CAI challenge folds | Our numbers are not directly comparable to published PI-CAI cross-validation results | **Decision needed.** Keep ours (stratified, reproducible) and additionally report on the official folds for comparison? |
| 2 | HBV/ADC vs T2W alignment can only be screened, not measured: noise floor median 2–3 mm, p90 5–7 mm; HBV estimates mostly unreliable | Small misregistrations stay undetected. No motion or distortion correction | Visual QA only; treat as a known limitation. Registration is a possible Phase 3+ ablation |
| 3 | External label window (earliest biopsy 0–180 days) is a project choice; 58 exams change label in a later session; fusion biopsies can target previously positive sites | External prevalence and AUROC depend on it | Primary analysis as defined; sensitivity analysis with "any session" and with "fusion only" |
| 4 | UCLA target ROIs are suspicion regions, not confirmed cancers | Lesion-level external metrics are not like PI-CAI's | Exam-level is the primary external endpoint |
| 5 | External DWI quality: 6 non-diagnostic, 2 with unknown ADC units, 17 GE with negative background (now handled) | Few exams, but they can produce confident errors | Kept in the primary analysis (real-world), excluded in a sensitivity analysis |
| 6 | 3D T2W (1.5 mm) downsampled to 3 mm to match PI-CAI | Loses detail on the external set | Phase 3 may compare native-resolution inputs |
| 7 | Crops are centred on an AI gland mask (Bosma22b for PI-CAI). It sometimes misses the edge of the peripheral zone (lesions up to 94% outside it) | Inputs could miss edge lesions if the gland mask were used to restrict inputs | Never restrict inputs to the gland mask; the 128 mm crop covers these lesions |
| 8 | B1 `target_free` text without numbers collapses to 4 distinct texts on PI-CAI; `radiology_only` to 73 (PI-CAI) and 68 (external). *Corrected in Phase 3: the originally reported 7 and 101 came from a report generated before pathology-derived statements were removed, so they included label leakage.* | Image–text contrastive learning with these texts has very many false negatives and little information | Phase 4 design decision: multi-positive / SupCon losses, include numeric clinical fields, or treat B1 as structured labels (E3 vs E4 is exactly this question) |
| 9 | Pretraining overlap: several prostate foundation models report PI-CAI (and some the external set) in pretraining | Their external results would not be clean | Flag per model in Phase 3 |
| 10 | Two PI-CAI expert masks have headers rotated about 2.5° vs T2W (both empty) | None now | Flagged; documented rule if it recurs |
| 11 | *Resolved.* Synthetic phantom IDs used to coincide with real PI-CAI case IDs | — | Moved to an unused range (patients 99000+, studies 9900000+) in `synthetic.py`, tests and exercise P1 |
| 12 | Pre-existing formatting issue in a Python block of the onboarding answer key | Cosmetic | Fix when onboarding is next edited |
| 13 | Original IDC download folder (`raw/.../dicom`) is empty after reorganising into short paths; PI-CAI zips (26.9 GB) kept | Disk only | Can be deleted after review |
| 14 | One PI-CAI exam: the AI gland mask used for cropping marks bowel, so the preprocessed crop misses the prostate (§3) | 1 of 1,500 exams; its csPCa lesion is lost | **Decision needed:** exclude or re-centre by hand. Add a gland-mask agreement check to QA in Phase 3 |

## 7. Recommendations for Phase 3

1. **Start with the evaluation harness, not models.** Wire the three
   evaluation settings to the manifests (`picai_dev_v1`, `picai_dev_v1_external`
   + eligibility list) and to a fixed metrics module (exam-level AUROC with
   bootstrap CIs, calibration, sensitivity at fixed specificity), so every
   model is scored the same way.
2. **Supervised reference first (E1).** A small 3D CNN on the v1 tensors
   (3 × 24 × 256 × 256) as the floor every VLM must beat, trained on train and
   tuned on val only.
3. **Benchmark order for RQ1/RQ2:** open prostate image encoders (linear probes,
   with the pretraining-overlap flag), then general and medical VLMs zero-shot
   in the anatomy-VQA and oracle-characterization settings. Gated models need
   your approval of the licence terms first.
4. **Check GPU memory before each GPU job** (per §6). The RTX 3090 (24 GiB)
   runs 4–9B VLMs in bf16 only when Ollama has released its VRAM; free VRAM
   was measured as low as 0.4 GiB ([COMPUTE_FEASIBILITY](COMPUTE_FEASIBILITY.md)).
   Ollama will not be stopped automatically.
5. **Decide issues 1 (official folds), 14 (one exam with a failed gland
   mask) and 8 (text design)** — 1 and 14 before Phase 3 results, 8 before Phase 4.
6. Keep the external set locked: no thresholds, prompts or hyperparameters
   from it. The manifest and `LeakageError` enforce this in code.
