# Handoff: how to resume

**Last updated:** 2026-12-25 (CST). Read [STATUS.md](STATUS.md) first,
[DECISIONS.md](DECISIONS.md) for what is approved, and
[NEXT_STEPS.md](NEXT_STEPS.md) for the ordered task list.

## Exact resume point

Phase 3, **checkpoint 5 delivered; stopped for review**
([docs/checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md](docs/checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md)).

**External evaluation v1 ran once** (D-24.25, D-24.26):
- HBV AUROC 0.579 [0.542, 0.613]; volume 0.613; no pre-declared difference.
- 22 locks in `outputs/locks/`.
- Report in `outputs/reports/external_v1_eval.json`; predictions in
  `outputs/reports/external_v1_predictions.csv` (local only).
- **Do not re-run `evaluate_external.py run`.** It would be a second look.
- The UCLA cohort is reserved for separately pre-specified VLM evaluations.

Done at checkpoint 4 (D-24.20 → D-24.24):
- Threshold-correction nested CV (queue `e1nest_v1`, 36 jobs): HBV → method C,
  full bpMRI → A kept (D-24.24). C is not applied anywhere yet.
- External protocol v0.2 (D-24.22), complete, with §11 preparation status.
  The combined volume + CNN predictor is omitted (D-24.23).
- Draft manifest `configs/locks/external_eval_v1.manifest.json` (committed).
- Encoder/VLM preparation: full-text overlap review, MedSigLIP development-only
  config and adapter, 3E pilot spec and sample (waiting for HF access).

**Also delivered (documentation only, D-24.27, D-24.28):**
- the dataset registry: [docs/DATASET_REGISTRY.md](docs/DATASET_REGISTRY.md),
  edited through the CSV + `scripts/build_dataset_registry.py`;
- UCSF feasibility (UCSF kept **unopened**), dataset comparability and a
  utilization strategy;
- the clinical workflow doc, published figures with credits, and the research
  portfolio;
- [AGENTS.md](AGENTS.md) / [CLAUDE.md](CLAUDE.md) with the standing
  registry-update rule.

Report: [docs/checkpoints/DATASET_FEASIBILITY_REPORT.md](docs/checkpoints/DATASET_FEASIBILITY_REPORT.md).

**Also delivered (documentation only, D-24.30):** reviews R01–R05 initialized
(scoping-stage packages in `docs/research/reviews/R0*/`; full agent search logs
in each `evidence/` folder). Stopped for the lead's review. Registry +6 records.

**Lead decisions D-24.35 (documentation only):**
- S03–S06 are preliminary proposals.
- The central novelty matrix is at
  [docs/research/NOVELTY_VERIFICATION_MATRIX.md](docs/research/NOVELTY_VERIFICATION_MATRIX.md).
- The `.wt/ext` worktree was removed. Its local branch `phase-3-ext-prep` is
  kept; it has no unique commits.
- `main` lags `phase-3-checkpoint` and must not be merged without the lead's
  request.

**Next:** the lead's decisions on the novelty matrix's recommendations to
combine proposals, the checkpoint 5 report, the dataset /
workflow report, the R01–R05 recommendations (scope, merges), the S01 protocol (G0), the S02 protocol (G0) and the S03–S06 proposals.

**Do not start without approval:** any further UCLA look, Phase 4,
ProViCNet runs, any threshold or calibration change, or late-fusion promotion.

All reports are deterministic and can be regenerated from local artifacts:
```bash
.venv/Scripts/python -X utf8 scripts/aggregate_cv.py
.venv/Scripts/python -X utf8 scripts/gland_volume_dev_analysis.py
.venv/Scripts/python -X utf8 scripts/lock_final_configs.py --check
.venv/Scripts/python -X utf8 scripts/evaluate_final_test.py      # -> outputs/reports/e1final_v2_test.json
.venv/Scripts/python -X utf8 scripts/official_folds_report.py    # -> outputs/reports/e1off_v2_official_folds.json
.venv/Scripts/python -X utf8 scripts/threshold_correction_report.py  # -> outputs/reports/threshold_correction_v1.json
.venv/Scripts/python -X utf8 scripts/volume_mask_comparability.py   # -> outputs/reports/volume_mask_comparability_v1.json
.venv/Scripts/python -X utf8 scripts/evaluate_external.py manifest  # -> configs/locks/external_eval_v1.manifest.json
```

