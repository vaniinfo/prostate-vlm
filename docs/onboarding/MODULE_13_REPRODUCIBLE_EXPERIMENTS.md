# Module 13 — Reproducible Experiments: Git, Environments, Configs, Seeds and Tracking

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| Stage 7 (sections 5.1–5.3 on Git/GitHub are also part of Stage 2) | 3 hours | [Module 4](MODULE_04_PYTHON_AND_PYTORCH.md); [Module 12](MODULE_12_PROJECT_ARCHITECTURE.md) recommended | In-module activity (§9); A6 (ablation study) in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md) |

> If you are in **Stage 2**, read sections 1–3, 5.1–5.3 (Git and GitHub) and 5.4 (environments)
> now, and come back for configs, seeds and tracking (5.5–5.9) in Stage 7.

---

## 1. What are we learning?

The tools and habits that let **someone else** (including you, three months from now) re-run an
experiment and get the same result:

- **Git** and **GitHub**: version control, branches, commits, pull requests, code review.
- **Python environments**: isolated, recorded sets of installed packages.
- **YAML configuration files**: all experiment settings in one readable place.
- **Random seeds**: making "random" choices repeatable.
- **Checkpoints**: saved model states.
- **Experiment tracking and result documentation**: a complete, honest record of every run.
- How to **contribute without disrupting the main project**.

## 2. Why does it matter to Prostate-VLM?

**Intuition:** A lab notebook in a chemistry lab records the reagents, amounts, temperatures and
observations of every experiment, including the failed ones. Without it, nobody can tell whether
a result was real or a fluke.

**Technical definition:** *Reproducibility* means that the same code, data, configuration and
environment produce the same results (up to known sources of variation). *Replicability* means
that an independent team with new data reaches the same conclusion.

