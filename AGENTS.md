# Instructions for coding agents (and humans) working in this repository

These rules apply to every coding agent (Claude Code, Codex, others) and to
students. [CLAUDE.md](CLAUDE.md) imports this file.

## Before you start

**Read first:**
1. [STATUS.md](STATUS.md)
2. [HANDOFF.md](HANDOFF.md)
3. [DECISIONS.md](DECISIONS.md)
4. [NEXT_STEPS.md](NEXT_STEPS.md)

Anything marked ⛔ or "not authorized" needs the project lead's approval first.

## Standing rule: keep the dataset registry current

[docs/DATASET_REGISTRY.md](docs/DATASET_REGISTRY.md) is the authoritative
dataset inventory. Its source of truth is
[docs/DATASET_REGISTRY.csv](docs/DATASET_REGISTRY.csv).

**Update the registry in the same change** whenever:
- a new dataset is discovered;
- access conditions or licences change;
- a dataset is downloaded, processed or deleted locally;
- eligibility rules or cohort definitions change;
- dataset overlap or model-training overlap is found;
- a dataset is given a new experimental role.

**How:**
1. Edit the CSV.
2. Run `python scripts/build_dataset_registry.py`. `pytest` checks that the
   CSV and the Markdown are in sync.
3. Add a DECISIONS entry if a role or eligibility rule changed.

Keep publisher-reported numbers and our locally measured numbers in separate
columns.

## Research safeguards

- **Never use external evaluation data for development.**
  - The UCLA cohort (Prostate-MRI-US-Biopsy) was used once for the locked
    CNNs. It is reserved for separately pre-specified VLM evaluations.
  - Do not re-run `scripts/evaluate_external.py run`.
- **UCSF ProstateMR is an unopened candidate cohort.** Do not request access,
  download it, or read patient-level outcomes until its role and protocol are
  approved.
- The PI-CAI research test (444) is "already observed". Evaluate it only for
  locked, approved configurations, and log every look.
- No ground-truth lesion locations for patient-level detection. No label
  leakage. PI-RADS and pathology-derived text are label proxies.
- Do not modify locked configurations, cohort assignments, locks in
  `outputs/locks/`, or previously reported results.
- Label results as **verified**, **exploratory** or **proposed**.

## Data, privacy and licences (the repository is public)

- **Never commit:**
  - images;
  - model weights;
  - split manifests;
  - patient-level predictions;
  - restricted metadata;
  - credentials.
- Run the privacy scan before any push.
- No paid cloud. No upload of imaging to cloud services (e.g. Colab).
- Do not accept model or dataset terms on the lead's behalf. Do not expose
  credentials.
- Figures from publications must have a verified open licence and a full
  entry in [docs/assets/prostate-mri/IMAGE_CREDITS.md](docs/assets/prostate-mri/IMAGE_CREDITS.md).
  Never present a synthetic image as a clinical example.

## Machine and git

- **Machine:**
  - Windows with Git Bash; `.venv/Scripts/python`.
  - Check the GPU before GPU jobs.
  - Do not stop Ollama or processes you did not start.
  - C: is nearly full, so large files go on D:.
- **Git:**
  - Work on `phase-3-checkpoint`. **Merge into `main` only when the lead
    explicitly asks** (the last merge: D-24.29).
  - Do not modify other students' branches (e.g. `origin/codex-dev`).
  - Do not edit the repository while a queue is launching jobs (D-24.19).

## Writing for this project

- Readers are students (first-year college / grade 11) and radiologists who
  are new to AI.
- Use plain language and define terms.
- Cite primary sources.
- Checkpoint reports have an executive summary, a detailed report and an
  evidence package.
