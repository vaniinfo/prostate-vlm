# Prostate-VLM

A research framework for evaluating and developing vision-language models (VLMs)
on prostate MRI (mpMRI: T2W, DWI, ADC, DCE).

> **Research and educational use only.** Nothing in this repository is a medical
> device or produces clinical diagnoses. Model outputs must not be used for
> patient care.

## The prostate MRI clinical workflow (start here)

The project is organised around the steps a clinical team actually follows. AI
can help (or fail) at each step, so every research question below is tied to a
stage.

```mermaid
flowchart LR
    S1["1 · Clinical risk<br/>PSA, DRE, history"] --> S2["2 · MRI acquisition<br/>and quality"]
    S2 --> S3["3 · Anatomy<br/>zones, gland"]
    S3 --> S4["4 · Measurements<br/>volume, PSA density"]
    S4 --> S5["5 · Lesion detection<br/>and characterization"]
    S5 --> S6["6 · PI-RADS<br/>assessment"]
    S6 --> S7["7 · Report and<br/>verification"]
    S7 --> S8["8 · Decision, biopsy,<br/>pathology, follow-up"]
    S8 -. "pathology feedback" .-> S2
```
*Original diagram (not a medical image).*

| | Published example (CC BY 4.0, [credits](docs/assets/prostate-mri/IMAGE_CREDITS.md)) |
|---|---|
| **Stage 2: the MRI sequences.** T2W shows anatomy; cancer is bright on high-b DWI and dark on the ADC map. In the source study, an AI method **missed** this outlined lesion. | <img src="docs/assets/prostate-mri/mri_sequences.png" alt="Four axial prostate MRI images of one slice: T2, DWI, ADC and DCE, with a lesion outlined in yellow on T2." width="480"> |
| **Stage 5: PI-RADS 1–5 in the peripheral zone.** Suspicion rises from row 1 to row 5. | <img src="docs/assets/prostate-mri/lesion_examples.png" alt="Table of MRI images for PI-RADS categories 1 to 5 with DWI, ADC and T2 columns; arrows mark lesions." width="260"> |

| Stage | What the clinical team does | Our work so far | Research ideas |
|---|---|---|---|
| 1 Clinical risk | PSA, DRE, history; decide who needs MRI | Gland-volume baseline (external AUROC 0.613) | S05, R04 |
| 2 Acquisition and quality | Choose mpMRI/bpMRI; check quality (PI-QUAL) | Sequence QA; HBV vs full bpMRI | S02, R03 |
| 3 Anatomy | Gland, zones, sector map | Gland-mask crops; mask-source check | S02, R04 |
| 4 Measurements | Volume, PSA density, lesion size | Volume comparability (D-24.23) | R04, S05 |
| 5 Lesions | Find and describe suspicious areas | CNN classifier: PI-CAI test 0.713, **UCLA external 0.579**; CLIP encoders | S01, S02, S05, R01 |
| 6 PI-RADS | 1–5 suspicion category | Operating points did not transfer externally | R03, S06 |
| 7 Report | Structured report, MDT review | Annotation-derived text only (no real reports) | S03, S04, R05 |
| 8 Decision and pathology | Biopsy, grade groups, surveillance | Reference-standard rules (csPCa = GG ≥ 2) | S06, R02 |

**Read more:**
- [Prostate MRI clinical workflow](docs/PROSTATE_MRI_CLINICAL_WORKFLOW.md):
  every stage explained for students and clinicians, checked against PI-RADS
  v2.1, EAU 2026 and AUA/SUO.
- [Research portfolio](docs/RESEARCH_PORTFOLIO.md): candidate review papers
  (R01–R05) and studies (S01–S06). **These are proposals; none is approved
  yet.**

## Research tracks

- **Track A – Benchmark existing models** (CNN baselines, general and medical
  image encoders, VLMs) on prostate MRI. Each task is evaluated only for
  models that actually support it.
- **Track B – Prostate-specific CLIP-like model:** a dual encoder (MRI encoder
  + clinical text encoder) trained with a contrastive objective. It is a
  representation model, not a chatbot. Under review (Option B); **Phase 4 is
  not authorized.**

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for design decisions.

## Status

**Current:** Phase 3, checkpoint 5 (external validation) and the dataset
registry/workflow documentation, **waiting for review**. See
[STATUS.md](STATUS.md), [HANDOFF.md](HANDOFF.md) and
[DECISIONS.md](DECISIONS.md).

| Phase | Scope | Status |
|---|---|---|
| 0 | Repository, environment, config/seed/experiment infrastructure, tests | Done |
| 1 | Literature review, model and dataset survey | Done, reviewed ([summary](docs/PHASE_1_SUMMARY.md)) |
| 2 | Data pipeline (loaders, preprocessing, patient-level splits, QC) | Done, reviewed ([summary](docs/PHASE_2_SUMMARY.md)) |
| 3 | Baseline benchmarking (Track A) | CNN baselines locked; PI-CAI research test evaluated; **external evaluation on UCLA done once** (HBV AUROC 0.579 [0.542, 0.613]; [checkpoint 5 report](docs/checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md)); CLIP benchmark done; MedSigLIP/MedGemma blocked on access ([summary](docs/PHASE_3_SUMMARY.md)) |
| 4 | Prostate CLIP implementation (Track B) | Not started; **not authorized** ([review](docs/TRACK_B_FEASIBILITY_REVIEW.md)) |
| 5 | Experiments and analysis | Not started |

Every model trained or evaluated is listed in the
[experiment registry](docs/EXPERIMENT_REGISTRY.md).

## Datasets and data governance