**In Prostate-VLM:** Suppose a student reports "our CLIP model reaches Recall@5 = 0.62". Before
anyone believes it, we must be able to answer: which code version? which data and split? which
settings? which random seed? did the result hold for other seeds? The project's
[`ExperimentRun`](../../src/prostate_vlm/experiments/run.py) records most of this
automatically, but only if you use it properly: commit your code first, put settings in a
config, and save results with the unit of analysis. Medical AI has a documented history of
results that did not hold up because of leakage, undocumented choices or unrepeatable pipelines
(see [Roberts et al., 2021](https://www.nature.com/articles/s42256-021-00307-0)).

## 3. Prerequisite knowledge

| You should know | Where to learn it |
|---|---|
| Running commands in a terminal (Git Bash on Windows, Terminal on macOS/Linux) | [CONTRIBUTION_GUIDE.md](CONTRIBUTION_GUIDE.md) setup section |
| Python scripts, imports, dictionaries | [Module 4](MODULE_04_PYTHON_AND_PYTORCH.md) |
| What a training run, a model and a metric are | [Module 5](MODULE_05_MACHINE_LEARNING.md) (needed from §5.5 on) |
| The repository layout | [Module 12](MODULE_12_PROJECT_ARCHITECTURE.md) |

## 4. Conceptual explanation

### 4.1 Five things that must be pinned down

An experiment's result depends on five ingredients. If any one changes silently, the result may
change.

| Ingredient | Tool that records it | Where it is recorded |
|---|---|---|
| **Code** | Git | commit hash in `metadata.json` |
| **Environment** (Python + package versions) | virtual environment + lock file | `requirements.txt`; versions in `metadata.json` |
| **Configuration** (every setting) | YAML config | `config.yaml` in the run directory + config hash |
| **Randomness** | seed | `seed` in `metadata.json` |
| **Data** (which patients, which split, which preprocessing) | versioned split files (Phase 2, [Planned]) | `data/splits/` (git-ignored) |

### 4.2 Version control with Git

**Intuition:** Git is an unlimited "undo history" plus "save points with labels" for an entire
folder, which many people can share.

**Technical definition:** Git is a distributed version-control system. It stores *snapshots*
(commits) of a project's files. Each commit has a unique ID (a hash), a message, an author and a
pointer to its parent commit(s).

**In Prostate-VLM:** Every experiment records the commit it was run from, so you can always
recover the exact code that produced a result.

| Term | Meaning |
|---|---|
| **Repository (repo)** | The project folder plus its complete history (stored in the hidden `.git/` folder) |
| **Commit** | A saved snapshot with a message explaining *why* the change was made |
| **Branch** | A movable label pointing to a line of commits; lets you work without touching `main` |
| **`main`** | The shared, stable branch. Nobody commits to it directly |
| **Merge** | Combining the commits of one branch into another |
| **Remote** | A copy of the repository on a server, here `origin` = `github.com/vaniinfo/prostate-vlm` |
| **Push / pull** | Send your commits to the remote / fetch and integrate others' commits |
| **Working tree "dirty"** | You have changes that are not yet committed |

### 4.3 GitHub: collaboration on top of Git

| Term | Meaning |
|---|---|
| **Pull request (PR)** | A request to merge your branch into `main`. It shows the changes, runs CI, and collects review comments |
| **Code review** | A mentor or teammate reads your PR, asks questions and requests changes before merging |
| **Continuous integration (CI)** | GitHub automatically runs `ruff` and `pytest` on every PR ([`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)) |
| **Issue** | A tracked task, bug report or question |
| **Fork** | Your own copy of the repository on GitHub, used if you are not (yet) a collaborator |

> **The repository is public.** Everything you commit, including in a branch that is never
> merged, is visible to the world and stays in history. This is why the data and secrets rules
> in §5.10 and in [CONTRIBUTION_GUIDE.md](CONTRIBUTION_GUIDE.md) are strict.

## 5. Technical explanation

### 5.1 The everyday Git loop

```bash
git switch main
git pull                                   # get the latest main
git switch -c docs/fix-module-09-typo      # new branch for one focused change
# ... edit files ...
git status                                 # what changed?
git diff                                   # exactly how did it change?
git add docs/onboarding/MODULE_09_MEDICAL_IMAGE_DATASETS.md
git commit -m "docs: fix PROSTATEx subject count in Module 9"
git push -u origin docs/fix-module-09-typo # first push of this branch
```

Then open a pull request on GitHub ([CONTRIBUTION_GUIDE.md](CONTRIBUTION_GUIDE.md) has the full
workflow, including the fork-based variant).

> **Simplification alert:** `git add <file>` adds named files. Avoid `git add .` until you have
> read `git status`: it is the most common way people accidentally commit data files or secrets.
> (The `.gitignore` protects many file types, but not every possible one.)

### 5.2 Branch names and commit messages

**Branch names:** `<type>/<short-description>`, lower case, words separated by hyphens.

| Type | Use for | Example |
|---|---|---|
| `docs/` | Documentation | `docs/module-03-adc-example` |
| `feat/` | New functionality | `feat/patient-level-split` |
| `fix/` | Bug fix | `fix/config-override-list` |
| `test/` | Tests only | `test/seed-worker` |
| `exp/` | Experiment configs and analysis | `exp/clip-temperature-ablation` |
| `refactor/` | Restructuring without behaviour change | `refactor/paths-docstrings` |

**Commit messages:** one short summary line (≤ 72 characters, imperative mood: "add", "fix", not
"added"), optionally a blank line and an explanation of *why*.

```text
fix: parse 1e-4 learning rates as floats in overrides

PyYAML follows YAML 1.1, where "1e-4" without a dot is a string.
Overrides now use the same loader as config files.
```

Good: "test: cover circular _base_ detection". Bad: "update", "stuff", "final version 2".

### 5.3 Pull requests and review

A good PR:

- does **one thing** (a 50-line focused PR is reviewed in minutes; a 2,000-line PR waits days);
- has a description: what, why, how you tested it, and any open questions;
- passes CI (green ✓). If CI is red, click "Details", read the error and fix it on the same
  branch; new pushes update the PR automatically;
- responds to every review comment (by changing the code or by explaining).

Reviewing is a conversation, not a grade. Mentors ask "why?" to check reasoning, not to criticise.

### 5.4 Python environments

**Intuition:** A virtual environment is a private toolbox for one project, so upgrading a tool for
project X never breaks project Y.

**Technical definition:** A *virtual environment* is a directory containing a Python interpreter
link and its own `site-packages`, isolated from the system Python. A *lock file* lists the exact
versions of every installed package so the environment can be recreated.

**In Prostate-VLM:**

| File | Role |
|---|---|
| [`pyproject.toml`](../../pyproject.toml) | Declares the package, requires Python ≥ 3.11, core dependencies (`numpy`, `pyyaml`, `psutil`) and optional **extras** |
| Extras | `imaging` (SimpleITK, nibabel, pydicom, pynrrd), `ml` (torch, MONAI, TorchIO, transformers, open_clip, scikit-learn, SciPy, pandas), `tracking` (TensorBoard, MLflow), `viz` (matplotlib), `dev` (pytest, ruff) |
| [`requirements.txt`](../../requirements.txt) | Pinned versions of core + dev dependencies |
| `.venv/` | The project's virtual environment (git-ignored) |

Install core + dev in "editable" mode (`-e` means code changes take effect without reinstalling):

```bash
python -m venv .venv                 # or: uv venv --python 3.12 .venv
# activate (see CONTRIBUTION_GUIDE.md for each operating system), then:
pip install -e ".[dev]"              # or: uv pip install --python .venv -e ".[dev]"
```

Heavy extras are installed only when a phase needs them. PyTorch must be installed **first**
from the index matching your hardware (see [pytorch.org](https://pytorch.org/get-started/locally/)
and the root [README.md](../../README.md)).

The lock file is regenerated (by a maintainer, when dependencies change) with the command
recorded in its own header:

```bash
uv pip compile pyproject.toml --extra dev --python-version 3.11 --universal --no-header -o requirements.txt
```

> **Simplification alert:** a lock file pins Python packages, not the operating system, GPU
> driver or CUDA version. That is why `ExperimentRun` also records the Python and package versions,
> and why [docs/ENVIRONMENT.md](../../docs/ENVIRONMENT.md) documents the hardware.

### 5.5 YAML configuration files

**Intuition:** A config file is the recipe card for an experiment, kept separate from the kitchen
equipment (the code).

**Technical definition:** YAML is a human-readable data format of nested key–value pairs and
lists. The project's loader ([`load_config`](../../src/prostate_vlm/utils/config.py)) adds three
features on top:

1. **Inheritance with `_base_`:** a child config names one or more parent files (paths relative
   to the child). Parents are merged first; the child's values override them. Nested sections are
   merged key by key; lists are replaced, not merged.
2. **Dotted overrides:** strings like `"training.lr=3e-4"` change one value without editing the
   file. Values are parsed as YAML, so `3e-4` becomes a number and `true` becomes a boolean.
3. **Environment interpolation:** `${env:NAME}` or `${env:NAME,default}` inserts an environment
   variable. A missing variable **without** a default raises `ConfigError`, so paths and
   credentials are never silently guessed.

**In Prostate-VLM:** an experiment config might look like this (an *example*; no experiment
configs exist in `configs/` yet):

```yaml
# configs/exp/clip_t2_demo.yaml  (example only)
_base_: ../base.yaml        # inherit seed, paths, logging, device
seed: 123                   # override the base seed
training:
  lr: 1e-4
  batch_size: 32
  epochs: 10
model:
  temperature: 0.07
```

```python
from prostate_vlm.utils.config import load_config

cfg = load_config("configs/exp/clip_t2_demo.yaml", overrides=["training.lr=3e-4", "training.amp=true"])
print(cfg["training"])   # {'lr': 0.0003, 'batch_size': 32, 'epochs': 10, 'amp': True}
print(cfg["paths"])      # inherited from base.yaml, after ${env:...} resolution
```

Verified output (with the example file placed in a temporary folder and `_base_` pointing to
`configs/base.yaml`):

```text
{'lr': 0.0003, 'batch_size': 32, 'epochs': 10, 'amp': True}
{'data_root': 'data', 'output_root': 'outputs'}
```

Setting the environment variable `PROSTATE_VLM_DATA_ROOT=D:/datasets/prostate` before loading
changes `paths.data_root` to `D:/datasets/prostate`. Nothing in the YAML changes.

**Personal settings:** files named `configs/local*.yaml` are **git-ignored**. Put machine-specific
values there (for example a local path or a smaller batch size for your laptop), inheriting from a
shared config. Never put passwords or tokens in any config. Use environment variables, as
[`.env.example`](../../.env.example) shows for `HF_TOKEN`.

#### The `1e-4` trap

PyYAML implements YAML 1.1, in which `1e-4` (no decimal point) is read as the **string**
`"1e-4"`, not a number. A training script would then either crash or, worse, behave strangely.

```python
import yaml
print(type(yaml.safe_load("lr: 1e-4")["lr"]))   # <class 'str'>   (plain PyYAML)

from prostate_vlm.utils.config import load_config
# load_config(...) on the same text gives <class 'float'>
```

The project loader adds a rule so `1e-4`-style numbers become floats, and
[`tests/test_config.py`](../../tests/test_config.py) (`test_scientific_notation_parsed_as_float`)
guards it. Lesson: **always check the type of values you read from configs**, and use the
project loader rather than `yaml.safe_load`.

### 5.6 Random seeds

**Intuition:** A seed is the starting position of a deck shuffle. Same starting position, same
"random" order.

**Technical definition:** Computers generate *pseudo-random* numbers with deterministic
algorithms. The *seed* initialises the generator's state, so the same seed reproduces the same
sequence.

**In Prostate-VLM:** randomness appears in data splits, weight initialisation, data augmentation,
batch order and dropout. [`seed_everything(seed, deterministic=False)`](../../src/prostate_vlm/utils/seed.py)
seeds Python's `random`, NumPy and (if installed) PyTorch on CPU and all GPUs.
[`seed_worker`](../../src/prostate_vlm/utils/seed.py) is passed to a PyTorch `DataLoader` as
`worker_init_fn` so parallel data-loading workers are also reproducible.

```python
import numpy as np
from prostate_vlm.utils.seed import seed_everything

seed_everything(7); a = np.random.rand(3)
seed_everything(7); b = np.random.rand(3)
assert (a == b).all()
```

Limits you must know:

- **GPU determinism is not guaranteed.** Some GPU operations use non-deterministic algorithms for
  speed. `deterministic=True` asks PyTorch to avoid them, which is slower. Some operations only
  warn when no deterministic version exists, and bit-identical results across different GPUs or
  library versions are not guaranteed. The docstring of `seed_everything` states this.
- **One seed is one sample.** A result from a single seed can be lucky. Report the mean and
  spread over several seeds (e.g. 3–5) for any claim; exercise A6 practises this.
- **Never pick the seed that gave the best test result.** That is a form of cherry-picking.

### 5.7 Checkpoints

**Intuition:** A checkpoint is a "save game" for model training.

**Technical definition:** A checkpoint is a file holding a model's learned parameters (weights).
It often also holds the optimizer state and the training step, so training can resume exactly.

**In Prostate-VLM:** each run has a `checkpoints/` folder (`run.checkpoint_dir`), and
`ExperimentRun.resume(run_dir)` re-opens a run. Saving and loading checkpoints is **[Planned]**
for Phase 4 (training code). Rules that already apply:

- Checkpoint files (`*.pt`, `*.pth`, `*.ckpt`, `*.safetensors`, `*.bin`, `*.onnx`) are
  git-ignored and must **never** be committed. A model trained on a dataset can carry that
  dataset's license terms ([docs/LICENSING.md](../../docs/LICENSING.md)).
- A checkpoint is only meaningful together with the config and commit that produced it. That is
  why they live in the same run directory.

### 5.8 Experiment tracking

The run directory created by [`ExperimentRun`](../../src/prostate_vlm/experiments/run.py) is the
**single source of truth** for every experiment ([Module 12](MODULE_12_PROJECT_ARCHITECTURE.md)
§5.2 shows the layout).

- **Experiment ID:** `<UTC timestamp>_<name slug>_<config hash>`, for example
  `20261221-162045_clip-t2-demo_fb15190a2cfa`. The timestamp makes it unique. The 12-character
  hash of the resolved config lets you group runs with identical settings. Because `seed` is a
  config key, the same experiment run with different seeds gets different hashes; group such runs
  by experiment name, and compare their `config.yaml` files to confirm only the seed differs.
- **Git state:** `metadata.json` records the commit hash and a `dirty` flag. If `dirty` is `true`,
  the code that ran is *not* exactly the recorded commit. **Commit before you run**; the code
  logs a warning when you forget.
- **Metrics:** `run.log_metrics({...}, step=..., split="train"|"val"|"test")` appends a line to
  `metrics.jsonl`. It is never overwritten.
- **Logs:** call `setup_logging(log_file=run.log_file)` to also write a `run.log`.
- **External trackers:** TensorBoard and MLflow (the `tracking` extra) may be used as optional
  local *mirrors* for plotting. They are never the only copy. Cloud trackers are off by default
  because they upload metadata, and possibly images, to a third party
  ([docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md) §3).

```python
import logging
from prostate_vlm.experiments import ExperimentRun
from prostate_vlm.utils.log import setup_logging
from prostate_vlm.utils.paths import ProjectPaths

# cfg = load_config(...) as in section 5.5
paths = ProjectPaths.from_config(cfg)
run = ExperimentRun.create(cfg, name="clip t2 demo", runs_root=paths.runs)
setup_logging(log_file=run.log_file)
logging.getLogger("demo").info("epoch 1 done")
run.log_metrics({"loss": 2.31}, step=1, split="train")
```

### 5.9 Result documentation

`run.save_results(...)` writes `results/<name>.json`. Its docstring requires that you include the
**unit of analysis** and the **number of units**, because "AUROC 0.80" means different things
per slice, per lesion or per patient:

```python
run.save_results(
    {
        "unit": "patient",          # patient | lesion | slice
        "n": 120,                    # number of units evaluated
        "n_positive": 31,
        "split": "test",
        "auroc": 0.80,
        "auroc_ci95": [0.71, 0.88],  # see Module 11
    },
    name="test_metrics",
)
```

Every experiment you report also gets a short written record. Copy this template into your PR
description or into a results note:

```markdown
## Experiment record

- **Experiment ID(s):** 20261221-162045_clip-t2-demo_fb15190a2cfa (+ seeds 2, 3)
- **Question:** Does adding ADC to T2W improve image→text Recall@5?
- **What was done:** ...
- **Why:** ...
- **Code:** commit <hash> (working tree clean: yes/no)
- **Dataset and split:** synthetic_prostate (seed 0, 60 patients), patient-level split v1 (70/15/15)
- **Model:** ...
- **Configuration:** configs/... + overrides [...]
- **Results:** metric, unit, n, mean ± SD over seeds, 95% CI
- **Comparison to baseline:** ...
- **Limitations:** synthetic data; small n; single run; ...
- **Next step:** ...
```

### 5.10 Contributing without disrupting `main`

1. **Never commit to `main` directly.** Always branch, push and open a PR.
2. **Keep PRs small and focused.** One topic per PR.
3. **Run `pytest -q` and `ruff check .` before pushing.** CI will run them anyway; catching
   failures locally is faster.
4. **Do not change shared files casually.** Changes to `configs/base.yaml`, `pyproject.toml`,
   `.gitignore` or `src/prostate_vlm/utils/` affect everyone; discuss them in an issue first.
5. **Do not rewrite shared history.** Never `git push --force` to `main` or to someone else's
   branch.
6. **Experiments write only to `outputs/`** (git-ignored). Never write results into `src/` or
   `configs/`.
7. **Use `configs/local*.yaml` and environment variables** for anything machine-specific.
8. **Nothing private enters Git:** no patient data (images, masks, reports, split files with
   patient IDs), no weights, no tokens. The repository is public, and history is permanent.
   If something slips through, tell your mentor immediately; deleting it in a later commit does
   **not** remove it from history.

## 6. Real project example

Reproducing a run from its record:

```mermaid
flowchart LR
    A["metadata.json<br/>commit + dirty flag"] --> B["git switch --detach &lt;commit&gt;"]
    C["requirements.txt +<br/>package versions"] --> D["recreate environment"]
    E["config.yaml<br/>(fully resolved)"] --> F["run with the same config"]
    G["seed"] --> F
    B --> F
    D --> F
    F --> H{"same metrics?"}
    H -->|"yes (within GPU noise)"| I["reproduced ✓"]
    H -->|"no"| J["investigate: dirty tree? data changed?<br/>different hardware? non-deterministic ops?"]
```

*Caption: each piece of the run record answers one "what was different?" question when a result
cannot be reproduced.*

A worked scenario: a classmate's PR reports that a learned temperature beats a fixed temperature
of 0.07 for the toy CLIP model (exercise A3). The reviewer checks:

1. Are both runs from **clean** working trees, at commits included in the PR?
2. Do the two `config.yaml` files differ **only** in the temperature setting? (Compare them with a
   diff tool; anything else that differs is a confounding variable, see
   [Module 10](MODULE_10_RESEARCH_METHODOLOGY.md).)
3. Were several seeds run for **each** setting, and is the difference larger than the
   seed-to-seed spread?
4. Do the saved results state `unit` and `n`, and is the split the same patient-level split?

## 7. Visual explanation

```mermaid
gitGraph
    commit id: "Phase 0"
    branch docs-module-09-fix
    checkout docs-module-09-fix
    commit id: "fix subject count"
    checkout main
    branch exp-temperature-ablation
    checkout exp-temperature-ablation
    commit id: "add configs"
    commit id: "add results note"
    checkout main
    merge docs-module-09-fix id: "PR #12 merged"
    checkout exp-temperature-ablation
    merge main id: "update from main"
    checkout main
    merge exp-temperature-ablation id: "PR #13 merged"
```

*Caption (branch names use `-` instead of `/` here only for diagram compatibility): two students work on separate branches. `main` only changes through reviewed pull
requests, and a long-running branch pulls in `main` to stay current.*

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "Git is a backup tool, so I'll commit my data too." | Git is for code and documents. Data is git-ignored, and committed data in a public repository is a serious incident. |
| "If I delete a secret in the next commit, it's gone." | It remains in history. Tell your mentor; the secret must be revoked. |
| "Setting a seed makes GPU training perfectly reproducible." | It makes it *much more* repeatable, but bitwise reproducibility on GPU is not guaranteed. |
| "One good run proves my idea works." | Run several seeds; report mean and spread. |
| "I can tweak the config and remember what I changed." | The run directory stores the resolved config precisely so you don't have to remember. |
| "`dirty: true` is fine for quick tests." | For throwaway exploration, yes. For any result you report, no. |
| "My PR should include everything I did this month." | Small, focused PRs are reviewed faster and break less. |
| "`1e-4` in YAML is obviously a number." | Not in plain PyYAML (YAML 1.1). Use the project loader and check types. |

## 9. Hands-on exercise

**In-module activity (≈ 60 minutes):**

1. **Git practice.** In a scratch folder *outside* the project, run `git init`, create a file,
   make three commits, create a branch, change the file on both branches and merge. Resolve one
   merge conflict deliberately. (Use the [Pro Git book](https://git-scm.com/book/en/v2),
   chapters 2–3, if you get stuck.)
2. **Config practice.** Create `configs/local_onboarding.yaml` (git-ignored by the `local*`
   rule) with `_base_: base.yaml` and a `training:` section. Load it with `load_config` and two
   overrides, print the result, and check the type of every number. Run
   `git status` to confirm the file does not appear.
3. **Tracking practice.** Using your config, create an `ExperimentRun` under `outputs/runs/`, log
   three metric records for `split="train"` and one for `split="val"`, save results with `unit`
   and `n`, and open each file in the run directory. Note whether `dirty` is true and why.
4. **Seed practice.** Show that two runs with the same seed produce identical NumPy random numbers,
   and that two different seeds do not.

Then do exercise **A6** in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md) (ablation study over
multiple seeds), recording each run with `ExperimentRun`.

## 10. Knowledge check

Quick self-check:

1. Which five ingredients must be pinned down to reproduce an experiment, and what records each?
2. Why must you commit before running an experiment you plan to report?
3. Why is a result from a single seed weak evidence?

Full set: [Knowledge checks → Module 13](KNOWLEDGE_CHECKS.md#module-13)

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [Pro Git book](https://git-scm.com/book/en/v2) | Chapters 1–3: commits, branches, merging. The standard free reference |
| [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow) | The branch → PR → review → merge workflow used here |
| [GitHub "Hello World"](https://docs.github.com/en/get-started/start-your-journey/hello-world) | A 10-minute first practice with branches and PRs on GitHub |
| [Python `venv` documentation](https://docs.python.org/3/library/venv.html) | What a virtual environment is and how activation works |
| [uv documentation](https://docs.astral.sh/uv/) | The fast installer/environment tool used by the project |
| [PyTorch installation selector](https://pytorch.org/get-started/locally/) | Choosing the right PyTorch build for your hardware |
| [Roberts et al., 2021, *Nature Machine Intelligence*](https://www.nature.com/articles/s42256-021-00307-0) | Real examples of medical-imaging AI studies that failed reproducibility and bias checks |
| [Module 12](MODULE_12_PROJECT_ARCHITECTURE.md) | Where `ExperimentRun` and the config loader live |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Create a branch, make focused commits with good messages, push, and open a PR (practice PR
      is fine).
- [ ] Explain what `_base_`, a dotted override and `${env:NAME,default}` do, and demonstrate each.
- [ ] Explain the `1e-4` trap and how the project avoids it.
- [ ] Create an `ExperimentRun`, log metrics, save results with `unit` and `n`, and interpret
      `metadata.json`.
- [ ] State the limits of seeding on GPUs and why multiple seeds are needed.
- [ ] Fill in the experiment-record template for one of your exercises.
- [ ] Score at least 7/9 on the [Module 13 knowledge check](KNOWLEDGE_CHECKS.md#module-13).

---

← Previous: [Module 12 — Project Architecture](MODULE_12_PROJECT_ARCHITECTURE.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 14 — Baselines and Fair Evaluation](MODULE_14_BASELINES_AND_EVALUATION.md) →
