# Architecture and implementation plan

Status: Phases 0–1 complete; Phase 2 (data pipeline) complete and awaiting review (2026-12-21). This document records design decisions
and their rationale. Update it whenever a significant decision changes.

## 1. Guiding principles

1. **Inspect, then act; never fabricate.** No claim about a paper, dataset,
   model capability or result is recorded without a verifiable source or an
   actual run.
2. **Patient-level everything.** The patient is the unit of splitting and of
   statistical resampling. Slices, sequences and reports of one patient are
   never treated as independent samples.
3. **Separate targets stay separate.** PI-RADS (radiologist assessment),
   histopathology (ISUP grade group) and clinical significance (a derived
   definition, e.g. ISUP ≥ 2) are distinct labels with distinct provenance.
4. **Capabilities stay separate.** Detection, segmentation, image–text
   similarity, classification and generative VQA are evaluated as different
   capabilities; a model is evaluated only on tasks it actually supports.
5. **Local-first, reproducible.** Every run writes its resolved config, seed,
   git commit and package versions to a run directory that is readable without
   any external service.

## 2. Repository structure

```
prostate-vlm/
├── configs/base.yaml              # inherited by all experiment configs
├── data/README.md                 # data root (git-ignored contents)
├── docs/                          # architecture, environment, licensing, Phase 1 review docs
│   └── evidence/                  # canonical JSON evidence + generated CSV
├── scripts/                       # inspect_environment.py, build_evidence_tables.py, make_splits.py,
│                                  # inspect_dataset.py, preprocess.py, download_prostate_mri_us_biopsy.py
├── src/prostate_vlm/
│   ├── utils/        config.py, paths.py, seed.py, log.py, environment.py
│   ├── experiments/  run.py (experiment IDs, run dirs, metrics/results)
│   ├── data/         Phase 2: io, sequences, contract, picai, pmub, inventory, preprocessing,
│   │                 validation, visualization, splitting, views, text, synthetic
│   ├── models/       Phase 3–4: registry.py, encoders/, clip/, vlm/, fusion/
│   ├── training/     Phase 4: trainer.py, losses.py, optimizer.py, checkpointing.py
│   ├── evaluation/   Phase 3: classification, retrieval, vqa, localization, segmentation,
│   │                 calibration, statistical_analysis
│   └── visualization/
├── tests/
└── .github/workflows/ci.yml
```

### Deviations from the originally proposed layout

| Change | Reason |
|---|---|
| `src/prostate_vlm/<pkg>` instead of `src/data`, `src/models`, ... | With `src/` on the path, top-level packages named `data`, `models`, `utils` collide with other libraries and with each other's imports. A single named package (standard *src layout*) gives unambiguous imports (`from prostate_vlm.data import ...`) and works when installed. |
| Modules created only when implemented | Per the working instructions, no empty placeholder files. `data/`, `models/`, `training/`, `evaluation/` and the notebooks are created in the phase that gives them real functionality and tests. |
| `data/*` and `outputs/*` subdirectories are not committed | Created at runtime from `ProjectPaths`; `data/` and `outputs/` are git-ignored except `data/README.md`. |
| `utils/log.py` (not `logging.py`) | Avoids a module name identical to the standard library's. |
| Test files are named by component | `test_config.py`, `test_utils.py`, `test_experiments.py`, `test_repo_hygiene.py` now; `test_data.py`, `test_splits.py`, `test_metrics.py`, ... arrive with their phases. |
| Added `.env.example`, `tests/test_repo_hygiene.py` | Paths/credentials via environment; automated check that imaging formats, weights, splits and secrets are git-ignored. |
| `docs/LICENSING.md` added | Separate licensing for code, dependencies, weights, datasets, checkpoints and educational resources (§6). |

## 3. Phase 0 decisions (made, reversible)

| Decision | Choice | Rationale |
|---|---|---|
| Environment manager | `uv` venv in `.venv`, Python 3.12 | `uv` was already installed; isolated from the system interpreters (one of which has a CPU-only PyTorch). CI also tests 3.11. |
| Dependency policy | Small core (`numpy`, `pyyaml`, `psutil`); heavy stacks as extras `imaging`, `ml`, `tracking`, `viz` | Phase 0 needs no deep-learning stack; avoids multi-GB installs before they are needed. `requirements.txt` pins core+dev. |
| Configuration | Own ~150-line loader: YAML + `_base_` inheritance + dotted overrides + `${env:VAR,default}` | Covers what is needed without Hydra/OmegaConf. Includes a fix for PyYAML parsing `1e-4` as a string (YAML 1.1), caught by tests. Replaceable later if requirements grow. |
| Experiment tracking | File-based run directory is the source of truth; TensorBoard/MLflow (local file store) as optional mirrors | Results stay readable offline and are trivially exported to CSV/JSON. Cloud trackers (W&B) are **off by default** because they upload metadata and potentially images to a third party. |
| Experiment ID | `<UTC timestamp>_<name>_<12-char config hash>` | Unique per run; runs of identical configs group by hash. |
| Seeding | `seed_everything` (Python, NumPy, PyTorch, optional deterministic mode) + `seed_worker` | Determinism where feasible; documented that GPU bitwise reproducibility is not guaranteed. |
| Privacy of generated docs | `ENVIRONMENT.md` records no hostname, username or absolute paths | It is committed to a (possibly public) repository. |

