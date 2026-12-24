# Decisions log

Approved methodological and technical decisions, newest first. Each entry
gives the date, who decided, the decision and the reason. Detailed rules live
in the linked documents; this file is the index. No patient-level information.

"Lead" = the project lead (approvals given in review documents). "Recorded by
the coding agent" = an operational detail written down **before** the results
it affects existed, so it could not be tuned on them.

## 2026-12-24

| # | Decision | By | Rationale |
|---|---|---|---|
| D-24.1 | Restart the 10 unfinished protocol-v2 CV runs from the beginning (no resumption support). Keep the completed ADC-s42 and T2W-s42 runs and all partial folders and logs. No change to architecture, hyperparameters, preprocessing or splits. | Lead | Finish the pre-declared 3B-2 design. Restarted runs are bitwise reproducible, so a restart is equivalent to an uninterrupted run. |
| D-24.2 | GPU jobs run through `scripts/run_queue.py` (spec `configs/queues/e1cv_v2.json`, 3 in parallel, starts a job only if ≥ 4 GB GPU memory is free) after `scripts/preflight_check.py` passes. The queue status is machine-readable in `outputs/queue/`. | Lead (requirement); implemented by the coding agent | The previous queue died with its session and left no record. The new runner is detached, skips finished jobs and never overwrites logs or run folders. |
| D-24.3 | **Tolerance rule, operational detail.** "Seed-to-seed SD" in EVALUATION_PROTOCOL §4.3.5 is the **larger** of the two compared configurations' sample SDs (ddof = 1, n = 3 seeds) of the CV mean per-fold AUROC. | Recorded by the coding agent before aggregation | The protocol did not say whose SD. Taking the larger one is conservative: it makes it harder to move away from the pre-declared full bpMRI set. |
| D-24.4 | **Gland-volume incremental-value analysis, operational details.** Scored out of fold on the same 5 development folds. Logistic regression with C = 1e6 (effectively unpenalized), features standardized on the 4 training folds. Arms: [volume], [CNN OOF logit] and [volume + CNN OOF logit]. Primary scale is raw volume; log-volume is a labelled sensitivity analysis. | Recorded by the coding agent before aggregation | Pins the degrees of freedom of the pre-declared analysis (3B-2 plan, gland-volume comparator item 3) before the multi-seed results are seen. |
| D-24.5 | Newly added gland-volume analyses are **exploratory**: paired-bootstrap CI of the gain, nested-LR test, Spearman within label class, combined-model AUROC within tertiles, and positives vs biopsied / unbiopsied negatives. Association with volume is not to be read as a shortcut. | Lead | Keeps the pre-declared and the post-hoc analyses apart. |
| D-24.6 | No further research-test evaluation until the lead approves the locked configurations. The 444-patient test set is described as "already observed". The external evaluation stays prohibited. | Lead | Test-set reuse leaks information; the external evaluation must not become iterative. |
| D-24.7 | Official PI-CAI folds run only after the CV selection is approved. They are kept separate from the research split, with no leaderboard equivalence claims. | Lead | Different protocol and cohort; its validation folds contain research-test patients. |
| D-24.8 | ProViCNet: approved for preparation (licence for code and weights, code review, pinned revisions, checksums, overlap, preprocessing). Development-only frozen-encoder experiments may follow if the checks pass. Prefer a reviewed local checkout over `torch.hub` remote code. | Lead | Prostate-specific encoder with PI-CAI and UCLA reported as excluded from its training. |
| D-24.8a | ProViCNet preparation result: checks 1–4, 6 and 7 pass; **check 5 (dataset overlap) is BLOCKED**. Released code (`read_data.prep_for_training`) and checkpoint names (`…_All_…`, `AllDataset…`) suggest PI-CAI `inner_train` and UCLA `train` may have been used for training, contradicting the paper. So the development-only experiment authorized "if these checks pass" was **not started**. Weights are downloaded and verified outside the repo; nothing was loaded. | Coding agent, applying D-24.8 | If PI-CAI was in its training data, even development-CV probes would be optimistic, and UCLA could not serve as an independent external test. |
| D-24.9 | ProFound: **deferred**. Do not download or execute its weights. It is kept as a literature comparator. | Lead | Its weights have no licence, and PI-CAI is confirmed in its pretraining. |
| D-24.10 | MedSigLIP, Gemma 3 4B and MedGemma 1.5 4B wait until the lead restores Hugging Face access. The coding agent never accepts licence terms and never logs tokens. | Lead | The licence terms are personal, and the stored token is invalid. |
| D-24.11 | Track B: **provisionally revise (Option B)**, not abandon. No Phase 4 training; a detailed proposal goes to review first. | Lead | See [docs/TRACK_B_OPTION_B_SUMMARY.md](docs/TRACK_B_OPTION_B_SUMMARY.md). |
| D-24.12 | The branch `origin/codex-dev` belongs to another student and is not to be modified, rebased, force-pushed or deleted. Coordination goes through [docs/STUDENT_HANDOFF_PROTOCOL_V2.md](docs/STUDENT_HANDOFF_PROTOCOL_V2.md). No PI-CAI imaging goes to Colab or any cloud service. | Lead | Multi-student coordination and data governance. |
| D-24.14 | **3B-2 selection (pre-declared rule applied):** the primary input is **HBV**. Its CV mean fold AUROC is 0.727 ± 0.009 vs 0.703 ± 0.009 for full bpMRI. The margin of 0.025 exceeds the tolerance of 0.0095. All 12 configurations (CV run, epoch, threshold, Platt) are locked in EXPERIMENT_REGISTRY. The official-fold epoch is 25. **Awaiting the lead's approval** before any refit or test evaluation. | Rule pre-declared by the lead; applied by the coding agent | Development CV only. The v1 test results (HBV lowest) were not used. |
| D-24.15 | Late fusion (mean of single-sequence logits) is better than early fusion on development OOF (≈ 0.73 vs 0.69), but it stays **exploratory** and is not selected. Promoting it would need a new pre-declaration and lead approval. | Coding agent, applying D-22.2 | Late fusion was declared exploratory before the results. |
| D-24.13 | Root recovery documents (STATUS, HANDOFF, DECISIONS, NEXT_STEPS) are kept current at every checkpoint. Work continues on `phase-3-checkpoint`; no merge to `main` yet. | Lead | Sessions can stop unexpectedly. |

