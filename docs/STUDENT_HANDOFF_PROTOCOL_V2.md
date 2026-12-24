# Student handoff: working with evaluation protocol v2

Status: 2026-12-24. Written for student contributors. It summarises rules that
are defined in full in [EVALUATION_PROTOCOL.md](EVALUATION_PROTOCOL.md) §4,
[PHASE_3_EXPERIMENT_PLAN.md](PHASE_3_EXPERIMENT_PLAN.md) §3B-2 and
[onboarding Module 15](onboarding/MODULE_15_VALIDATION_AND_HONEST_RESULTS.md).
If this note and those documents ever disagree, those documents win.

**Why this note exists.** `main` (commit `7b29e62`) predates protocol v2. The
protocol-v2 code, the cohorts it uses and the rules below live on the branch
`phase-3-checkpoint`. Work that started from `main` was correct for the rules
of that time. It just needs to move to the new protocol. This applies to
everyone's work, including the lead's own E1 runs.

---

## 1. Why protocol v1 is outdated

Protocol v1 (`run_baseline` in `src/prostate_vlm/training/baseline.py`,
`scripts/train_cnn_baseline.py`, `configs/baseline_cnn3d.yaml`) works like this:
train on `picai_research_train`, pick the best epoch, calibration and threshold
on `picai_research_val`, then evaluate `picai_research_test`.

Three problems showed up:

1. **Selection on a small split is optimistic.** `picai_research_val` has 148
   patients and only 42 positives. Picking the highest point of a noisy
   AUROC curve on so few positives overestimates performance. For E1-a the
   validation AUROC at the chosen epoch was 0.789, but the test AUROC was
   0.701. The threshold chosen for sensitivity ≥ 0.90 gave 0.84–0.92 on test.
2. **The research test set has already been looked at.** The four E1 runs
   (checkpoint 1) evaluated `picai_research_test` (444 patients). It can no
   longer be called "untouched" (EVALUATION_PROTOCOL.md §4.5).
3. **Seed variability was not measured.** Each E1 result is a single
   training seed. We could not tell how much of a difference between inputs
   was real and how much was luck of initialisation.

v1 results stay in the registry, labelled "protocol v1". Nobody deletes or
overwrites them. `run_baseline` is kept unchanged so they stay reproducible.
But **new experiments should not use `run_baseline`**.

## 2. How to use protocol v2

**Idea.** Selection uses 5-fold, patient-level cross-validation (CV) over the
whole development pool (research train + val = 1,031 patients, 292
positives). Every patient is held out exactly once, so all 292 positives inform
the selection, not just 42. The test patients are never in the pool (checked
in code). The folds (`picai_dev_cv5_v1`, sha `038b0d23825d504b`) are the same
for every seed, input and model, so comparisons are paired.

**Stages** (all via `scripts/train_cnn_cv.py`, config `configs/cv_cnn3d.yaml`):

| Stage | Command (from the repository root) | What it produces |
|---|---|---|
| `cv` (selection) | `.venv/Scripts/python scripts/train_cnn_cv.py cv --config configs/cv_cnn3d.yaml data.channels=[ADC] seed=43 experiment.name=e1cv-cnn3d-adc-s43` | `outputs/runs/<run_id>/` with `config.yaml`, `metadata.json`, `environment.json`, `metrics.jsonl` and `results/results.json`: per-fold AUROC for every epoch, the selected epoch (3-epoch moving average of mean fold AUROC), Platt calibration and the sensitivity-0.90 threshold on pooled out-of-fold scores, threshold transfer and cross-fitted calibration. No test or external data are touched. |
| `final` (refit) | `.venv/Scripts/python scripts/train_cnn_cv.py final --cv-run outputs/runs/<cv_run_id>` | One model trained on the whole development pool, stopped at the CV-selected epoch, using the CV calibration and threshold unchanged. Reads channels, seed and config from the CV run, so the two stages cannot drift apart. Only `final.evaluate_test` and `experiment.name` may be overridden. |
| `official` (public PI-CAI folds) | `.venv/Scripts/python scripts/train_cnn_cv.py official --epoch <e> experiment.name=e1off-...` | Threshold-free metrics on the public PI-CAI folds, with the epoch fixed from the research CV. A separate protocol: never pooled with research results. |

**Config overrides** are `key=value` pairs after the stage, for example
`data.channels=[T2W,HBV,ADC]`, `seed=44`, `experiment.name=...`. The
pre-declared Phase 3 runs change only the inputs and seed. Do not change
architecture, hyperparameters, preprocessing or folds without an approved,
recorded decision.

**Queue and pre-flight checks** (for batches of GPU runs; added in local
commit `66c4bcb`, available to students once the lead pushes it):