## Last completed task

- 2026-12-25 (latest): lead decisions on S03–S06 recorded (D-24.35); full-text
  novelty checks and the central novelty matrix; recovery-document cleanup;
  `.wt/ext` worktree removed. Documentation only; stopped.
- 2026-12-25: S03–S06 proposals (D-24.33), documentation only;
  stopped for review.
- 2026-12-25: S02 benchmark protocol draft v0.1 (D-24.32),
  documentation only; stopped for approval (gate G0). No inference run.
- 2026-12-25: S01 protocol draft v0.1 (D-24.31), documentation only;
  stopped for protocol review (gate G0).
- 2026-12-25: reviews R01–R05 initialized (D-24.30), with
  registry and models.csv corrections (documentation only).
- 2026-12-25 (earlier): dataset registry, UCSF feasibility, comparability,
  utilization strategy, clinical workflow, figures and credits, research
  portfolio, README restructure (documentation only).

- 2026-12-25 (later): method C fold models (`e1fold_v1`, 15/15 bitwise
  identical), final manifest, 22 locks, external evaluation v1 (one run),
  checkpoint 5 report with evidence in `docs/checkpoints/phase3_cp5_evidence/`.
- 2026-12-25: the threshold-correction queue `e1nest_v1` (36 of 36 jobs; about
  18 GPU job-hours) and its report; external preparation; checkpoint 4 report,
  with evidence in `docs/checkpoints/phase3_cp4_evidence/`.
- 2026-12-24: final refits (`e1final_v2`), official folds (`e1off_v2`), and
  checkpoint 3 (approved, D-24.20).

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
| Queue status and events | `outputs/queue/<e1cv_v2\|e1final_v2\|e1off_v2\|e1nest_v1>.status.json`, `.events.jsonl`, `.runner.log` |
| Final-config lock (committed) | `configs/locks/e1cv_v2_final.lock.json` |
| Queue spec (committed) | `configs/queues/e1cv_v2.json` |
| CV config (committed) | `configs/cv_cnn3d.yaml` (based on `baseline_cnn3d.yaml`) |
| Folds / cohorts | `data/splits/picai_dev_cv5_v1.json` (sha `038b0d23825d504b`), `data/splits/eval_cohorts_v1.json` |
| Tensor cache | `data/processed/picai/v1_ds2/` (sha256 recorded in `outputs/queue/preflight_e1cv_v2_resume.json`) |
| External lock (committed) | `configs/locks/external_cohorts_v1.lock.json` |
| Aggregate reports | `outputs/reports/*.json` |
| Third-party code and weights (outside the repo) | `<third_party>/`: a sibling folder next to the repository on the data drive (exact location is machine-specific and kept out of the repo) |

## Decisions requiring approval

1. **Checkpoint 5:** accept the external result as final for the locked CNNs.
1a. **Dataset/workflow report:** accept the registry; UCSF role (unopened);
    PROMIS application; segmentation set; which review + study to start;
    image credits.
2. Next direction: a development-only domain-shift study, the encoder/VLM
   benchmarks, or Phase 4 after the radiologist discussion.
   Physician-discussion summary in report §8.
3. ProViCNet: whether to send the drafted author email
   (`docs/PROVICNET_PROVENANCE_EVIDENCE.md`). The agent does not send email.
4. Restore Hugging Face access (the lead's own account) for MedSigLIP and
   Gemma / MedGemma. Pin the model revisions on first access.
5. Track B Option B, before any Phase 4 work, after the lead has talked with
   the radiologist (D-24.20).
6. Sequence-fusion study (`docs/FUTURE_SEQUENCE_FUSION.md`), proposal only.
6a. Combining proposals (novelty matrix, D-24.35): two reviews (R01 + R05;
    R02 + R03 + R04 comparator question); shared S01/S04 probe harness;
    shared S02/S03 radiologist panel; order S05 → S03 → S06.
7. Merge to `main`: done on 2026-12-25 at the lead's request (D-24.29, D-24.34);
   D-24.35 says do not merge now.
   Each future merge needs the lead's explicit approval; pushing
   `phase-3-checkpoint` is authorized after checks.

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
- UCSF ProstateMR stays unopened (no access request or download) until its
  role and protocol are approved. Keep the dataset registry current
  (AGENTS.md).