## 4. Planned technical design (to be confirmed per phase)

These are working plans, not results. Phase 1 findings that changed or
confirmed them (see [PHASE_1_SUMMARY.md](PHASE_1_SUMMARY.md) and
[EXPERIMENTAL_DESIGN.md](EXPERIMENTAL_DESIGN.md)):

- **Datasets:** develop on PI-CAI public (patient-level splits; 1,476
  patients / 1,500 exams); external test on Prostate-MRI-US-Biopsy; **exclude
  PROSTATEx** (contained in PI-CAI). Readers must support MHA (PI-CAI), DICOM +
  STL/XLSX (TCIA) and NIfTI.
- **No DCE** in PI-CAI → the default pipeline is biparametric (T2W, high-b DWI,
  ADC); DCE support stays optional.
- **Track B is B1-first** (annotation-derived descriptions, never called
  reports) with explicit label-leakage controls (target-free text variant,
  patient-disjoint pretraining pool, shuffled-text control). The same code must
  accept authentic reports (B2) unchanged.
- **Comparators required by the literature:** image-only SSL and supervised
  pretraining with the same labels (is language needed?), same-backbone
  medical/general VLM pairs, PI-CAI evaluation conventions (exam-level AUROC,
  lesion-level AP).
- **Encoders with pretraining overlap** (e.g. Triad, ProFound, ProViCNet) are
  flagged when evaluated on datasets they may have seen.

- **Data (Phase 2).** SimpleITK as the primary reader (DICOM series, MHA,
  NIfTI, NRRD); pydicom for header metadata; MONAI/TorchIO transforms for
  training-time augmentation. Volumes are kept in physical space (spacing,
  origin, direction preserved) and resampled to a configurable common grid;
  DWI/ADC are registered/resampled to T2W space. Sequence identification from
  dataset conventions first, DICOM headers second; ambiguous series are flagged,
  not guessed. Missing sequences are represented explicitly (mask), never
  imputed silently. Splits are generated at patient level (stratified where
  labels allow) and written as versioned files with a hash check; validation
  asserts zero patient/study overlap and detects duplicate images by content hash.
- **Evaluation (Phase 3).** One model interface exposing capability flags
  (`embed_image`, `embed_text`, `classify`, `generate`, `localize`). Metrics
  computed at an explicitly declared unit of analysis (patient, lesion, slice)
  with patient-level bootstrap CIs and paired comparisons on identical splits.
  VQA uses structured ground truth; LLM-as-judge is at most a secondary signal.
- **Prostate CLIP (Phase 4).** Dual encoder; image encoder candidates: 2D
  slice-based (ViT/CNN, sequences as channels or per-sequence encoders with
  fusion) vs 3D CNN/ViT; text encoder candidates: biomedical BERT variants vs
  CLIP text towers. Symmetric InfoNCE with learnable temperature; patient-aware
  batching (one sample per patient per batch) to avoid false negatives from the
  same patient. A controlled synthetic-pair test verifies the loss decreases;
  synthetic data is never presented as clinical validation.

### Phase 2 decisions (implemented 2026-12-21)