```bash
.venv/Scripts/python scripts/preflight_check.py --reference-run outputs/runs/<completed cv run> \
    --out outputs/queue/preflight_<name>.json      # read-only: git tree, fold/cohort hashes, GPU, RAM, disk
.venv/Scripts/python scripts/run_queue.py status --spec configs/queues/e1cv_v2.json
.venv/Scripts/python scripts/run_queue.py run    --spec configs/queues/e1cv_v2.json --detach
```

The queue skips jobs that already have `results/results.json`. It keeps
interrupted run folders and writes a new log per attempt. It waits for free
GPU memory rather than stopping other programs. It writes a status file to
`outputs/queue/`. Only the lead runs the shared queue on the project GPU.

**The ordering rule (most important).**

1. Run the `cv` stage for every configuration.
2. Write the selection (configuration, epoch, threshold) into
   [EXPERIMENT_REGISTRY.md](EXPERIMENT_REGISTRY.md) and **commit it**.
3. Only then may a `final` refit be evaluated on test.

`final.evaluate_test` defaults to `false` in `configs/cv_cnn3d.yaml`. Setting
it to `true` is a decision for the project lead, not a run option. The example
in the script's docstring shows the syntax only; it is not permission.

## 3. Why the research test set must not be evaluated repeatedly

- **Every look leaks information.** If you look at test results and then
  change something (an input, an epoch, a threshold, a prompt), the test set
  has become part of model selection. After a few rounds the test number is
  as optimistic as the validation number was.
- **It has already been looked at once** (E1, v1). That is why from v2 on it
  is used only to *report* configurations chosen by CV, never to *choose*
  between them. Each test evaluation is listed in the registry, so the number
  of looks is visible.
- **Future looks happen only after the lead approves a locked configuration**,
  recorded in the registry and committed first (§2).
- **External cohort (Prostate-MRI-US-Biopsy).** The cohort definitions were
  locked on 2026-12-22 (`configs/locks/external_cohorts_v1.lock.json`, hashes
  and counts only; see [EXTERNAL_COHORT_VALIDATION.md](EXTERNAL_COHORT_VALIDATION.md)
  §7). External data are never used for training, tuning, thresholds,
  preprocessing or cohort choices. An external evaluation needs separate
  approval and a write-once protocol lock (`lock_external_protocol`, checked by
  `require_external_lock`; EVALUATION_PROTOCOL.md §9). No external
  evaluation has been run yet.

## 4. Why imaging data stay local unless separately approved

- **Licences and governance.** PI-CAI public is CC BY-NC 4.0. The external
  collection comes from TCIA under its own terms. Every user obtains the data
  from the official source and accepts the terms personally. Images, masks
  and derived per-patient files must not be redistributed: preprocessed
  arrays (`images.npy`), cohort and fold files with patient or exam keys, and
  per-exam predictions ([LICENSING.md](LICENSING.md) §4).
- **The repository is public.** Anything committed or pushed is visible to
  everyone, and stays in Git history even if it is deleted later.
- **No uploads to cloud services.** This means no Google Colab, Google Drive,
  online notebooks, chatbots or hosted AI tools for PI-CAI or external imaging,
  derived arrays, split files or predictions, unless the lead gives separate,
  explicit approval. The project trains on the local GPU.
- **What can be shared:** code, configs, tests, documentation, synthetic data
  generated by project code, and aggregate results (counts, AUROC with CIs)
  that the lead has approved for the registry. Notebooks are committed with
  outputs cleared.
- **What stays local:** everything under `data/` and `outputs/` (both
  git-ignored), checkpoints (`*.pt`; [LICENSING.md](LICENSING.md) §5), and
  anything with patient or exam identifiers.

## 5. Shared evaluation components: reuse, do not re-implement

Using the same components is what makes results from different students
comparable. If something is missing, extend the shared module in a PR.

