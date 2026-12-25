# Dataset feasibility matrix

> **Superseded as the dataset inventory (2026-12-25).** The authoritative, up-to-date list is [DATASET_REGISTRY.md](DATASET_REGISTRY.md) ([CSV](DATASET_REGISTRY.csv)). This document is kept unchanged as the Phase 1 feasibility judgement (historical record); where they disagree, the registry wins.

Which datasets can realistically support which task and research question.
Based on [DATASETS.md](DATASETS.md) and [`evidence/datasets.json`](evidence/datasets.json).
Ratings are judgements from the documented annotations, not measured results.

Legend: ●● primary choice · ● usable · ○ marginal · — not possible ·
🔒 needs access request/DUA (mentor approval first).

## 1. Tasks

| Dataset | csPCa patient-level classification | Lesion-level classification | Lesion detection/segmentation (spatial GT) | Zonal / gland segmentation | PI-RADS prediction | VQA with structured GT | Retrieval (B1 text) | Authentic report text (B2) | DCE |
|---|---|---|---|---|---|---|---|---|---|
| PI-CAI public | ●● | ● (ISUP per lesion) | ●● (masks) | ? (gland/zone masks not verified in this survey) | ○ (routine; not for AI benchmarking) | ●● | ●● | — | — |
| PROSTATEx (+masks) | ● (overlaps PI-CAI) | ●● (points; ClinSig) | ● (299 masks, train only) | ● (Seg-Zones 98) | — | ● | ● | — | ●● |
| PROSTATEx-2 | — | ○ (112 lesions) | — | — | — | ○ | ○ | — | ● |
| Prostate158 🔒 | ● (GGG ≥ 1 def.) | — | ● (PI-RADS ≥ 4 masks) | ●● | ○ | ● | ○ | — | — |
| Prostate-MRI-US-Biopsy | ●● (biopsy cores) | ● (target ROIs) | ○ (STL ROIs, coordinates) | ○ (gland surfaces) | — (UCLA score) | ● | ● | — | — |
| UCSF-ProstateMR 🔒 | ●● | ● | ○ (boxes) | ○ | ● | ● | ● | — | — |
| BIMCV-Prostate 🔒 | ○ (label provenance unclear) | — | ○ (125 boxes) | ○ | — | ○ | — | — (planned) | — |
| fastMRI Prostate 🔒 | — (no pathology) | — | — | — | ● (single reader) | ○ | ○ | — | — |
| PROMISE12 🔒 / NCI-ISBI / MSD05 / PROSTATE-3T | — | — | — | ●● | — | ○ (anatomy Qs) | — | — | — |
| QIN-Repeatability | — | — | ○ | ● | — | — | — | — | ● |
| PROSTATE-DIAGNOSIS | ○ | — | ○ (few masks) | ● | ? | ○ | — | ○ (~54 subjects, unverified content) | ● |
| PROSTATE-MRI / Fused-MRI-Pathology | — | — | ○ (histology-mapped) | — | — | — | — | — | ● (Fused) |

## 2. Research questions (RQ definitions in [RESEARCH_QUESTIONS.md](RESEARCH_QUESTIONS.md))

| RQ | Minimum data | Feasible now (open data)? | Recommended datasets |
|---|---|---|---|
| RQ1 general LVLMs on prostate MRI | Images + structured labels for VQA/classification | **Yes** | PI-CAI public (dev/test), Prostate-MRI-US-Biopsy (external) |
| RQ2 medical vs general VLMs | Same as RQ1 | **Yes** | Same as RQ1 |
| RQ3 prostate contrastive pretraining vs medical CLIP (retrieval) | Paired image–text | **Only for B1 text** (annotation-derived). Authentic-report retrieval: **no** | PI-CAI (train/test), Prostate-MRI-US-Biopsy (external B1 text) |
| RQ4 T2W vs ADC vs DWI vs combination | Multisequence + labels | **Yes** (bpMRI). DCE only in PROSTATEx/small sets | PI-CAI; external: Prostate-MRI-US-Biopsy (837 with DWI) |
| RQ5 cross-dataset generalisation | ≥ 2 non-overlapping institutions | **Yes, with care** | Train PI-CAI → test Prostate-MRI-US-Biopsy (US) and Prostate158 🔒 (DE); never PROSTATEx |
| RQ6 contrastive pretraining → downstream classification | Pretraining pairs + labelled downstream | **Yes for B1**; B2 needs institutional reports | PI-CAI (patient-disjoint pretrain/downstream splits), external as RQ5 |
| RQ7 pretraining → localisation/segmentation | Spatial GT | **Yes** | PI-CAI masks; PROSTATEx_masks only if PI-CAI not used |

## 3. Recommended dataset plan

1. **Development:** PI-CAI public, patient-level splits (one study per patient
   per split; 1,476 patients), stratified by csPCa and centre.
2. **External test (US):** Prostate-MRI-US-Biopsy (837 patients with T2W + DWI/ADC);
   csPCa defined from biopsy cores as Gleason ≥ 3+4, harmonised to PI-CAI's ISUP ≥ 2.
3. **External test (EU, optional):** Prostate158 after an access request
   (mentor approval); re-label with ISUP ≥ 2 if the patient-level GG allows.
4. **Do not use PROSTATEx** alongside PI-CAI (overlap).
5. **Segmentation warm-ups / anatomy VQA:** NCI-ISBI 2013, MSD Task05 (no overlap
   claims with PI-CAI verified — keep them out of any PI-CAI test).
6. **B2 qualitative pilot only:** PROSTATE-DIAGNOSIS XLS report text, after
   inspection — too small and legacy for training.
