# AGENTS.md — Prostate-VLM

## Project purpose

Prostate-VLM is a research and educational framework for evaluating and developing vision-language models (VLMs) on prostate multiparametric MRI (mpMRI), including T2W, DWI, ADC, and DCE sequences.

The project has two research tracks:
- **Track A:** Benchmark existing general and medical VLMs on supported tasks such as classification, image–text retrieval, VQA, and localization.
- **Track B:** Develop a prostate-specific, dual-encoder CLIP-like model trained with a symmetric contrastive (InfoNCE) objective.

This is research software, not a medical device. Model outputs must never be presented as clinical diagnoses or used to make patient-care decisions.

## Instructions for the coding agent

### 1. Start by understanding the repository

Before proposing or making changes:
1. Read `README.md`.
2. Read `docs/ARCHITECTURE.md` and the relevant phase documentation.
3. Inspect the existing implementation and tests related to the requested task.
4. Summarize what already exists, what you intend to change, and how you will verify it.

Do not assume a feature exists just because it is described as a future research goal. Clearly distinguish implemented functionality from planned work.

### 2. Work in small, reviewable steps

- Make only changes needed for the task the user requested.
- Prefer the smallest understandable implementation over a large redesign.
- Explain the purpose of each changed file and important code decisions in beginner-friendly language.
- Do not silently rewrite, delete, or reorganize unrelated code.
- Do not overwrite user changes. Inspect `git status` and the relevant diff before editing.
- Ask before making broad architectural changes, changing research methodology, or introducing a new dependency.
- Do not commit or push unless the user explicitly asks.

### 3. Python and dependency management

- The project requires Python **3.11 or newer**. The repository setup guide currently recommends Python **3.12**.
- Follow the setup documented in `README.md`; use `uv` and the project-local `.venv`.
- The documented lightweight development setup is:

  ```bash
  uv venv --python 3.12 .venv
  uv pip install --python .venv -e ".[dev]"
  ```

- Run project Python commands using `.venv/bin/python` (macOS/Linux).
- Do not use `sudo pip`, install into the system Python, or create a second package-management system.
- Read `pyproject.toml` before changing dependencies.
- Keep the default installation lightweight. Do **not** install the `imaging`, `download`, `ml`, `tracking`, or `viz` extras unless the task specifically requires them and the user approves.
- PyTorch installation depends on the compute environment. Do not assume a CUDA GPU is available on the user's Mac. For GPU-heavy work, consider an approved cloud runtime such as Google Colab and follow the official PyTorch installation guidance for that runtime.

### 4. Project organization

Respect the existing repository layout. Do not create a parallel architecture without a clear need.

Current documented areas include:
- `configs/` — YAML configuration files.
- `data/` — local, git-ignored dataset area; consult `data/README.md`.
- `docs/` — architecture, environment, dataset, phase, and onboarding documentation.
- `scripts/` — command-line entry points.
- `src/prostate_vlm/` — reusable Python package code.
- `tests/` — automated tests.
- `outputs/` — local, git-ignored experiment outputs, checkpoints, logs, figures, and results.

Before adding a file, inspect the relevant directory and follow nearby naming and coding conventions.

### 5. Research integrity and data leakage

- Preserve patient-level separation between training, validation, and test data.
- Never create image-level or slice-level splits when that could place data from the same patient in multiple partitions.
- Do not change split-generation logic, patient identifiers, dataset inclusion criteria, or evaluation methodology without explicit approval and a documented rationale.
- Keep external test data isolated from model fitting, hyperparameter tuning, and model selection.
- Fit preprocessing steps that learn from data (for example, normalization statistics, feature selection, or imputation) on training data only; apply the fitted transform to validation and test data.
- Do not use test results to tune a model and then report those results as an unbiased final evaluation.
- Add or preserve tests for patient-level leakage and dataset/split integrity when modifying relevant code.
- Record random seeds, configuration, dataset/split identifiers, model identifiers, and relevant software versions for experiments where supported by the existing experiment infrastructure.
- Never invent experimental results. Label synthetic-data demonstrations clearly as synthetic.

### 6. Medical data privacy and security

- Treat medical images, clinical text, metadata, patient identifiers, and derived files as potentially sensitive.
- Follow the dataset license, institutional review requirements, data-use agreements, and the user's institutional data-governance policies.
- Never put patient data, restricted images, identifiable clinical text, credentials, access tokens, or private keys in Git.
- Never upload patient data or clinical text to an external API, hosted AI service, or public notebook without verified institutional permission and an approved data-handling process.
- Do not inspect or print patient-identifying values in logs, notebook output, screenshots, or error reports.
- Use only approved, de-identified or synthetic examples when creating shareable demos and tests.
- Do not weaken `.gitignore` or repository-hygiene protections to make a workflow convenient.

### 7. Tests and code quality

- The project uses `pytest`; test files live in `tests/`.
- The documented test command is:

  ```bash
  .venv/bin/python -m pytest
  ```

- The project configures Ruff in `pyproject.toml`. For relevant Python changes, run:

  ```bash
  .venv/bin/ruff check src tests
  .venv/bin/ruff format --check src tests
  ```

- If Ruff is not installed in the current environment, explain why and ask before changing the environment.
- Add or update focused tests whenever behavior changes.
- Do not delete, skip, weaken, or alter tests merely to make a failing test suite pass.
- If a check cannot be run, say so clearly. Never claim tests passed unless you actually ran them.
- When a test fails, report the command, the relevant error, and whether the failure appears related to the change.

## Expected workflow for each task

1. **Orient:** inspect Git status, README, architecture notes, relevant code, and tests.
2. **Plan:** explain the problem, proposed minimal change, files affected, and verification steps.
3. **Confirm:** ask the user before dependency changes, large refactors, methodology changes, or risky data operations.
4. **Implement:** make a small, focused change and explain it.
5. **Verify:** run the narrowest relevant test first, then the appropriate broader checks.
6. **Review:** summarize the diff, test results, limitations, and any follow-up work. Leave committing and pushing to the user unless explicitly requested.

## Communication style

The primary developer is an undergraduate researcher who is learning programming and AI-assisted development. Explain unfamiliar concepts clearly without hiding important technical details. Teach the reasoning, not just the commands. Ask one focused question at a time when information is missing.