| Need | Use | Path |
|---|---|---|
| Cohorts and their hashes | `load_cohorts` (verifies hashes), `check_same_cohort`, `Cohort.content_hash()` | `src/prostate_vlm/evaluation/cohorts.py` |
| External locks | `verify_cohort_definition`, `lock_external_protocol`, `require_external_lock` | same file; `configs/locks/` |
| CV folds | `load_folds` (verifies its own hash), `folds_hash`; fold file `data/splits/picai_dev_cv5_v1.json` (local) made once by `scripts/make_cv_folds.py` | `src/prostate_vlm/training/cv.py` |
| Selection, threshold, calibration | `select_epoch`, `threshold_transfer`, `crossfit_calibration`; `platt` | `src/prostate_vlm/training/cv.py`, `src/prostate_vlm/training/baseline.py` |
| Metrics and CIs | `auroc`, `auprc`, `brier`, `threshold_metrics`, `threshold_for_sensitivity`, `threshold_for_specificity`, `threshold_youden`, `calibration_curve`, `bootstrap` (patient-level), `paired_bootstrap_difference`, `delong_test`, `classification_report` | `src/prostate_vlm/evaluation/metrics.py` |
| Run records | `ExperimentRun.create` (config, git commit, seed, metrics, results) and `collect_environment` | `src/prostate_vlm/experiments/run.py`, `src/prostate_vlm/utils/environment.py` |
| Configs | `load_config` (`_base_` inheritance, `${env:...}` paths, overrides) | `src/prostate_vlm/utils/config.py` |
| Comparisons | paired comparison on identical cohorts | `scripts/summarize_runs.py` |
| Reference analyses | biopsy-verified subset, PI-RADS comparator, gland-volume comparator and tertiles | `scripts/reference_analyses.py` |
| Labels and provenance | `label_provenance`, PI-RADS kept separate from pathology | `src/prostate_vlm/data/contract.py`, [DATA_CONTRACT.md](DATA_CONTRACT.md) |
| Record of results | one entry per finished experiment, aggregate numbers only | [EXPERIMENT_REGISTRY.md](EXPERIMENT_REGISTRY.md) |

Exercise P3 (`docs/onboarding/exercises/phase3_validation.py`) practises
`make_folds`, `select_epoch` and `threshold_transfer` on synthetic data.

## 6. How student contributions are integrated

1. **Branch from the current `phase-3-checkpoint`, not `main`**, for now:
   `git fetch origin` then `git switch -c feat/<topic> origin/phase-3-checkpoint`.
   This temporarily replaces step 1 of the
   [Contribution Guide](onboarding/CONTRIBUTION_GUIDE.md) §4 until Phase 3 is
   merged into `main`.
2. **Small PRs**, one topic each, opened against `phase-3-checkpoint`.
3. **Checks before every push** (the same checks CI runs):
   ```bash
   .venv/Scripts/python -m pytest -q
   .venv/Scripts/ruff check src scripts tests
   .venv/Scripts/ruff format --check src scripts tests
   ```
   Add tests for new behaviour. Never weaken a test to make it pass.
4. **Privacy check before every push.** Read `git status` and `git diff`, and
   add files by name. No images, arrays, split or cohort files, per-exam
   predictions, weights, credentials or notebook outputs.
   `tests/test_repo_hygiene.py` helps, but you are responsible for what you add.
5. **Experiments are registered.** Add your configuration and aggregate
   results to [EXPERIMENT_REGISTRY.md](EXPERIMENT_REGISTRY.md), with the git
   commit, seed, cohort and fold hashes.
6. **The project lead reviews and merges.** Nobody force-pushes or rewrites
   someone else's branch.

## 7. Proposal: updating the `codex-dev` Colab notebook

`origin/codex-dev` adds `AGENTS.md` and `notebooks/colab_cnn_baseline.ipynb`.
The notebook is carefully written: outputs are cleared, it prints no patient
or exam keys, it states that test results must not be used for tuning, and it
reuses the repository's modules instead of copying them. Its only problem is
timing: it was built on `main`, so it calls the v1 trainer `run_baseline`,
which selects on the 148-patient validation split and evaluates the research
test set. It also targets Colab and optionally Google Drive.

A possible path, for the lead to discuss with the student (it is the student's
branch; nobody else changes it):

1. Rebase (or recreate) the branch on top of `phase-3-checkpoint`.
2. Swap `run_baseline` for the v2 `cv` stage (`run_cv`, or simply call
   `scripts/train_cnn_cv.py cv` with overrides) and `configs/cv_cnn3d.yaml`.
   Plot `per_fold_auroc_by_epoch` and `smoothed_mean_fold_auroc_by_epoch`
   from `results/results.json` instead of validation AUROC.
3. Remove all test evaluation from the notebook. The `final` stage and test
   reporting stay with the lead's approved workflow.
4. Make it a local notebook: drop the `git clone` / Colab install / Drive
   cells, and read `PROSTATE_VLM_DATA_ROOT` and `PROSTATE_VLM_OUTPUT_ROOT` from
   the local environment. A Colab variant could exist only for synthetic data
   (for example `src/prostate_vlm/data/synthetic.py`) as a teaching demo.
5. Update the scope text: on `phase-3-checkpoint` a CLIP benchmark exists
   (`scripts/run_clip_benchmark.py`, [VLM_BENCHMARK_RESULTS.md](VLM_BENCHMARK_RESULTS.md)).
   The notebook's note that no CLIP implementation exists was true on `main`.
6. Keep outputs cleared, run the checks in §6, and open a PR against
   `phase-3-checkpoint`.
