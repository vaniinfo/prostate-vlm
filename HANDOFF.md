# Handoff: how to resume

**Last updated:** 2026-12-24 (CST). Read [STATUS.md](STATUS.md) first,
[DECISIONS.md](DECISIONS.md) for what is approved, and
[NEXT_STEPS.md](NEXT_STEPS.md) for the ordered task list.

## Exact resume point

Phase 3, after checkpoint 3. Checkpoint 3 was **approved** (D-24.20).
**Stopped for approval of the external evaluation protocol**
([docs/EXTERNAL_EVALUATION_PROTOCOL.md](docs/EXTERNAL_EVALUATION_PROTOCOL.md)).
No external image has been passed through any model.

Prepared, not run:
- `docs/THRESHOLD_CORRECTION_PROTOCOL.md` (development only, about 9 GPU-h);
- `docs/ENCODER_VLM_BENCHMARK_PREPARATION.md` (waiting for HF access);
- `docs/RESEARCH_LIMITATIONS.md`.

Done and committed earlier:
- the locked configurations (`configs/locks/e1cv_v2_final.lock.json`, D-24.16);
- 12 final refits, each evaluated once on the research test
  (`e1final_v2`, D-24.18);
- 6 official-fold runs (`e1off_v2`, D-24.17, deviation D-24.19).

Report: [docs/checkpoints/PHASE_3_CHECKPOINT_3_REPORT.md](docs/checkpoints/PHASE_3_CHECKPOINT_3_REPORT.md).

**Do not start without approval:** external evaluation, Phase 4, ProViCNet
runs, any threshold or calibration change, or late-fusion promotion.

All reports are deterministic and can be regenerated from local artifacts:
```bash
.venv/Scripts/python -X utf8 scripts/aggregate_cv.py
.venv/Scripts/python -X utf8 scripts/gland_volume_dev_analysis.py
.venv/Scripts/python -X utf8 scripts/lock_final_configs.py --check
.venv/Scripts/python -X utf8 scripts/evaluate_final_test.py      # -> outputs/reports/e1final_v2_test.json
.venv/Scripts/python -X utf8 scripts/official_folds_report.py    # -> outputs/reports/e1off_v2_official_folds.json
```

## Last completed task

- 2026-12-24:
  - Final refits (queue `e1final_v2`, 12 of 12 done, 1.31 GPU-h) and the test
    report.
  - Official folds (queue `e1off_v2`, 6 of 6 done, 3.46 GPU-h) and their report.
  - Registry sections "E1-final protocol v2" and "E1-official protocol v2";
    checkpoint 3 report; evidence in `docs/checkpoints/phase3_cp3_evidence/`.
- Also done: `REFERENCE_STANDARD.md`, `FUTURE_SEQUENCE_FUSION.md` (proposal),
  `TRACK_B_OPTION_B_SUMMARY.md` §13, and `PROVICNET_PROVENANCE_EVIDENCE.md`
  with a draft author email (**not sent**).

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
| Queue status and events | `outputs/queue/<e1cv_v2\|e1final_v2\|e1off_v2>.status.json`, `.events.jsonl`, `.runner.log` |
| Final-config lock (committed) | `configs/locks/e1cv_v2_final.lock.json` |
| Queue spec (committed) | `configs/queues/e1cv_v2.json` |
| CV config (committed) | `configs/cv_cnn3d.yaml` (based on `baseline_cnn3d.yaml`) |
| Folds / cohorts | `data/splits/picai_dev_cv5_v1.json` (sha `038b0d23825d504b`), `data/splits/eval_cohorts_v1.json` |
| Tensor cache | `data/processed/picai/v1_ds2/` (sha256 recorded in `outputs/queue/preflight_e1cv_v2_resume.json`) |
| External lock (committed) | `configs/locks/external_cohorts_v1.lock.json` |
| Aggregate reports | `outputs/reports/*.json` |
| Third-party code and weights (outside the repo) | `D:\hari\_workarea_\vani\third_party\` |

## Decisions requiring approval

1. **External evaluation protocol** (v0.1), including its §11 decisions: seed
   aggregation, volume + CNN, whether the threshold-correction protocol runs
   first, and the reference prevalences.
2. Run the threshold-correction protocol (development only, about 9 GPU-h).
3. ProViCNet: whether to send the drafted author email
   (`docs/PROVICNET_PROVENANCE_EVIDENCE.md`). The agent does not send email.
4. Restore Hugging Face access (the lead's own account) for MedSigLIP and
   Gemma / MedGemma.
5. Track B Option B / `TRACK_B_FEASIBILITY_REVIEW.md`, before any Phase 4 work,
   after the lead has talked with the radiologist (D-24.20).
6. Sequence-fusion study (`docs/FUTURE_SEQUENCE_FUSION.md`), proposal only.
7. Merge to `main` (not authorized; pushing `phase-3-checkpoint` is authorized
   after checks).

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
