# S01 dataset requirements (draft v0.1, for review)

**Status: PROPOSED.**
- No new dataset is requested or downloaded by this document.
- Dataset facts come from [DATASET_REGISTRY.md](../../../DATASET_REGISTRY.md)
  and [DATASET_COMPARABILITY.md](../../../DATASET_COMPARABILITY.md).

## 1. Cohorts

| Role | Cohort | Size | State | Rules |
|---|---|---|---|---|
| Development | PI-CAI `picai_dev_pool_eval`, 5 folds `picai_dev_cv5_v1` | 1,031 patients (292 csPCa) | local; locked | Repeat exams in the same fold. All S01 selection happens here |
| Internal test | PI-CAI `picai_research_test` | 444 (126) | local; **already observed** | Only locked, approved configurations; every look logged |
| External 1 | UCLA Prostate-MRI-US-Biopsy `external_primary` | 750 (382) | local; cohort locked 2026-12-22; **CNNs already evaluated once** | Reserved for separately pre-specified evaluations. **No re-scoring of locked CNNs.** New model arms need G5 |
| External 2 (candidate) | UCSF ProstateMR | 973 exams / 921 patients | **UNOPENED**: not requested, not downloaded, outcome tables not read | Conditions in UCSF_DATASET_FEASIBILITY.md §6 and PROTOCOL.md §9 |

## 2. Required fields per cohort

| Field | PI-CAI | UCLA | UCSF (from documentation) |
|---|---|---|---|
| T2W, ADC, high-b DWI | yes | yes (HBV calculated, b ≈ 1400) | yes. ADC/DWI registered to T2W; DWI b600 or b1350 |
| Gland mask (slice rule; volume) | AI mask (Bosma22b) | semi-automatic (`gland_volume_ml`) | NN-predicted, radiologist-edited (`SSeg_predicted_wg_proc`) |
| Label (ISUP ≥ 2) | biopsy or prostatectomy; MRI-negative cases without histology included in development | biopsy within 180 days (locked) | targeted plus systematic biopsy, exam-level max ISUP |
| PSA | yes (40 missing) | yes (89 missing) | **no** |
| PSA density | provided (451 missing) | computed: PSA ÷ mask volume | provided (method unknown) |
| Radiologist score (context) | PI-RADS | UCLA suspicion score | per-lesion PI-RADS |
| Subgroup fields | centre | field strength, vendor, T2W 2D/3D, biopsy type, gap | coil, b-value, prior-cancer flag, race (exploratory only) |

## 3. Data-handling rules (unchanged project rules)

- No images, embeddings, weights, manifests or patient-level predictions are
  committed. Embeddings are stored locally on D:.
- No cloud processing or upload.
- No ground-truth lesion masks are used for patient-level detection. Slice
  selection uses gland masks only.
- The registry is updated in the same change as any download, role change or
  newly found overlap (AGENTS.md).

## 4. Known non-comparabilities (reported, not corrected)

- **Spectrum:**
  - PI-CAI includes MRI-negative men who were not biopsied.
  - UCLA and UCSF include only biopsied men.
  - UCSF probably includes only MRI-positive men, plus men with prior cancer.
- **Volume:** three different measurement methods. Rank-based use within each
  cohort only.
- **Vendor and b-value:**
  - PI-CAI: Siemens and Philips.
  - UCLA: mostly Siemens, calculated b1400.
  - UCSF: GE, b600 or b1350.
- **Reference standard:** PI-CAI development negatives are partly MRI-based;
  the external negatives are biopsy-based.