| Document | What it gives you |
|---|---|
| [Dataset registry](docs/DATASET_REGISTRY.md) ([CSV](docs/DATASET_REGISTRY.csv)) | **Authoritative** list of 27 prostate MRI dataset records: access, licence, overlap, role, local status |
| [Dataset comparability](docs/DATASET_COMPARABILITY.md) | Why PI-CAI, UCLA and UCSF are *not* directly comparable |
| [UCSF feasibility](docs/UCSF_DATASET_FEASIBILITY.md) | UCSF ProstateMR, a candidate cohort that **has not been opened** |
| [Utilization strategy](docs/DATASET_UTILIZATION_STRATEGY.md) | Proposed use of each dataset (for review) |
| [Data preparation](docs/PREPROCESSING.md), [Phase 2 measurements](docs/DATASETS_PHASE2.md), [data contract](docs/DATA_CONTRACT.md) | How our downloaded data are processed and checked |
| [Evaluation protocol](docs/EVALUATION_PROTOCOL.md), [external evaluation protocol](docs/EXTERNAL_EVALUATION_PROTOCOL.md) | The rules for every test-set look |
| [Research limitations](docs/RESEARCH_LIMITATIONS.md) | What our results can and cannot show |
| [Licensing](docs/LICENSING.md) | Third-party licences for data and models |

**Rules:**
- **Downloaded locally** (git-ignored): PI-CAI public and the MR part of
  Prostate-MRI-US-Biopsy (UCLA). Nothing else.
- **Never committed:** patient data, restricted images, model weights,
  patient-level predictions or credentials. This is enforced by
  `.gitignore` and `tests/test_repo_hygiene.py`.
- Datasets are obtained only through official channels, under their own
  licences.
- Patient images and clinical text are never sent to external APIs or cloud
  services without verified permission.
- External test data are never used for development.

## New students: start here

The **[student onboarding program](docs/onboarding/README.md)** takes a new
contributor (written for high-school students) from no background to a first
reviewed contribution. It covers medical imaging, prostate MRI, Python/PyTorch, machine learning,
CLIP and contrastive learning, datasets, metrics, and this codebase. It includes
hands-on exercises on synthetic data and knowledge checks.

1. [Student onboarding guide](docs/onboarding/STUDENT_ONBOARDING_GUIDE.md): what the project is and why.
2. [Your first 30 days](docs/onboarding/FIRST_30_DAYS.md): week-by-week plan.
3. [Learning roadmap](docs/onboarding/LEARNING_ROADMAP.md) and [contribution guide](docs/onboarding/CONTRIBUTION_GUIDE.md).

## Setup

Requires Python ≥ 3.11. Uses [uv](https://docs.astral.sh/uv/) (plain `pip` also works).

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv -e ".[dev]"      # core + tests (small)
cp .env.example .env                             # then edit paths
```

Heavier extras are installed only when a phase needs them:

```bash
# PyTorch first, from the index matching your CUDA driver (see pytorch.org), e.g.
#   uv pip install --python .venv torch torchvision --index-url https://download.pytorch.org/whl/<cuXXX>
uv pip install --python .venv -e ".[imaging]"    # SimpleITK, pydicom, highdicom, scipy, pandas, ...
uv pip install --python .venv -e ".[download]"   # idc-index (Prostate-MRI-US-Biopsy download)
uv pip install --python .venv -e ".[ml]"         # MONAI, TorchIO, transformers, open_clip, ...
uv pip install --python .venv -e ".[tracking]"   # TensorBoard, MLflow (local)
```

## Usage

```bash
.venv/Scripts/python scripts/inspect_environment.py   # writes docs/ENVIRONMENT.md
.venv/Scripts/python -m pytest                          # run tests
```

Data pipeline (Phase 2; see [docs/PREPROCESSING.md](docs/PREPROCESSING.md)):

```bash
python scripts/download_prostate_mri_us_biopsy.py                   # dry run; --download to fetch
python scripts/inspect_dataset.py --dataset picai --subset 40      # records, QA, figures, report (tag "subset")
python scripts/inspect_dataset.py --dataset picai                 # all exams (tag "full")
python scripts/inspect_dataset.py --dataset prostate_mri_us_biopsy # all exams (tag "full")
python scripts/make_splits.py                                       # split manifests + external test + leakage checks
python scripts/check_cross_dataset_duplicates.py picai:full prostate_mri_us_biopsy:full
python scripts/preprocess.py --records <data_root>/interim/picai/full/exams.jsonl
```

Measured results: [docs/PHASE_2_SUMMARY.md](docs/PHASE_2_SUMMARY.md).

(On Linux/macOS use `.venv/bin/python`.)

Configs are YAML with `_base_` inheritance, `a.b=value` overrides, and
`${env:VAR,default}` interpolation (`src/prostate_vlm/utils/config.py`). Every
experiment writes a self-contained run directory under `outputs/runs/<experiment_id>/`
(`src/prostate_vlm/experiments/run.py`).

## Repository layout

```
configs/            YAML configs (base.yaml; data/model/training/eval configs per phase)
data/               git-ignored data root (see data/README.md)
docs/               architecture, environment, literature, datasets, experiments
  onboarding/       student onboarding program (modules, exercises, knowledge checks)
scripts/            command-line entry points
src/prostate_vlm/   the Python package
  data/             readers, sequence ID, data contract, dataset adapters, preprocessing,
                    QA, splits, model-input views, annotation-derived text
  utils/            config, paths, seeding, logging, environment inspection
  experiments/      experiment IDs, run directories, metrics/results export
tests/              pytest suite
outputs/            git-ignored checkpoints, logs, figures, results
```

## License

Original source code: [Apache-2.0](LICENSE). Third-party dependencies,
pretrained models, datasets and generated checkpoints carry their **own**
terms, which are tracked separately in [docs/LICENSING.md](docs/LICENSING.md).
The Apache-2.0 license of this code does not relicense any of them.