| Decision | Choice | Rationale / evidence |
|---|---|---|
| Package layout | Flat modules in `prostate_vlm.data` instead of `loaders/` and `preprocessing/` sub-packages | One module per concern was enough; easier for students to navigate |
| Data contract | `ExamRecord` JSONL per dataset ([DATA_CONTRACT.md](DATA_CONTRACT.md)) | Adapters isolate dataset quirks; status fields make missing ≠ negative explicit |
| Readers | SimpleITK (MHA, NIfTI, DICOM series); pydicom for headers; highdicom for DICOM-SEG | DICOM-SEG is converted through physical space; source-frame indexing is refused by highdicom for these files |
| Sequence ID | Filename convention → `ImageType` → description text → b-value; ambiguous = `UNKNOWN` | ([DATA_CONTRACT.md](DATA_CONTRACT.md) §3) |
| Grid equality | Physical corner displacement < 0.1 × voxel, not exact header equality | NIfTI quaternion rounding gave direction differences of ~4e-4 (< 0.1 mm) |
| Alignment | Physical-space resampling plus a translation-only MI *screen*, reported and not applied | Measured noise floor 2–3 mm ([PREPROCESSING.md](PREPROCESSING.md) §2.1) |
| Default grid | 0.5 × 0.5 × 3.0 mm, 256 × 256 × 24 crop centred on the anatomical gland mask | PI-CAI native T2W; crop never uses lesion masks |
| Splits | 10 stratified patient folds; 60/10/30; earliest exam per patient in val/test | [EXPERIMENTAL_DESIGN.md](EXPERIMENTAL_DESIGN.md) §1.1 |
| External set storage | IDC MR + SEG only (13.1 GB measured, of 80 GB), moved to short paths with a UID index | Windows 260-character path limit broke GDCM |
| Evaluation settings | `views.py` raises `LeakageError` if lesion masks select inputs for patient-level detection or VQA | Oracle-assisted lesion characterization is labelled as such |

## 5. Key risks

1. **Paired MRI–report data.** Phase 1 confirmed: no public prostate MRI
   dataset provides authentic reports at useful scale (only ~54 subjects in
   TCIA PROSTATE-DIAGNOSIS, content not yet inspected). See
   [PAIRED_DATA_ASSESSMENT.md](PAIRED_DATA_ASSESSMENT.md). Track B2/B3 require an
   institutional partner.
2. **Shared GPU.** Free VRAM varied between ~0.4 and 21.5 GiB on the same day
   because Ollama loads models on demand. Never stopped automatically; ask first.
   PyTorch pinned `<2.16` (MONAI 1.6.2 incompatible with 2.16); CUDA 13.2 wheels.
3. **Model availability/licensing.** Several medical VLMs are gated (licence
   acceptance) or have restrictive terms; each must be verified before use.
4. **3D compute.** Volumetric mpMRI encoders at useful resolution may exceed a
   single 24 GiB GPU; 2D/2.5D baselines come first, 3D where feasible.

## 6. Decisions (resolved 2026-12-21)

1. **Paired image–text data for Track B:** option (c), split into
   **B1** (text generated from verified dataset annotations — never described as
   radiology reports; retrieval on it is not evidence of report understanding),
   **B2** (authentic de-identified reports, when data and approvals exist) and
   **B3** (B1 pretraining followed by B2 fine-tuning). Phase 1 investigates what
   paired data actually exists before any conclusion.
2. **Compute:** CUDA PyTorch and deep-learning dependencies may be installed into
   the project `.venv` only. Other GPU users (e.g. Ollama) are never stopped
   automatically; permission is requested. No paid cloud resources without
   explicit approval. Start small; use mixed precision, gradient accumulation and
   frozen encoders where appropriate.
3. **License and visibility:** Apache-2.0 for original code (`LICENSE`); separate
   terms for dependencies, weights, datasets, checkpoints and educational
   resources in [LICENSING.md](LICENSING.md). The GitHub repository is
   **public** (verified 2026-12-21); visibility is not changed without approval.
   Commits are authorized; pushes require explicit authorization.

## 7. Implementation plan

| Phase | Deliverables | Acceptance |
|---|---|---|
| 0 ✅ | Package skeleton, config/paths/seed/logging/env inspection, experiment runs, hygiene tests, CI | Imports and tests pass; env documented; nothing sensitive tracked |
| 1 ✅ | `LITERATURE_REVIEW.md`, `MODEL_COMPARISON.md`, `DATASETS.md`, `RESEARCH_GAPS.md`, `RESEARCH_QUESTIONS.md` (RQ1–RQ7 with variables, baselines, confounders) | Every entry has DOI/PubMed/arXiv/repo source; access conditions per dataset |
| 2 ✅ | `data/` package: loaders, preprocessing, sequence ID, patient-level splitting, validation, dataset report; `inspect_dataset.py`, `preprocess.py` | Small dataset loads; image–annotation matching verified; leakage checks pass ([PHASE_2_SUMMARY.md](PHASE_2_SUMMARY.md)) |
| 3 | Model interface + registry, first baseline(s), metrics + bootstrap, `evaluate_models.py` | ≥1 baseline end-to-end, reproducible, only on supported tasks |
| 4 | Encoders, projection heads, InfoNCE, trainer, checkpointing, retrieval eval | Forward pass; loss decreases on synthetic pairs; checkpoint round-trip |
| 5 | Baseline/sequence/encoder comparisons, ablations, external validation, figures | Consistent splits, CIs reported, negative results retained |
