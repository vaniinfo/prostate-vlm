# Module 12 — Project Architecture: A Guided Tour of the Repository

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| Stage 7 — Project-specific training | 3 hours | [Module 4](MODULE_04_PYTHON_AND_PYTORCH.md) (Python, imports, classes); helpful: Git sections of [Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md) | In-module scavenger hunt (§9); any exercise in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md) recorded with an `ExperimentRun` |

> **Last verified against repository state: 2026-12-21 (branch `phase-3-checkpoint` at commit
> `9db496e`, Phase 3 checkpoint 2).** The first version of this page described the Phase 0
> foundation only (`main` at `19781b7`). The tree, the status table and the planned-components
> list now include the Phase 2 data pipeline and the Phase 3 evaluation, model and training code.
> This module describes **only what exists in the repository at that date**. Anything designed
> but not yet written is labelled **[Planned]**. If this page and the code disagree, the code
> wins — please fix this page in a pull request (see
> [How to keep this module current](#how-to-keep-this-module-current)).

---

## 1. What are we learning?

How the Prostate-VLM code base is organised, what each existing piece does, how the pieces
connect, and which pieces are still to be built. By the end you should be able to:

- Navigate the repository and say what lives in each folder.
- Load a configuration file, resolve project paths, seed random number generators and create an
  experiment run directory, using the project's own code.
- Separate what is **implemented** from what is still **planned**:
  - implemented: the Phase 0 foundation, the Phase 2 data pipeline, and the Phase 3 evaluation
    package, CNN baseline, CLIP adapters and cross-validation;
  - planned: the model registry, contrastive (CLIP-style) training and the rest of Phase 4.
- Find the right file to read before you change something.

## 2. Why does it matter to Prostate-VLM?

**Intuition:** A research code base is like a laboratory. Before you run an experiment you need
to know where the instruments are, which ones are calibrated, and where the lab notebook is kept.

**Technical definition:** *Software architecture* is the set of components of a system, their
responsibilities, and the interfaces (functions, classes, files) through which they communicate.

**In Prostate-VLM:** Both research tracks will be built on the same small foundation. Track A
evaluates existing medical vision-language models (VLMs). Track B builds a prostate-specific
CLIP-like model. The foundation provides one way to read configuration, one way to find data and
output folders, one way to seed randomness, and one way to record every experiment. When everyone
uses these shared pieces, results from different students can be compared and reproduced. When
someone bypasses them, their results cannot be trusted or repeated. Examples of bypassing:
hardcoding `C:/Users/me/data`, or printing results to the screen only.

## 3. Prerequisite knowledge

| You should know | Where to learn it |
|---|---|
| Python modules, `import`, functions, classes, `dataclass` basics | [Module 4](MODULE_04_PYTHON_AND_PYTORCH.md), [Python tutorial](https://docs.python.org/3/tutorial/) |
| File paths; relative vs absolute paths | [Module 4](MODULE_04_PYTHON_AND_PYTORCH.md) |
| What YAML and JSON look like (key–value text files) | Briefly below; in depth in [Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md) |
| How to activate the project environment and run `pytest` | [CONTRIBUTION_GUIDE.md](CONTRIBUTION_GUIDE.md) |

You do **not** need deep learning for most of this module. The foundation (section 5.2) is
infrastructure. The data, evaluation, model and training packages are shown here only as a map.
Modules [9](MODULE_09_MEDICAL_IMAGE_DATASETS.md), [14](MODULE_14_BASELINES_AND_EVALUATION.md) and
[15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md) explain them in depth.

## 4. Conceptual explanation

### 4.1 The project in phases

From the root [README.md](../../README.md) and [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md):

| Phase | Scope | Status (2026-12-21) |
|---|---|---|
| 0 | Repository, environment, config/seed/experiment infrastructure, tests | **Done** |
| 1 | Literature review, model and dataset survey | **Done** ([PHASE_1_SUMMARY.md](../PHASE_1_SUMMARY.md)) |
| 2 | Data pipeline (loaders, preprocessing, patient-level splits, quality control) | **Done** ([PHASE_2_SUMMARY.md](../PHASE_2_SUMMARY.md)) |
| 3 | Evaluation framework and baseline benchmarking | **In progress** (checkpoint 2; [PHASE_3_SUMMARY.md](../PHASE_3_SUMMARY.md)) |
| 4 | Prostate CLIP / contrastive training (Track B) | Not started (needs the project lead's review first) |
| 5 | Experiments and analysis | Not started |

The foundation came first, so that every later experiment was reproducible from day one. The
data pipeline and the evaluation code were then built on top of it. Datasets themselves are
**never** in the repository: each person downloads them into the git-ignored data root, and only
code, configs, documentation and aggregate results are committed.

> **Simplification alert:** "Done" means the Phase 0 acceptance criteria in
> [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md) §7 are met (imports and tests pass,
> environment documented, nothing sensitive tracked). Infrastructure code will still evolve as
> later phases discover new needs.

### 4.2 Four ideas that shape the code

1. **Nothing is hardcoded.** Paths come from configuration and environment variables, so the same
   code runs on a laptop, a lab workstation or a cloud GPU.
2. **Configuration is data.** Every experiment setting (seed and paths today; learning rate and
   model name later) lives in a YAML file, not inside the Python code.
3. **Every run leaves a complete record.** An experiment writes its resolved configuration, seed,
   Git commit, package versions, metrics and results into its own folder.
4. **Patient data never enters Git.** The repository is **public**. `.gitignore` blocks medical
   image formats, arrays, weights and secrets, and an automated test checks this.

[docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md) §1 lists the full guiding principles. Two are
worth memorising now: *"Patient-level everything"* (the patient, not the slice, is the unit of
splitting and statistics) and *"Separate targets stay separate"* (PI-RADS, ISUP grade and clinical
significance are different labels with different origins).

## 5. Technical explanation

### 5.1 What exists: the directory tree

Here are the repository contents on 2026-12-21 (commit `9db496e`). Caches, the virtual
environment (`.venv/`), build metadata (`*.egg-info/`) and the contents of this onboarding folder
are excluded. To keep the tree readable, `docs/` and `scripts/` are summarised: open the folders
to see every file.

```text
prostate-vlm/
├── .env.example                 template for local environment variables (copy to .env)
├── .github/workflows/ci.yml     continuous integration: lint + tests on Python 3.11 and 3.12
├── .gitignore                   blocks data, images, weights, secrets from Git
├── LICENSE                      Apache-2.0 (original project code only)
├── README.md                    project overview, status table, setup commands
├── pyproject.toml               package definition, dependencies, extras, ruff/pytest settings
├── requirements.txt             pinned (locked) versions of core + dev dependencies
├── configs/
│   ├── base.yaml                base configuration inherited by all experiment configs
│   ├── baseline_cnn3d.yaml      E1: supervised 3D CNN (Phase 3)
│   ├── cv_cnn3d.yaml            E1 under protocol v2: 5-fold cross-validation
│   ├── clip_benchmark.yaml      frozen settings of the CLIP zero-shot / linear-probe benchmark
│   └── locks/                   write-once external-evaluation locks
├── data/
│   └── README.md                data-root rules; everything else in data/ is git-ignored
├── docs/
│   ├── ARCHITECTURE.md          design decisions and the phased implementation plan
│   ├── PHASE_1_SUMMARY.md ...   one summary per phase (1, 2, 3)
│   ├── DATASETS*.md, PREPROCESSING.md, DATA_CONTRACT.md       data documentation (Phase 2)
│   ├── EVALUATION_PROTOCOL.md, EXPERIMENT_REGISTRY.md, ...    evaluation and results (Phase 3)
│   ├── evidence/                machine-readable evidence tables (Phase 1)
│   └── onboarding/              this curriculum
├── outputs/                     git-ignored run outputs, reports and figures
├── scripts/                     command-line entry points, e.g.
│   ├── inspect_environment.py   writes docs/ENVIRONMENT.md
│   ├── preprocess.py, make_splits.py, ...          data pipeline (Phase 2)
│   ├── make_eval_cohorts.py, make_cv_folds.py      evaluation cohorts and CV folds (Phase 3)
│   ├── train_cnn_baseline.py, train_cnn_cv.py      E1 training (Phase 3)
│   └── run_clip_benchmark.py, reference_analyses.py, ...   benchmarks and reference analyses
├── src/prostate_vlm/            the Python package
│   ├── __init__.py              package docstring + __version__
│   ├── data/                    Phase 2: reading, inventory, sequences, data contract,
│   │                            preprocessing, QA, patient-level splits, views, annotation text
│   ├── evaluation/              Phase 3: metrics.py (AUROC, CIs, DeLong...), cohorts.py
│   │                            (cohorts, external lock), probes.py (linear probe, zero-shot,
│   │                            retrieval), vqa.py (VQA scoring), lesion.py (lesion-level metrics)
│   ├── experiments/
│   │   ├── __init__.py          exports ExperimentRun, make_experiment_id
│   │   └── run.py               experiment IDs, run directories, metrics and results
│   ├── models/                  Phase 3: cnn3d.py (E1 3D ResNet-18),
│   │                            clip_adapters.py (frozen OpenCLIP / BiomedCLIP)
│   ├── training/                Phase 3: baseline.py (E1 training loop), cv.py (folds,
│   │                            epoch selection, threshold transfer), data.py (cache, augmentation)
│   └── utils/
│       ├── config.py            YAML loading: _base_ inheritance, overrides, ${env:...}
│       ├── environment.py       hardware/software inspection
│       ├── log.py               logging setup
│       ├── paths.py             project root and data/output directory layout
│       └── seed.py              seeding Python, NumPy and PyTorch
└── tests/
    ├── conftest.py              shared pytest fixture (repo_root)
    ├── test_config.py, test_experiments.py, test_utils.py      foundation (Phase 0)
    ├── test_repo_hygiene.py     checks that patient data/weights/secrets are git-ignored
    ├── test_evidence.py         evidence tables (Phase 1)
    ├── test_data.py             data pipeline (Phase 2)
    └── test_evaluation.py, test_training.py, test_cv.py        evaluation and training (Phase 3)
```

Notice what is **not** there yet:

- no model **registry** (one interface for every model);
- no contrastive (InfoNCE) **training** code;
- no `visualization/` sub-package (plotting helpers live in `data/visualization.py`);
- no notebooks.

Also notice that the top-level `data/` folder is the *data root* (where datasets are stored,
git-ignored). It is **not** the same as the `src/prostate_vlm/data/` package, which is code.

> **Why `src/prostate_vlm/` and not `src/utils/`?** [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md)
> §2 explains it. Generic top-level names like `data` or `utils` collide with other libraries,
> while one named package gives unambiguous imports:
> `from prostate_vlm.utils.config import load_config`.

### 5.2 Component by component [Implemented]

#### Configuration — [`src/prostate_vlm/utils/config.py`](../../src/prostate_vlm/utils/config.py)

| Name | What it does |
|---|---|
| `load_config(path, overrides=None)` | Reads a YAML file, merges its `_base_` parents, applies overrides, then resolves `${env:NAME,default}` |
| `apply_overrides(config, overrides)` | Applies strings like `"training.lr=3e-4"`; values are parsed as YAML so numbers stay numbers |
| `deep_merge(base, override)` | Recursively merges two nested dictionaries (the child's values win) |
| `interpolate_env(node)` | Replaces `${env:NAME}` / `${env:NAME,default}` with environment-variable values |
| `save_config(config, path)` | Writes a resolved config back to YAML |
| `config_hash(config, length=12)` | Deterministic short hash of a config, independent of key order |
| `ConfigError` | Raised for missing files, circular `_base_` chains, bad overrides, missing env vars |

The base configuration, [`configs/base.yaml`](../../configs/base.yaml):

```yaml
seed: 42
deterministic: false

paths:
  data_root: ${env:PROSTATE_VLM_DATA_ROOT,data}
  output_root: ${env:PROSTATE_VLM_OUTPUT_ROOT,outputs}

logging:
  level: INFO

# Hardware: "auto" picks CUDA if available, else MPS, else CPU. Never assume a GPU.
device: auto
```

`${env:PROSTATE_VLM_DATA_ROOT,data}` means: use the environment variable
`PROSTATE_VLM_DATA_ROOT` if it is set, otherwise use `data`. Module 13 covers configs in depth.

> **Simplification alert:** the `device: auto` comment describes intended behaviour, but no code
> in the package reads the `device` setting. The Phase 3 training code chooses the device itself:
> `torch.device("cuda" if torch.cuda.is_available() else "cpu")` in `training/baseline.py`. So it
> uses the GPU whenever PyTorch can see one, and changing `device:` in a config has no effect.

#### Paths — [`src/prostate_vlm/utils/paths.py`](../../src/prostate_vlm/utils/paths.py)

| Name | What it does |
|---|---|
| `project_root()` | Finds the repository root: the `PROSTATE_VLM_ROOT` env var if set, else the nearest parent folder containing `pyproject.toml` |
| `resolve_path(path, root=None)` | Turns a relative path into an absolute one, relative to the project root |
| `ProjectPaths` | Frozen dataclass with `root`, `data_root`, `output_root` and properties for standard sub-folders |
| `ProjectPaths.from_config(config)` | Builds a `ProjectPaths` from the `paths:` section of a config |

Standard sub-folders (properties of `ProjectPaths`):

| Under `data_root` | Under `output_root` |
|---|---|
| `raw`, `interim`, `processed`, `annotations`, `splits` | `checkpoints`, `logs`, `figures`, `results`, `runs` |

[data/README.md](../../data/README.md) says what belongs in each data sub-folder. For example,
`raw/<dataset>/` holds data exactly as obtained from the source and must never be modified, and
`splits/` holds versioned patient-level split files.

#### Seeding — [`src/prostate_vlm/utils/seed.py`](../../src/prostate_vlm/utils/seed.py)

| Name | What it does |
|---|---|
| `seed_everything(seed, deterministic=False)` | Seeds Python `random`, NumPy and PyTorch (if installed). `deterministic=True` additionally asks PyTorch for deterministic algorithms |
| `seed_worker(worker_id)` | Passed as `worker_init_fn` to a PyTorch `DataLoader` so each data-loading worker is seeded reproducibly |

#### Logging — [`src/prostate_vlm/utils/log.py`](../../src/prostate_vlm/utils/log.py)

`setup_logging(level=logging.INFO, log_file=None)` configures Python's logging to print to the
console and, optionally, to a file. Calling it again does not duplicate output. Its docstring
contains a rule every student must follow: **never log patient identifiers**.

#### Environment inspection — [`src/prostate_vlm/utils/environment.py`](../../src/prostate_vlm/utils/environment.py) and [`scripts/inspect_environment.py`](../../scripts/inspect_environment.py)

`collect_environment()` gathers the OS, Python, CPU, RAM, PyTorch/CUDA, GPUs (via `nvidia-smi`),
disk space and key package versions (`package_versions()`). `environment_to_markdown()` renders
that as Markdown, and the script writes it to [docs/ENVIRONMENT.md](../../docs/ENVIRONMENT.md). For
privacy, it records no hostnames, usernames or absolute paths, because the report is committed
to a public repository.

#### Experiment runs — [`src/prostate_vlm/experiments/run.py`](../../src/prostate_vlm/experiments/run.py)

| Name | What it does |
|---|---|
| `make_experiment_id(name, config)` | Builds `<UTC timestamp>_<name slug>_<config hash>`, e.g. `20261221-160402_clip-t2_3f9a1c2b7d10` |
| `git_state()` | Records the current Git commit and whether there are uncommitted changes ("dirty") |
| `ExperimentRun.create(config, name, runs_root, seed=None)` | Creates a new run directory, writes `config.yaml` and `metadata.json`; refuses to overwrite an existing run |
| `ExperimentRun.resume(run_dir)` | Re-opens an existing run (e.g. to continue training) |
| `run.log_metrics(metrics, step=None, split="")` | Appends one JSON line to `metrics.jsonl` |
| `run.read_metrics()` | Reads all logged metric records |
| `run.save_results(results, name="results")` | Writes `results/<name>.json`. The docstring requires callers to include the unit of analysis and `n` |
| `run.checkpoint_dir`, `run.results_dir`, `run.log_file` | Paths inside the run directory |

A run directory looks like this:

```text
outputs/runs/<experiment_id>/
├── config.yaml      fully resolved configuration
├── metadata.json    experiment ID, name, seed, config hash, git commit + dirty flag,
│                    creation time, Python and package versions
├── metrics.jsonl    one JSON object per logged record (created on the first log_metrics call)
├── results/         final evaluation outputs (JSON)
├── checkpoints/     model checkpoints (e.g. best.pt, written by the E1 CNN training)
└── run.log          log file (created only if you call setup_logging(log_file=run.log_file))
```

#### Tests and continuous integration — [`tests/`](../../tests/) and [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)

The pytest suite checks the foundation (config loader, paths, seeding, logging, environment
inspection, experiment runs, repository hygiene) and, since Phases 1–3, the evidence tables, the
data pipeline, the evaluation package, the training code and cross-validation. At commit
`9db496e` it collects 150 tests, and with all extras installed all 150 pass. Tests that need
optional packages (PyTorch, MONAI, imaging libraries) are skipped when those are not installed. *Continuous integration (CI)* means GitHub
automatically re-checks the code on its own servers. The workflow installs `.[dev]` and runs
`ruff check`, `ruff format --check` and `pytest -q` on Python 3.11 and 3.12. It runs for every
push to `main` and **every pull request**, so a broken PR shows a red ✗ before anyone reviews it.

#### Documentation and licensing

| File | Purpose |
|---|---|
| [README.md](../../README.md) | Entry point: research tracks, phase status, setup, usage, data governance |
| [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md) | Design decisions with reasons, planned technical design, risks, open decisions, phase plan |
| [docs/LICENSING.md](../../docs/LICENSING.md) | Apache-2.0 covers only the original code. Dependencies, model weights and datasets keep their own terms, and "the most restrictive applicable term wins" |
| [data/README.md](../../data/README.md) | Data-root layout and rules |
| [docs/ENVIRONMENT.md](../../docs/ENVIRONMENT.md) | Generated hardware/software snapshot |
| Phase documents in [docs/](../../docs/) | Phase summaries, data documentation, the evaluation protocol, the experiment registry and results. Modules 9, 14 and 15 link to the ones you need |

### 5.3 How the pieces connect: the data flow

```mermaid
flowchart LR
    ENV[".env (local, git-ignored)<br/>copied from .env.example"] -->|"sets PROSTATE_VLM_DATA_ROOT,<br/>PROSTATE_VLM_OUTPUT_ROOT"| CFG
    BASE["configs/base.yaml<br/>uses env:... with defaults"] --> CFG["load_config()<br/>_base_ + overrides + env"]
    CFG --> PP["ProjectPaths.from_config()"]
    CFG --> SEED["seed_everything(seed)"]
    CFG --> RUN["ExperimentRun.create()"]
    PP -->|"paths.runs"| RUN
    RUN --> DIR["outputs/runs/experiment_id/<br/>config.yaml · metadata.json · metrics.jsonl<br/>results/ · checkpoints/ · run.log"]
```

*Caption: how a setting travels from your local `.env` file, through the YAML config, into the
permanent record of an experiment.*

> **Simplification alert:** `.env` is a convention. The package contains no `.env` loader, so you
> must set the variables in your shell or with a tool that loads `.env`. If they are not set, the
> defaults (`data`, `outputs`) are used.

### 5.4 What landed in Phases 2–3, and what is still [Planned]

When this module was first written (Phase 0), every research component below was planned. Most
of the data and evaluation parts now exist. Where something landed in a different place, or in a
smaller form than planned, the table says so.

**Implemented in Phases 2–3:**

| Component | Where it is now | Learn it in |
|---|---|---|
| Data loaders (MHA, NIfTI, NRRD, DICOM) and sequence identification | `src/prostate_vlm/data/` (`io.py`, `picai.py`, `pmub.py`, `sequences.py`) | [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md), exercise P1 |
| Preprocessing (resampling, alignment, normalisation, crops) | `data/preprocessing.py`, `scripts/preprocess.py` | [docs/PREPROCESSING.md](../../docs/PREPROCESSING.md) |
| Patient-level splitting and leakage checks | `data/splitting.py`, `data/validation.py` | Exercise I7, P1 |
| Annotation-derived text (Track B1) | `data/text.py` | [Module 14](MODULE_14_BASELINES_AND_EVALUATION.md) §4.8 |
| Evaluation: patient-level metrics, bootstrap CIs, DeLong, cohorts, external lock, linear probes, zero-shot, retrieval, VQA scoring, lesion-level metrics | `src/prostate_vlm/evaluation/` | [Module 14](MODULE_14_BASELINES_AND_EVALUATION.md), exercise P2 |
| Supervised 3D CNN baseline (E1) | `models/cnn3d.py`, `training/baseline.py` | [Module 14](MODULE_14_BASELINES_AND_EVALUATION.md) §4.2 |
| Frozen CLIP models for benchmarking (no training) | `models/clip_adapters.py` | [Module 15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md) §4.12 |
| Cross-validation, epoch selection, threshold transfer (protocol v2) | `training/cv.py` | [Module 15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md), exercise P3 |
| Experiment-specific configs | `configs/baseline_cnn3d.yaml`, `cv_cnn3d.yaml`, `clip_benchmark.yaml` | [Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md) |
| Checkpoints | The E1 training writes `best.pt` into the run's `checkpoints/` folder | — |

**Still [Planned], not yet implemented:**

| Component | Responsibility (conceptual) | Planned location (per ARCHITECTURE.md) | Phase |
|---|---|---|---|
| Model registry | One interface for every model, with capability flags (embed image, embed text, classify, generate, localize) so models are evaluated only on tasks they support | `src/prostate_vlm/models/` | Phase 3–4 (today each model has its own small adapter instead) |
| Prostate-specific encoders | ProViCNet / ProFound adapters for benchmarking | `src/prostate_vlm/models/` | Phase 3 (not yet run; see [PRETRAINED_ENCODER_VERIFICATION.md](../PRETRAINED_ENCODER_VERIFICATION.md)) |
| Contrastive training | Image and text encoders with projection heads, symmetric InfoNCE (or an alternative), trainer, checkpoint round-trip | `src/prostate_vlm/models/`, `src/prostate_vlm/training/` | Phase 4, which needs the project lead's review before it starts |
| Visualization package | Slice views, overlays, metric plots in one place | `src/prostate_vlm/visualization/` | Some helpers exist in `data/visualization.py` |

> **Why no empty placeholder folders?** It is a project rule (ARCHITECTURE.md, "Modules created
> only when implemented"): a module appears only when it has real functionality and tests. An empty
> registry file would suggest that something works when it does not.

### 5.5 Known limitations (as of 2026-12-21, commit `9db496e`)

- While you have uncommitted changes (for example while editing these docs), every run is flagged
  as created from a "dirty" working tree. Before the first commit existed, `git_state()` recorded
  `"commit": null`.
- The `device` setting in `configs/base.yaml` is not read by any code (see the alert in
  section 5.2). Training uses the GPU whenever PyTorch sees one.
- The root [README.md](../../README.md) status table can lag behind the phase summaries. When
  they disagree, trust the newest `docs/PHASE_*_SUMMARY.md`.
- [docs/ENVIRONMENT.md](../../docs/ENVIRONMENT.md) is a snapshot taken when the script last ran,
  so it can lag behind the installed packages. Re-run `scripts/inspect_environment.py` after you
  change your environment.

### 5.6 Track B and the question of text data

[docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md) records the biggest open question for Track B.
Public prostate MRI datasets provide labels and annotations, **not free-text radiology reports**
(see [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md)). Track B is therefore described in three
variants:

| Variant | Text source | How we describe it |
|---|---|---|
| **B1** | Annotation-derived (templated) text built from structured labels (PI-RADS, zone, lesion size...) | Always "annotation-derived / templated text", **never** called real reports |
| **B2** | Authentic de-identified radiology reports | Only once ethics and data-use approval is obtained |
| **B3** | B1 first (to build and validate the pipeline), then B2 | — |

The synthetic reports in [exercises/synthetic_prostate.py](exercises/synthetic_prostate.py) are
an even simpler toy version of B1-style text, made for teaching only.

## 6. Real project example

Run this from the repository root in an environment where the package is installed
(`pip install -e ".[dev]"`, see [CONTRIBUTION_GUIDE.md](CONTRIBUTION_GUIDE.md)). It writes only
to a temporary directory, so it leaves nothing behind.

```python
import json
import tempfile

import numpy as np

from prostate_vlm.experiments import ExperimentRun
from prostate_vlm.utils.config import config_hash, load_config
from prostate_vlm.utils.paths import ProjectPaths
from prostate_vlm.utils.seed import seed_everything

# 1. Load the base config, overriding the seed as you would from a command line.
cfg = load_config("configs/base.yaml", overrides=["seed=7"])
print(cfg)
print("config hash:", config_hash(cfg))

# 2. Resolve the standard folders.
paths = ProjectPaths.from_config(cfg)
print(paths.raw.relative_to(paths.root), paths.runs.relative_to(paths.root))

# 3. Seeding makes "random" numbers repeatable.
seed_everything(cfg["seed"])
print(np.random.rand(2))
seed_everything(cfg["seed"])
print(np.random.rand(2))  # identical to the line above

# 4. Create an experiment run in a throwaway folder.
with tempfile.TemporaryDirectory() as tmp:
    run = ExperimentRun.create(cfg, name="onboarding demo", runs_root=tmp)
    run.log_metrics({"loss": 0.9}, step=1, split="train")
    run.log_metrics({"loss": 0.7}, step=2, split="train")
    run.save_results({"unit": "patient", "n": 12, "auroc": 0.71}, name="val")
    print(run.experiment_id)
    print(sorted(p.name for p in run.run_dir.iterdir()))
    meta = json.loads((run.run_dir / "metadata.json").read_text())
    print({k: meta[k] for k in ("name", "seed", "config_hash", "git")})
```

Output from a verified run on 2026-12-21 on Windows, with the `PROSTATE_VLM_*` variables unset.
Your timestamps will differ:

```text
{'seed': 7, 'deterministic': False, 'paths': {'data_root': 'data', 'output_root': 'outputs'}, 'logging': {'level': 'INFO'}, 'device': 'auto'}
config hash: 82d3da07bd94
data\raw outputs\runs
[0.07630829 0.77991879]
[0.07630829 0.77991879]
20261221-162034_onboarding-demo_82d3da07bd94
['checkpoints', 'config.yaml', 'metadata.json', 'metrics.jsonl', 'results']
{'name': 'onboarding demo', 'seed': 7, 'config_hash': '82d3da07bd94', 'git': {'commit': '19781b7e53f707744d95cd10d9649a0f59cbce0e', 'dirty': True}}
```

Things to notice:

- The experiment ID ends with the same 12-character config hash. Change any setting and the hash
  changes.
- `git.commit` is the full hash of the commit that was checked out (yours will differ). `dirty` is
  `True` because there were uncommitted files (here, this onboarding folder), and a warning
  "created from a dirty working tree" is printed. In real
  experiments, **commit first, then run** ([Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)).
- There is no `run.log`: it only appears if you call `setup_logging(log_file=run.log_file)`.
- On macOS/Linux the paths print with `/` instead of `\`.
- The config hash will differ if you have set `PROSTATE_VLM_DATA_ROOT` or
  `PROSTATE_VLM_OUTPUT_ROOT`, because the hash is computed after environment interpolation.

To try the environment script without overwriting the committed report, write to a git-ignored
location:

```bash
python scripts/inspect_environment.py --markdown outputs/my_environment.md
```

## 7. Visual explanation

```mermaid
flowchart TB
    subgraph IMPL["Implemented: Phase 0 foundation"]
        direction TB
        CONF["utils/config.py<br/>load_config"]
        PATHS["utils/paths.py<br/>ProjectPaths"]
        SEEDM["utils/seed.py<br/>seed_everything"]
        LOG["utils/log.py<br/>setup_logging"]
        ENVM["utils/environment.py<br/>+ scripts/inspect_environment.py"]
        RUNM["experiments/run.py<br/>ExperimentRun"]
        TESTS["tests/ + CI workflow"]
        CONF --> PATHS
        CONF --> RUNM
        ENVM -->|"package_versions"| RUNM
    end
    subgraph RES["Implemented: Phases 2–3"]
        direction TB
        DATA["data: loaders, preprocessing,<br/>QA, patient-level splits, text"]
        MODELS["models: cnn3d (E1),<br/>clip_adapters (frozen CLIP)"]
        TRAIN["training: E1 baseline,<br/>cross-validation (cv.py)"]
        EVAL["evaluation: metrics, CIs, cohorts,<br/>lock, probes, VQA, lesion"]
        DATA --> TRAIN
        MODELS --> TRAIN
        MODELS --> EVAL
        DATA --> EVAL
        TRAIN --> EVAL
    end
    subgraph PLAN["[Planned]: not yet implemented"]
        direction TB
        REG["model registry"]
        CLIPT["contrastive training:<br/>encoders, InfoNCE (Phase 4)"]
    end
    PATHS -->|"data_root / output_root"| DATA
    SEEDM -->|"seeds training"| TRAIN
    RUNM -->|"run dir, metrics, checkpoints"| TRAIN
    RUNM -->|"results JSON"| EVAL
    MODELS -.-> REG
    TRAIN -.-> CLIPT
    classDef planned stroke-dasharray: 5 5,fill:#f4f4f4,color:#555;
    class REG,CLIPT planned;
```

*Caption: Prostate-VLM repository architecture at Phase 3 checkpoint 2. Solid boxes exist
today. Dashed grey boxes are planned components; the dotted arrows show what they will build on.*

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "The repository already has a CLIP model I can train." | It can *load* frozen CLIP models for evaluation (`models/clip_adapters.py`), but there is no CLIP training code: that is Phase 4, which needs a review before it starts. The onboarding [exercises](HANDS_ON_EXERCISES.md) contain small teaching versions, which are not project code. |
| "Setting `device: cpu` in my config makes training run on the CPU." | No code reads `device`. The training code picks the GPU whenever `torch.cuda.is_available()` is true. |
| "`data/` contains the datasets." | `data/` is the git-ignored data root; Git tracks only its `README.md`. Each person downloads datasets themselves, under each dataset's license. |
| "If a run directory exists, I can just overwrite it." | `ExperimentRun.create` refuses (`FileExistsError`). Every run is kept; create a new one. |
| "`dirty: true` in `metadata.json` doesn't matter." | A dirty run cannot be exactly reproduced from the recorded commit. Commit before real experiments. |
| "The planned folder names in ARCHITECTURE.md already work." | They are plans. Check the code before importing anything. |
| "The Apache-2.0 license covers everything in the project." | Only the original code. Datasets (e.g. PI-CAI is CC BY-NC 4.0) and model weights keep their own terms ([docs/LICENSING.md](../../docs/LICENSING.md)). |
| "I'll put my data path directly in the code; it's faster." | Hardcoded paths break for everyone else and can leak your username into a public repository. Use `ProjectPaths` and environment variables. |

## 9. Hands-on exercise

**Repository scavenger hunt (≈ 45 minutes, in-module).** Answer each question by *reading the
code* and cite the file and line you used:

1. What happens if a config inherits (`_base_`) from a file that inherits back from it?
2. What is the default value of `output_root` if `PROSTATE_VLM_OUTPUT_ROOT` is not set?
3. Name four file patterns that `tests/test_repo_hygiene.py` requires to be git-ignored.
4. Which function builds experiment IDs, and what are their three parts?
5. Why does `ExperimentRun.resume` *not* re-run environment interpolation on the saved config?
   (Hint: read the comment inside `resume`.)
6. Which commands does the CI workflow run on a pull request, and on which Python versions?
7. Run the example in §6, then modify it to log a validation metric with `split="val"` and read
   it back with `read_metrics()`.

Then complete a beginner exercise from [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md) (e.g. B2)
and record its output with `run.save_results(...)`, including `"unit"` and `"n"`.

## 10. Knowledge check

Quick self-check:

1. Name the six items an experiment run directory can contain and what each records.
2. Which research components are **not** implemented yet, and which landed in Phases 2–3?
3. Why is patient-data hygiene enforced by an automated test rather than only a written rule?

Full set: [Knowledge checks → Module 12](KNOWLEDGE_CHECKS.md#module-12)

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [README.md](../../README.md) | Project status table, setup commands, data governance |
| [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md) | Why the code is organised this way; planned design for Phases 2–5; risks and open decisions |
| [docs/LICENSING.md](../../docs/LICENSING.md) | Which license applies to code, dependencies, weights and data |
| [data/README.md](../../data/README.md) | Data-root layout and handling rules |
| [Python tutorial](https://docs.python.org/3/tutorial/) | Chapter 6 (Modules) explains packages and imports |
| [pytest getting started](https://docs.pytest.org/en/stable/getting-started.html) | How the test suite is written and run |
| [Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md) | Configs, seeds and experiment tracking in depth |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Sketch the repository tree at folder level from memory and say what each folder holds.
- [ ] Run the §6 example and explain every line of its output.
- [ ] Answer the seven scavenger-hunt questions with file references.
- [ ] List which components are implemented and which are planned, without overstating either.
- [ ] Score at least 7/9 on the [Module 12 knowledge check](KNOWLEDGE_CHECKS.md#module-12).

---

## How to keep this module current

This page must evolve with the code. Whenever the repository changes, check:

- [ ] **Architecture changed** (folder added, moved, renamed)? Update the tree in §5.1, the
      component tables in §5.2 and §5.4, the diagram in §7 and the "Last verified" line at the top.
      Also update the onboarding [README.md](README.md) and, if needed, the root
      [README.md](../../README.md) layout section.
- [ ] **A planned component landed** (e.g. data loaders)? Move it from §5.4 to §5.2 with real file
      paths, class names and a tested example, and change its diagram box from dashed to solid.
- [ ] **A new model was added**? Update §5.2 and the model discussion in
      [Module 7](MODULE_07_TRANSFORMERS_AND_VLMS.md).
- [ ] **A new dataset was added**? Update [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md).
- [ ] **An evaluation metric changed**? Update [Module 11](MODULE_11_EVALUATION_METRICS.md).
- [ ] **Referenced file paths still exist**: search the onboarding folder for `../../` links.
- [ ] **Commands still work**: re-run the §6 example, `pytest -q` and `ruff check .`.

---

← Previous: [Module 11 — Evaluation Metrics](MODULE_11_EVALUATION_METRICS.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 13 — Reproducible Experiments](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md) →
