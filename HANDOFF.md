# Handoff: how to resume

**Last updated:** 2026-12-24 (CST). Read [STATUS.md](STATUS.md) first,
[DECISIONS.md](DECISIONS.md) for what is approved, and
[NEXT_STEPS.md](NEXT_STEPS.md) for the ordered task list.

## Exact resume point

Phase 3, checkpoint 2: **stopped for the lead's review.** The 12 CV runs, the
aggregation, the gland-volume analysis and the locked configurations are done
and committed (registry section "E1-CV protocol v2", D-24.14).

Next, **only after approval:**
1. Final refits with test evaluation, one per locked configuration (12). Each
   reads the channels, seed, epoch, threshold and Platt calibration from its
   CV run:
   ```bash
   .venv/Scripts/python -X utf8 scripts/train_cnn_cv.py final --cv-run outputs/runs/<cv_run_dir> final.evaluate_test=true
   ```
   Register every test look in the registry. Then run the reference analyses
   (biopsy-verified subset, PI-RADS context, gland-volume comparator).
2. Official folds:
   `scripts/train_cnn_cv.py official --epoch 25`.

To regenerate the development reports (deterministic):
```bash
.venv/Scripts/python -X utf8 scripts/aggregate_cv.py
.venv/Scripts/python -X utf8 scripts/gland_volume_dev_analysis.py
```

## Last completed task

- 2026-12-24: all 12 protocol-v2 CV runs finished (queue `e1cv_v2`, every job
  `done`). Then: aggregation, gland-volume analysis, the registry entry with
  the locked configurations, and doc updates (PHASE_3_SUMMARY §6,
  BASELINE_MODELS §7.1, onboarding Module 15 table).

## Interrupted tasks

| Task | State | Folders kept |
|---|---|---|
| T2W+HBV+ADC s42 (1st attempt) | Interrupted at fold 4, epoch 18 | `outputs/runs/20261222-051048_e1cv-cnn3d-t2w-hbv-adc-s42_15779b348bcd`, log `outputs/logs_cv/e1cv-t2w-hbv-adc-s42.log` |
| HBV s42 (1st attempt) | Interrupted at fold 1, epoch 20 | `outputs/runs/20261222-055312_e1cv-cnn3d-hbv-s42_b90c45874d7e`, log `outputs/logs_cv/e1cv-hbv-s42.log` |
| T2W+HBV+ADC s43 (1st attempt) | Interrupted at fold 1, epoch 10 | `outputs/runs/20261222-055320_e1cv-cnn3d-t2w-hbv-adc-s43_2539643bd4f4`, log `outputs/logs_cv/e1cv-t2w-hbv-adc-s43.log` |

All three were restarted on 2026-12-24 as `*.attempt1.log` and completed. Every epoch the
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

1. Approve the locked final configurations (HBV primary; all 12 in the
   registry) before any refit or research-test evaluation.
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
