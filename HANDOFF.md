# Handoff: how to resume

**Last updated:** 2026-12-24 (CST). Read [STATUS.md](STATUS.md) first,
[DECISIONS.md](DECISIONS.md) for what is approved, and
[NEXT_STEPS.md](NEXT_STEPS.md) for the ordered task list.

## Exact resume point

Phase 3, step 3B-2: the 12 protocol-v2 CV runs in queue `e1cv_v2`.

1. Check the queue:
   ```bash
   .venv/Scripts/python -X utf8 scripts/run_queue.py status --spec configs/queues/e1cv_v2.json
   ```
   - `runner_alive=True`: the queue is still working; wait.
   - `runner_alive=False` with jobs `interrupted` or `pending`: run the
     pre-flight check, then restart the runner. It skips finished jobs and
     restarts interrupted ones from the beginning in new folders.
     ```bash
     .venv/Scripts/python -X utf8 scripts/preflight_check.py \
         --reference-run outputs/runs/20261222-051048_e1cv-cnn3d-adc-s42_87c6371e55bd \
         --out outputs/queue/preflight_e1cv_v2_resume.json
     .venv/Scripts/python -X utf8 scripts/run_queue.py run --spec configs/queues/e1cv_v2.json --detach
     ```
     The pre-flight check requires a clean git tree. Commit or set aside
     local changes first, never by stashing while jobs run.
   - All 12 `done`: continue with step 2.
2. Aggregate (development data only), then run the gland-volume analysis:
   ```bash
   .venv/Scripts/python -X utf8 scripts/aggregate_cv.py
   .venv/Scripts/python -X utf8 scripts/gland_volume_dev_analysis.py
   ```
   Outputs: `outputs/reports/e1cv_v2_aggregate.json` and
   `outputs/reports/gland_volume_dev_v2.json`.
3. Write the selection and the locked configurations (per configuration: CV
   run, epoch, threshold, Platt) into
   [docs/EXPERIMENT_REGISTRY.md](docs/EXPERIMENT_REGISTRY.md), commit, and
   **stop for the lead's review**.
4. Only after approval: final refits with test evaluation
   (`scripts/train_cnn_cv.py final --cv-run <dir> final.evaluate_test=true`),
   reference analyses, then the official folds
   (`scripts/train_cnn_cv.py official --epoch <median full-bpMRI epoch>`).

## Last completed task

- CV runs ADC s42 and T2W s42 (2026-12-21).
- 2026-12-24: added the queue and pre-flight tools, the aggregation and
  gland-volume scripts (dry-run checked on the 2 finished runs), Track B
  summary, student handoff and these recovery documents.

## Interrupted tasks

| Task | State | Folders kept |
|---|---|---|
| T2W+HBV+ADC s42 (1st attempt) | Interrupted at fold 4, epoch 18 | `outputs/runs/20261222-051048_e1cv-cnn3d-t2w-hbv-adc-s42_15779b348bcd`, log `outputs/logs_cv/e1cv-t2w-hbv-adc-s42.log` |
| HBV s42 (1st attempt) | Interrupted at fold 1, epoch 20 | `outputs/runs/20261222-055312_e1cv-cnn3d-hbv-s42_b90c45874d7e`, log `outputs/logs_cv/e1cv-hbv-s42.log` |
| T2W+HBV+ADC s43 (1st attempt) | Interrupted at fold 1, epoch 10 | `outputs/runs/20261222-055320_e1cv-cnn3d-t2w-hbv-adc-s43_2539643bd4f4`, log `outputs/logs_cv/e1cv-t2w-hbv-adc-s43.log` |

All three were restarted on 2026-12-24 as `*.attempt1.log`. Every epoch the
old and new attempts share has identical loss and held-out AUROC.

## Relevant locations (all local, git-ignored unless stated)

| What | Where |
|---|---|
| Run folders (config, metadata, OOF predictions, logs) | `outputs/runs/<UTC time>_<name>_<config hash>/` |
| Queue status and events | `outputs/queue/e1cv_v2.status.json`, `e1cv_v2.events.jsonl`, `e1cv_v2.runner.log` |
| Queue spec (committed) | `configs/queues/e1cv_v2.json` |
| CV config (committed) | `configs/cv_cnn3d.yaml` (based on `baseline_cnn3d.yaml`) |
| Folds / cohorts | `data/splits/picai_dev_cv5_v1.json` (sha `038b0d23825d504b`), `data/splits/eval_cohorts_v1.json` |
| Tensor cache | `data/processed/picai/v1_ds2/` (sha256 recorded in `outputs/queue/preflight_e1cv_v2_resume.json`) |
| External lock (committed) | `configs/locks/external_cohorts_v1.lock.json` |
| Aggregate reports | `outputs/reports/*.json` |
| Third-party code and weights (outside the repo) | `D:\hari\_workarea_\vani\third_party\` |

## Decisions requiring approval

1. Approve the locked final configurations before any further research-test
   evaluation. They will be presented at the next checkpoint.
2. Official-fold runs, after the CV selection is approved.
3. ProViCNet: the overlap check failed (PI-CAI/UCLA training use unresolved).
   Either contact the authors first or approve a development-only run with
   every result labelled (see `docs/PROVICNET_PREPARATION.md` §5, §8).
4. Restore Hugging Face access (the lead's own account) for MedSigLIP and
   Gemma / MedGemma.
5. The Track B detailed proposal, before any Phase 4 work.
6. Pushes and merges (each needs explicit approval).

## Research safeguards (always)

- No external data for development; the external evaluation only with
  separate approval; never iterative.
- The research test set (444) is "already observed". It is evaluated only for
  configurations locked from development data and approved by the lead, and
  every look is listed in the registry.
- No ground-truth lesion locations for patient-level detection or crops.
- No label leakage: PI-RADS and pathology-derived text are label proxies.
- Never commit images, weights, split manifests, patient-level predictions,
  restricted metadata or credentials. The repository is public.
- Do not stop Ollama or unidentified processes. Check the GPU before GPU jobs.
  No paid cloud and no cloud upload of imaging.
- Do not modify other students' branches (e.g. `origin/codex-dev`).
