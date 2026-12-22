# Prostate-VLM

A research framework for evaluating and developing vision-language models (VLMs)
on prostate MRI (mpMRI: T2W, DWI, ADC, DCE).

> **Research and educational use only.** Nothing in this repository is a medical
> device or produces clinical diagnoses. Model outputs must not be used for
> patient care.

## Research tracks

- **Track A – Benchmark existing VLMs** (general and medical) on prostate MRI:
  classification, image–text retrieval, VQA, and localization, each evaluated
  only for models that actually support the task.
- **Track B – Prostate-specific CLIP-like model**: a dual-encoder (MRI encoder +
  clinical text encoder) trained with a symmetric InfoNCE objective, for
  retrieval, zero-shot classification, and as a pretrained backbone. It is a
  contrastive representation model, not a generative chatbot.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for design decisions and the
phased implementation plan.

## Status

| Phase | Scope | Status |
|---|---|---|
| 0 | Repository, environment, config/seed/experiment infrastructure, tests | Done |
| 1 | Literature review, model and dataset survey | Done, reviewed ([summary](docs/PHASE_1_SUMMARY.md)) |
| 2 | Data pipeline (loaders, preprocessing, patient-level splits, QC) | Done, reviewed ([summary](docs/PHASE_2_SUMMARY.md)) |
| 3 | Baseline benchmarking (Track A) | In progress: evaluation framework, CNN baseline, CLIP benchmark ([summary](docs/PHASE_3_SUMMARY.md), [plan](docs/PHASE_3_EXPERIMENT_PLAN.md)) |
| 4 | Prostate CLIP implementation (Track B) | Not started; under feasibility review ([review](docs/TRACK_B_FEASIBILITY_REVIEW.md)) |
| 5 | Experiments and analysis | Not started |

Datasets downloaded (git-ignored, outside the repository's history): PI-CAI public and the
MR part of Prostate-MRI-US-Biopsy. Models trained or evaluated so far (PI-CAI development
data only; no external evaluation yet) are listed in
[docs/EXPERIMENT_REGISTRY.md](docs/EXPERIMENT_REGISTRY.md).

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

## Data governance

No patient data, restricted images, model weights, or credentials are committed
(enforced by `.gitignore` and `tests/test_repo_hygiene.py`). Datasets must be
obtained through their official channels under their own licenses. Patient
images or clinical text are never sent to external APIs without verified
data-handling permission.

## License

Original source code: [Apache-2.0](LICENSE). Third-party dependencies,
pretrained models, datasets and generated checkpoints carry their **own**
terms, which are tracked separately in [docs/LICENSING.md](docs/LICENSING.md).
The Apache-2.0 license of this code does not relicense any of them.
