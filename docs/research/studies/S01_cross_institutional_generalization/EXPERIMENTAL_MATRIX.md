# S01 experimental matrix (draft v0.1, for review)

**Status: PROPOSED.**
- Every row is either existing (done, preserved) or proposed (not run).
- "Gate" refers to [PROTOCOL.md](PROTOCOL.md) §10.

**Adaptation levels:**

| Level | Meaning |
|---|---|
| Z | Zero-shot |
| P | Frozen linear probe |
| F | Full training |

**Representations:**

| Code | Representation |
|---|---|
| R1 | Single sequence (T2W / ADC / HBV) |
| R2 | RGB-mapped |
| R3 | Concatenated per-sequence embeddings |
| R4 | Native 3D multi-sequence input |

## 1. Model × level × representation × cohort

| # | Arm | Model | Level | Representations | PI-CAI dev CV | PI-CAI research test (444, observed) | UCLA (750) | UCSF | State |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Conventional | E1 3D CNN HBV (3 seeds; method A and C) | F | R4 (HBV) | done | done | **done (stored; no re-scoring)** | proposed (G6) | locked |
| 2 | Conventional | E1 3D CNN full bpMRI (3 seeds; method A) | F | R4 | done | done | **done (stored)** | proposed (G6) | locked |
| 3 | General vision FM | DINOv2 ViT-B/14 | P | R1 ×3, R2, R3 | proposed (G1, G3) | proposed (G4) | proposed (G5) | proposed (G6) | not run |
| 4 | General CLIP | OpenCLIP ViT-B/16 | Z | R1 ×3, R2 | done (v1) | done (v1) | proposed (G5) | proposed (G6) | locked v1 |
| 5 | General CLIP | OpenCLIP ViT-B/16 | P (nested) | R1 ×3, R2, R3 | re-selection, nested (G3) | proposed (G4); v1 result kept | proposed (G5) | proposed (G6) | partly done |
| 6 | Medical CLIP | BiomedCLIP | Z | R1 ×3, R2 | done (v1) | done (v1) | proposed (G5) | proposed (G6) | locked v1 |
| 7 | Medical CLIP | BiomedCLIP | P (nested) | R1 ×3, R2, R3 | re-selection, nested (G3) | proposed (G4); v1 result kept | proposed (G5) | proposed (G6) | partly done |
| 8 | Medical CLIP | MedSigLIP-448 | Z | R1 ×3, R2 | proposed (G2, G3) | proposed (G4) | proposed (G5) | proposed (G6) | blocked: HF access |
| 9 | Medical CLIP | MedSigLIP-448 | P (nested) | R1 ×3, R2, R3 | proposed (G2, G3) | proposed (G4) | proposed (G5) | proposed (G6) | blocked: HF access |
| 10 | MRI FM (optional) | MRI-CORE | P | R1 ×3, R2, R3 | optional (G1, G3) | optional | optional | optional | not planned by default |
| 11 | Prostate FM | ProViCNet | P (+ native output, secondary) | R4 | **blocked** (provenance) | — | — | conditional (G7) | blocked |
| 12 | Prostate FM | ProFound | P | R4 | **not eligible** (PI-CAI in pretraining) | — | — | conditional (licence; non-PI-CAI training source not specified) | deferred |
| 13 | Comparator | Gland volume (−mL) | — | mask | done | done | done (v1) | proposed (G6) | locked rule |
| 14 | Comparator | PSA density (rank) | — | clinical | proposed (complete case) | proposed | proposed: PSA ÷ mask volume, computed (G5) | proposed: provided PSAD (G6) | new |
| 15 | Context | Radiologist score | — | — | PI-RADS (context) | done (context) | UCLA score (done, context) | per-lesion PI-RADS (G6) | context only |

**Excluded:**
- Triad: PI-CAI and UCLA were in its pretraining.
- PI-CAI-2B: UCLA and UCSF were in its training.
- Park et al.: UCLA and UCSF.
- EmbeddingProstate: no weights.
- MedGemma and Gemma: they belong to S02.

## 2. Number of looks per cohort (pre-declared)

| Cohort | Looks planned by S01 | Notes |
|---|---|---|
| PI-CAI development | unlimited within CV | development only |
| PI-CAI research test | 1 per new locked configuration | logged in `EXPERIMENT_REGISTRY.md` |
| UCLA `external_primary` | **1, for new model arms only** (rows 3–9, 14) | CNN rows use stored predictions |
| UCSF | **1** for all eligible rows at once | after G6 |

## 3. Questions answered by each row group

| Question | Rows |
|---|---|
| Q1 primary (probe vs volume) | 3, 5, 7, 9 (+ 11 if eligible) vs 13 |
| Q2 class comparison | 1–2 vs 3–11 |
| Q3 internal → external | all rows with all three columns |
| Q4 PSA density | all vs 14 |
| Q5 zero-shot | 4, 6, 8 |
| Q6 calibration and threshold | all scored rows |
| Q7 representation | R1–R4 within 3–10 |
| Q8 gland size | all vs 13 |
