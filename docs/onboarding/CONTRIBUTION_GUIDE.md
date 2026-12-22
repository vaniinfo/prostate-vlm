# Contribution Guide for New Students

This guide explains **how a new student starts contributing to Prostate-VLM**: which kind of work
to pick for your current skill level, the exact Git commands, the code standards, and the
research-documentation standards every contribution must meet.

> **Read this first: the repository is public.**
> [github.com/vaniinfo/prostate-vlm](https://github.com/vaniinfo/prostate-vlm) can be read by
> anyone in the world. Everything you commit or push stays in the history, including branches that
> are never merged and text in pull-request descriptions. The data, secrets and privacy rules in
> [§7](#7-data-safety-ethics-and-privacy) are therefore not optional.

**Last verified against repository state: 2026-12-21** (`main` at commit `19781b7`; CI defined in
[`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)).

---

## Contents

1. [Getting access](#1-getting-access)
2. [Choose a role that fits your current skills](#2-choose-a-role-that-fits-your-current-skills)
3. [One-time setup](#3-one-time-setup)
4. [The Git workflow for every contribution](#4-the-git-workflow-for-every-contribution)
5. [Code standards](#5-code-standards)
6. [Research standards](#6-research-standards)
7. [Data safety, ethics and privacy](#7-data-safety-ethics-and-privacy)
8. [Code review: what to expect](#8-code-review-what-to-expect)
9. [How to ask for help](#9-how-to-ask-for-help)

---

## 1. Getting access

| Situation | How you contribute |
|---|---|
| Your mentor has invited you as a **collaborator** on GitHub (accept the email invitation) | Clone the repository directly, push branches to it, and open pull requests (PRs) from those branches |
| You are **not (yet) a collaborator** | **Fork** the repository on GitHub (button "Fork"), push branches to your fork, and open PRs from your fork to `vaniinfo/prostate-vlm` |

Either way, **nobody pushes directly to `main`**. Every change goes through a PR, continuous
integration (CI, an automatic check run by GitHub) and review.

Before your first PR you need: a GitHub account, Git installed, Python ≥ 3.11 installed, and a
conversation with your mentor about which role (§2) you are starting with.

## 2. Choose a role that fits your current skills

You do not need to finish the whole curriculum before contributing. Pick a role whose required
modules you have completed. "Skill level" refers to the [learning roadmap](LEARNING_ROADMAP.md)
stages.

| # | Role | Required modules | Skill level | Example first tasks (grounded in the current repository) |
|---|---|---|---|---|
| 1 | **Literature review and paper analysis** | M01–M03, M07–M08 (reading level), M10 | Stage 1 + reading of Stage 5 | Write a one-page structured summary of a paper (e.g. [CLIP](https://arxiv.org/abs/2103.00020), [BiomedCLIP](https://arxiv.org/abs/2303.00915), [PI-CAI](https://doi.org/10.1016/S1470-2045(24)00220-1)) using the template in §6.3, for mentor review and possible inclusion in the Phase 1 literature documents in `docs/` |
| 2 | **Dataset exploration** | M02, M03, M04, M09 | Stage 2 | Explore the synthetic onboarding data ([exercises/synthetic_prostate.py](exercises/synthetic_prostate.py)); draft a checklist of what to verify when PI-CAI is first downloaded (file naming, sequences, spacing). Real data only after your mentor confirms access and license steps |
| 3 | **MRI preprocessing** | M03, M04, M09 | Stage 2 → 4 | Prototype intensity normalisation or resampling on synthetic volumes in a notebook outside `src/`, and write up what it does; contributes ideas for the [Planned] Phase 2 data pipeline |
| 4 | **Model benchmarking (Track A)** | M05–M08, M11, M12 | Stage 5–7 | Read model cards of candidate models (e.g. [BiomedCLIP](https://huggingface.co/microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224), [MedGemma](https://huggingface.co/google/medgemma-4b-it)) and tabulate input format, supported tasks and license, with sources |
| 5 | **Evaluation and statistical analysis** | M05, M10, M11 | Stage 3 + 6 | Implement and test a metric on toy data (e.g. Recall@K, bootstrap confidence interval at the patient level) in the exercise format, for later adoption into the [Planned] evaluation package |
| 6 | **Visualization** | M03, M04 | Stage 2 | Improve exercise plots (T2W/ADC side by side with mask overlay, metric curves); propose a standard figure style |
| 7 | **Documentation** | M12, M13 | Stage 2 + 7 | Fix an error or unclear passage in this onboarding curriculum; add a missing docstring or test case; improve a "Common misconceptions" table based on what confused you |
| 8 | **CLIP training experiments (Track B)** | M05–M08, M10–M13 | Stage 7 | Run exercises A3–A6 on synthetic pairs, write an experiment record (§6.2), and propose a configuration for the [Planned] Phase 4 trainer. B1 text = annotation-derived (templated) text, **never** called real reports |

**Good first contributions for anyone:**

- Fix a typo, broken link or outdated command in `docs/onboarding/` (and say how you checked it).
- Add a test to `tests/` that covers an untested branch of existing code (e.g. an error message in
  `src/prostate_vlm/utils/config.py`).
- Report something confusing in the curriculum as a GitHub issue, with a suggested fix.

## 3. One-time setup

All commands are run in a terminal: **Git Bash** on Windows, **Terminal** on macOS/Linux.

### 3.1 Get the code

Collaborators:

```bash
git clone https://github.com/vaniinfo/prostate-vlm.git
cd prostate-vlm
```

Fork-based contributors (replace `<your-username>`):

```bash
git clone https://github.com/<your-username>/prostate-vlm.git
cd prostate-vlm
git remote add upstream https://github.com/vaniinfo/prostate-vlm.git
git remote -v        # origin = your fork, upstream = the project
```

Tell Git who you are (once per computer). Use the name and email you want to appear publicly in
the history; GitHub offers a private "noreply" email address in your account settings.

```bash
git config --global user.name "Your Name"
git config --global user.email "your-github-noreply-address@users.noreply.github.com"
```

### 3.2 Create the Python environment

Option A, plain Python (works everywhere):

```bash
python -m venv .venv
```

Activate it (do this in every new terminal):

| System | Command |
|---|---|
| Windows, Git Bash | `source .venv/Scripts/activate` |
| Windows, PowerShell | `.venv\Scripts\Activate.ps1` |
| macOS / Linux | `source .venv/bin/activate` |

Then install the package in editable mode with the development tools:

```bash
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

Option B, [uv](https://docs.astral.sh/uv/) (faster, what the maintainers use; see the root
[README.md](../../README.md)):

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv -e ".[dev]"
```

Optionally copy the environment template and adjust paths (the copy, `.env`, is git-ignored):

```bash
cp .env.example .env
```

Heavier extras (`imaging`, `ml`, `tracking`, `viz`) are installed only when your role needs them.
Install PyTorch **before** the `ml` extra, using the selector at
[pytorch.org](https://pytorch.org/get-started/locally/). The onboarding exercises list what they
need in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md).

### 3.3 Check that everything works

```bash
pytest -q
ruff check .
```

Expected (verified 2026-12-21 with core + dev installed):

```text
43 passed, 1 skipped          # the skipped test needs PyTorch; with PyTorch: 44 passed
All checks passed!
```

If either fails on a fresh clone, that is not your fault: report it to your mentor with the full
error message.

## 4. The Git workflow for every contribution

```mermaid
flowchart LR
    A["Update main"] --> B["Create a branch"]
    B --> C["Make a small change"]
    C --> D["Run tests + ruff"]
    D --> E["Commit"]
    E --> F["Push"]
    F --> G["Open pull request"]
    G --> H{"CI green and<br/>review approved?"}
    H -->|"changes requested"| C
    H -->|"yes"| I["Mentor merges into main"]
```

*Caption: every contribution follows the same loop; `main` changes only at the last step.*

### Step 1: start from an up-to-date `main`

```bash
git switch main
git pull                          # fork users: git pull upstream main
```

### Step 2: create a branch

Branch names follow `<type>/<short-description>`, where type is one of `docs`, `feat`, `fix`,
`test`, `exp`, `refactor` (see [Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md) §5.2).

```bash
git switch -c docs/clarify-adc-example
```

### Step 3: make your change

Keep it focused: one topic per branch. If you discover a second problem, note it in an issue and
handle it in a separate branch.

### Step 4: run the checks locally

These are the same checks CI runs on every pull request (CI uses `ruff check src scripts tests`
and `ruff format --check src scripts tests`; checking `.` covers those folders and the onboarding
exercise code too):

```bash
pytest -q
ruff check .
ruff format .            # rewrites files into the project's standard format
```

### Step 5: review and commit

```bash
git status               # read it! Is every listed file one you meant to change?
git diff                 # read your changes line by line
git add docs/onboarding/MODULE_03_MRI_FUNDAMENTALS.md
git commit -m "docs: clarify ADC worked example units in Module 3"
```

Add files **by name**. Never commit anything you have not looked at in `git status`.

### Step 6: push

```bash
git push -u origin docs/clarify-adc-example
```

### Step 7: open a pull request

On GitHub, a banner "Compare & pull request" appears after you push. Alternatively, with the
[GitHub CLI](https://cli.github.com/):

```bash
gh pr create --base main --title "docs: clarify ADC worked example units" --body-file pr_description.md
```

(Fork users: `gh pr create --repo vaniinfo/prostate-vlm --base main ...`. Keep `pr_description.md`
outside the repository or delete it afterwards.)

Your PR description should contain:

```markdown
## What
One or two sentences.

## Why
The problem or question this addresses.

## How I checked it
Commands run (pytest, ruff), outputs inspected, links verified, etc.

## Research record (if results are involved)
See CONTRIBUTION_GUIDE.md §6.

## Questions for the reviewer
Anything you are unsure about.
```

### Step 8: respond to review and CI

- If CI shows a red ✗, click **Details**, read the failing step and fix it on the same branch.
  Every new push updates the PR.
- Reply to every review comment, either by changing the code or by explaining your reasoning.
- Your mentor merges when CI is green and the review is approved. Afterwards:

```bash
git switch main
git pull
git branch -d docs/clarify-adc-example
```

### Keeping a long-running branch up to date

```bash
git switch main && git pull
git switch exp/temperature-ablation
git merge main           # resolve any conflicts, then commit
```

Never use `git push --force` on `main` or on someone else's branch.

## 5. Code standards

The project's tools enforce many standards automatically. Configuration is in
[`pyproject.toml`](../../pyproject.toml).

| Area | Standard |
|---|---|
| **Formatting and linting** | [ruff](https://docs.astral.sh/ruff/) with line length 100, target Python 3.11, rule sets `E`, `F`, `W` (style and errors), `I` (sorted imports), `B` (common bugs), `UP` (modern Python syntax), `PTH` (**use `pathlib`, not `os.path`**). Run `ruff check .` and `ruff format .` |
| **Naming** | `snake_case` for functions, variables and modules; `PascalCase` for classes; `UPPER_CASE` for constants; descriptive names (`patient_ids`, not `p`). Never name a module after a standard-library module (the project uses `log.py`, not `logging.py`) |
| **Type hints** | All public functions have parameter and return type hints, as in the existing code (`def resolve_path(path: str \| Path, root: Path \| None = None) -> Path:`). Files start with `from __future__ import annotations` |
| **Documentation** | Every module starts with a docstring explaining its purpose. Public functions and classes have docstrings saying what they do, their arguments, and important caveats (see `seed_everything` for a good example) |
| **Testing** | New behaviour comes with [pytest](https://docs.pytest.org/en/stable/getting-started.html) tests in `tests/`, named `test_<component>.py`. Tests use temporary directories (`tmp_path`), never real data. Tests that need optional packages use `pytest.importorskip` |
| **Paths** | No hardcoded absolute paths. Use `ProjectPaths`, `resolve_path` and config values ([Module 12](MODULE_12_PROJECT_ARCHITECTURE.md)) |
| **Configuration** | Settings go in YAML configs, not in code. Machine-specific settings go in git-ignored `configs/local*.yaml` or environment variables |
| **Reproducibility** | Experiments call `seed_everything`, use `ExperimentRun`, and are run from a committed (clean) working tree ([Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)) |
| **Logging** | Use `logging`, not `print`, inside the package. **Never log patient identifiers**; use only the dataset's pseudonymous IDs |
| **Scope** | No empty placeholder modules. Code appears when it has real functionality and tests |

## 6. Research standards

### 6.1 Every contribution documents

| Item | Question it answers |
|---|---|
| **What was done** | What exactly did you change, run or analyse? |
| **Why it was done** | Which research question or problem does it address? |
| **Dataset used** | Name, version, which subset/split, and how access was obtained. Say "synthetic onboarding data" when applicable |
| **Model used** | Name, version, source, weights license; "random initialisation" if untrained |
| **Configuration** | Config file + overrides, or the experiment ID whose `config.yaml` holds it |
| **Results** | Metrics with unit of analysis (patient / lesion / slice), *n*, spread across seeds, confidence intervals where appropriate ([Module 11](MODULE_11_EVALUATION_METRICS.md)) |
| **Limitations** | What could make the result misleading: small *n*, synthetic data, single seed, label noise, B1 templated text... |
| **Experiment ID(s)** | From `outputs/runs/`, so the run can be found and reproduced |

### 6.2 Experiment record template

Use the template in [Module 13 §5.9](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md#59-result-documentation).
Report negative or null results honestly: "the change did not help" is a valid and useful result.

### 6.3 Paper summary template (literature review role)

```markdown
## <Paper title> (<first author>, <year>)
- **Source:** DOI / arXiv / PubMed link (verified to open)
- **Question:** What problem does the paper address?
- **Data:** Dataset(s), size, modality, public or private, label source
- **Method:** Architecture / training objective in 3–5 sentences
- **Evaluation:** Tasks, metrics, unit of analysis, external validation?
- **Main results:** Numbers *as reported*, with the paper's own caveats
- **Relevance to Prostate-VLM:** Track A / B1 / B2 / B3, and how
- **Limitations and open questions:**
- **Summary written by / date:**
```

Only report claims you found in the source. If you could not access the full text, say so.

## 7. Data safety, ethics and privacy

These rules protect patients, the project and you. Breaking them can end a project.

1. **No patient data in Git, ever.** That includes images (DICOM, NIfTI, MHA, NRRD), masks,
   radiology reports, clinical tables, NumPy arrays derived from patient data, and split files
   containing patient IDs. The [`.gitignore`](../../.gitignore) blocks common formats and
   [`tests/test_repo_hygiene.py`](../../tests/test_repo_hygiene.py) checks this, but no filter
   catches everything. **You** are responsible for what you add.
2. **No secrets in Git.** No passwords, API tokens (e.g. `HF_TOKEN`) or private keys in code,
   configs, notebooks or PR text. Use environment variables. A `.env` file is git-ignored; keep it
   that way.
3. **No model weights in Git.** Checkpoints and downloaded weights stay in `outputs/` or your cache.
4. **Respect dataset licenses.** Obtain each dataset through its official channel and accept its
   terms yourself (see [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md) and
   [docs/LICENSING.md](../../docs/LICENSING.md)). For example, PI-CAI is CC BY-NC 4.0
   (non-commercial). Do not share downloaded data with others; they get their own access.
5. **Be careful with derived statistics in a public repository.** Even aggregate numbers or
   figures from a restricted dataset may be covered by its terms. Ask your mentor before
   committing any figure or table computed from real data.
6. **No patient data to external services.** Never upload images or clinical text to online AI
   tools, chatbots, translation sites or cloud notebooks without verified permission.
7. **Research only.** Nothing in this project is a medical device or gives medical advice. Never
   describe results as diagnoses or clinical recommendations.
8. **Notebooks:** commit notebooks only with outputs cleared, because outputs can contain images
   and patient IDs.
9. **If something goes wrong, say so immediately.** If you think you committed or pushed data or a
   secret, stop and tell your mentor at once. Deleting the file in a new commit does **not** remove
   it from history, and secrets must be revoked. Reporting quickly is always the right decision.

## 8. Code review: what to expect

What reviewers check:

| Question | Why |
|---|---|
| Does the PR do one clear thing, as described? | Small PRs are easier to verify |
| Do CI checks pass? | Broken code must not reach `main` |
| Is it correct? Are there tests? | Untested code is assumed broken |
| Is anything sensitive included? | Public repository (§7) |
| Are claims supported (sources, experiment IDs, *n*, unit of analysis)? | Research integrity |
| Is it readable (names, docstrings, comments explaining *why*)? | Others must maintain it |
| Does documentation still match the code? | See "How to keep this module current" in [Module 12](MODULE_12_PROJECT_ARCHITECTURE.md#how-to-keep-this-module-current) |

As a reviewer of others' work (you will be asked to review too): be specific, be kind, ask
questions rather than make demands ("What happens if the list is empty?"), and approve only what
you have actually read and understood.

## 9. How to ask for help

Being stuck is normal. Asking well gets you unstuck faster:

1. **Try for 20–30 minutes first**: re-read the error message, search the relevant module and the
   [GLOSSARY.md](GLOSSARY.md), and check the official documentation linked in the module.
2. **Then ask**, in the project's agreed channel or a GitHub issue, including:
   - what you were trying to do;
   - the exact command you ran;
   - the full error message (copied as text, not a screenshot);
   - what you already tried;
   - your operating system and Python version (`python --version`).
3. **Never paste patient data, tokens or private paths** into a question, issue or chat.
4. For conceptual questions ("why does CLIP need two encoders?"), bring them to your mentor
   check-in; they are often the most valuable questions.

---

← Previous: [Module 15 — Validation, Uncertainty and Honest Results](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md) | [Onboarding README](README.md) | Next: [First 30 Days](FIRST_30_DAYS.md) →