## 2026-12-22

| # | Decision | By | Rationale |
|---|---|---|---|
| D-22.1 | Protocol v2: development-only 5-fold patient-level CV within research train + val (`picai_dev_cv5_v1`, sha `038b0d23825d504b`). The epoch is the argmax of the 3-epoch moving average of the mean fold AUROC. Platt scaling and the sensitivity-0.90 threshold come from pooled OOF, with threshold transfer and cross-fitted calibration. The final refit stops at the selected epoch. 5 folds were chosen, not 3. | Lead approved; designed by the coding agent | v1 selected on 148 patients (42 positive), which is optimistic, and the test set had been observed. See [docs/EVALUATION_PROTOCOL.md](docs/EVALUATION_PROTOCOL.md) §4. |
| D-22.2 | 3B-2 design: 4 inputs × seeds 42/43/44. Primary comparison: full bpMRI vs each single sequence. Each of the 12 configurations is refitted and evaluated once on test, but test results are never used to choose between them. Late fusion is exploratory. No hyperparameter search. | Lead | [docs/PHASE_3_EXPERIMENT_PLAN.md](docs/PHASE_3_EXPERIMENT_PLAN.md) 3B-2 |
| D-22.3 | Reference-standard analyses (biopsy-verified subset, max PI-RADS as context) and the gland-volume comparator (DeLong, within-tertile AUROC, incremental value) are pre-declared for every v2 result. | Lead | Part of the reference standard is the MRI read; gland volume alone reaches 0.688 on test. |
| D-22.4 | External cohort definitions locked as hashes and counts in `configs/locks/external_cohorts_v1.lock.json`: primary n = 750, secondary 793, 90-day 711, 365-day 771. Primary is the 180-day window; 90- and 365-day are sensitivity analyses. | Lead | The cohort definition must be fixed before any model evaluation. |
| D-22.5 | Official-fold stage: epoch fixed to the median of the full-bpMRI CV-selected epochs; threshold-free metrics only. | Lead | Nothing is tuned on official folds. |
| D-22.6 | CLIP benchmark `clip-bench-v1` frozen before evaluation: prompts, gland-mask slice selection, aggregation and probe C chosen on development folds only. | Lead | Prompts and aggregation must not be tuned on test. |
| D-22.7 | The failed PI-CAI exam stays excluded and is kept as a regression case. The partly covered exams are documented, not excluded. "No csPCa" is kept distinct from "no cancer". | Lead | Phase 2 follow-ups. |

## 2026-12-21 and earlier

| # | Decision | By | Rationale |
|---|---|---|---|
| D-21.1 | Licence Apache-2.0; public repository. Never commit images, weights, split manifests, patient-level predictions or credentials. | Lead | Governance. |
| D-21.2 | PI-CAI annotation-derived text is called "annotation-derived clinical text", never "reports". | Lead | It is generated from annotations, not written by radiologists. |
| D-21.3 | Check the GPU before every GPU job. Never stop Ollama or unidentified processes. No paid cloud without approval. | Lead | Shared workstation. |
