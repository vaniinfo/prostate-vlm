# Prostate-VLM Student Onboarding Program

This folder takes a new student from little or no background in medical-imaging AI to the point of contributing independently to Prostate-VLM. It is written for high-school students (11th grade and up), and it does not water down the research.

> **Research and education only.** Nothing here, or anywhere in this repository, is intended for diagnosing or treating patients.

## Start here

1. Read the **[Student onboarding guide](STUDENT_ONBOARDING_GUIDE.md)** (~45 min). It covers what the project is, why it matters, and what you will do.
2. Follow **[Your first 30 days](FIRST_30_DAYS.md)** week by week.
3. Use the **[Learning roadmap](LEARNING_ROADMAP.md)** to see the full path, and keep the **[Glossary](GLOSSARY.md)** open.

## Document map

### Orientation

| Document | Purpose |
|---|---|
| [STUDENT_ONBOARDING_GUIDE.md](STUDENT_ONBOARDING_GUIDE.md) | What Prostate-VLM is, Tracks A and B, motivation, your role, ground rules |
| [LEARNING_ROADMAP.md](LEARNING_ROADMAP.md) | Seven learning stages with objectives, time, resources, checkpoints, completion criteria |
| [FIRST_30_DAYS.md](FIRST_30_DAYS.md) | Week-by-week plan for the first month (3–5 h/week) |
| [GLOSSARY.md](GLOSSARY.md) | Plain-language definitions of every technical term, linked to modules |

### Learning modules

| # | Module | Roadmap stage | Est. time |
|---|---|---|---|
| 01 | [Medical imaging](MODULE_01_MEDICAL_IMAGING.md) | 1 Medical foundations | 2 h |
| 02 | [Prostate anatomy and cancer](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md) | 1 Medical foundations | 3 h |
| 03 | [MRI fundamentals](MODULE_03_MRI_FUNDAMENTALS.md) | 1 Medical foundations | 4 h |
| 04 | [Python and PyTorch](MODULE_04_PYTHON_AND_PYTORCH.md) | 2 Programming foundations | 8 h |
| 05 | [Machine learning](MODULE_05_MACHINE_LEARNING.md) | 3 Machine learning | 5 h |
| 06 | [Deep learning and CNNs](MODULE_06_DEEP_LEARNING_AND_CNN.md) | 4 Deep learning & vision | 5 h |
| 07 | [Transformers and VLMs](MODULE_07_TRANSFORMERS_AND_VLMS.md) | 5 Vision-language models | 5 h |
| 08 | [CLIP and contrastive learning](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md) | 5 Vision-language models | 6 h |
| 09 | [Medical image datasets](MODULE_09_MEDICAL_IMAGE_DATASETS.md) | 6 Medical AI research | 4 h |
| 10 | [Research methodology](MODULE_10_RESEARCH_METHODOLOGY.md) | 6 Medical AI research | 4 h |
| 11 | [Evaluation metrics](MODULE_11_EVALUATION_METRICS.md) | 6 Medical AI research | 5 h |
| 12 | [Project architecture](MODULE_12_PROJECT_ARCHITECTURE.md) | 7 Project-specific | 3 h |
| 13 | [Reproducible experiments](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md) | 2 (Git) and 7 | 3 h |
| 14 | [Baselines and fair evaluation](MODULE_14_BASELINES_AND_EVALUATION.md) (Phase 3) | 7 Project-specific | 5 h |
| 15 | [Validation, uncertainty and honest results](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md) (Phase 3, checkpoint 2) | 7 Project-specific | 5 h |

Every module has the same twelve sections: what we are learning · why it matters to Prostate-VLM · prerequisites · conceptual explanation · technical explanation · real project example · visual explanation · common misconceptions · hands-on exercise · knowledge check · further reading · completion criteria.

### Practice and contribution

| Document | Purpose |
|---|---|
| [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md) | 22 exercises (Beginner B1–B6, Intermediate I1–I7, Advanced A1–A6, the project-data exercise P1 "Your first prostate MRI exam", the project-evaluation exercise P2 "Baselines and fair evaluation" and the project-validation exercise P3 "Validation, cross-validation and simple baselines") |
| [exercises/](exercises/) | Starter code and the synthetic data generator [synthetic_prostate.py](exercises/synthetic_prostate.py); P1 starter [phase2_mri_data.py](exercises/phase2_mri_data.py) uses the project's `prostate_vlm.data` package; P2 starter [phase3_evaluation.py](exercises/phase3_evaluation.py) uses `prostate_vlm.evaluation`; P3 starter [phase3_validation.py](exercises/phase3_validation.py) uses `prostate_vlm.training.cv` and `prostate_vlm.evaluation.metrics` |
| [KNOWLEDGE_CHECKS.md](KNOWLEDGE_CHECKS.md) | Per module: 5 multiple-choice, 3 short-answer, 1 application question (Modules 9, 10, 14 and 15: 6, 4 and 1) |
| [CONTRIBUTION_GUIDE.md](CONTRIBUTION_GUIDE.md) | Student roles, exact Git workflow, code and research standards |
| [solutions/](solutions/) | **Instructor-only** exercise solutions and knowledge-check answer key (see note below) |

### Estimated total time

| Part | Hours |
|---|---|
| Core path (modules + core exercises + first contribution) | ~90 |
| Project exercises (P1, P2, P3) | ~8.5 |
| Extension exercises (A1–A6) | ~21 |
| **Full program** | **~110** (plus P1, P2, P3) |

At 3–5 hours per week, that is roughly 4–6 months for the core path. See [LEARNING_ROADMAP.md](LEARNING_ROADMAP.md#time-overview).

## About the synthetic data

Real prostate MRI datasets have licenses and access conditions, must never be committed to Git, and take time to obtain. All exercises therefore run on a **synthetic "phantom" dataset** generated by [exercises/synthetic_prostate.py](exercises/synthetic_prostate.py). It imitates a few *qualitative* properties of biparametric prostate MRI: zones, a lesion that is dark on T2W and ADC, anisotropic voxels, patient metadata, and annotation-derived, report-like text. It is **not medical data**, and no medical conclusions may be drawn from it. Generated files go to `data/synthetic_onboarding/`, which Git ignores.

## About the solutions folder

`solutions/` is intended for mentors. **The repository on GitHub is public**, so anything committed there is readable by anyone, including students. Students are asked not to open it before attempting an exercise (honor system). Mentors who need real separation should keep solutions in a private repository instead; see [solutions/README.md](solutions/README.md).

## Program design principles

- **Project-specific, not generic.** Every concept is connected to prostate MRI and to the Prostate-VLM tracks.
- **Three-level explanations.** An intuition, then the technical definition, then what it means in Prostate-VLM. Simplifications are flagged as such.
- **Honest about the project's state.** Module 12 separates what is implemented in the repository from what is planned. No feature is described as existing before it does.
- **Verified facts.** Dataset descriptions and resource links were checked (see the verification log below).

---

## Maintaining this program

The onboarding material is only useful if it matches the actual code and data. **Treat these documents as part of the codebase.** A pull request that changes one of the items below should update the onboarding docs in the same PR, or open an issue to do so.

| When this changes… | …update these |
|---|---|
| Repository architecture (new package, moved file, renamed class) | [MODULE_12](MODULE_12_PROJECT_ARCHITECTURE.md) (tree, component table, diagram, "last verified" date), this README, any file paths in other modules, [CONTRIBUTION_GUIDE](CONTRIBUTION_GUIDE.md) |
| A planned component is implemented (data loaders, model registry, training, evaluation) | Move it from "[Planned]" to "[Implemented]" in Module 12, and add a real example; update the Stage 7 description in the [roadmap](LEARNING_ROADMAP.md) |
| A new model is evaluated or added | [MODULE_07](MODULE_07_TRANSFORMERS_AND_VLMS.md) (model families and caveats), Module 12 |
| A new dataset is added or access terms change | [MODULE_09](MODULE_09_MEDICAL_IMAGE_DATASETS.md) (dataset table, re-verify date), the [Glossary](GLOSSARY.md) |
| An evaluation metric is added or changed | [MODULE_11](MODULE_11_EVALUATION_METRICS.md), [MODULE_14](MODULE_14_BASELINES_AND_EVALUATION.md), [MODULE_15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md), relevant exercises (P2, P3) |
| The evaluation protocol, cross-validation or a reported result changes | [MODULE_15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md) (fill the `TODO(results)` table only from the experiment registry), exercise P3 |
| Setup commands, dependencies or extras change (`pyproject.toml`) | Module 4 setup section, [CONTRIBUTION_GUIDE](CONTRIBUTION_GUIDE.md), [HANDS_ON_EXERCISES](HANDS_ON_EXERCISES.md) setup, [FIRST_30_DAYS](FIRST_30_DAYS.md) week 2 |
| Config format (`src/prostate_vlm/utils/config.py`) or run directory layout (`src/prostate_vlm/experiments/run.py`) | Module 12, [MODULE_13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md) |
| Research questions or Track B stages (B1/B2/B3) | [Onboarding guide](STUDENT_ONBOARDING_GUIDE.md), [MODULE_10](MODULE_10_RESEARCH_METHODOLOGY.md), [MODULE_08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md) |

**Periodic check (each term, or before new students join):**

- [ ] Run every command in [CONTRIBUTION_GUIDE.md](CONTRIBUTION_GUIDE.md) and [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md) setup on a fresh clone.
- [ ] Run the solution scripts in `solutions/` against freshly generated synthetic data.
- [ ] Run `ruff check docs/onboarding` (the starter and solution files must stay lint-clean).
- [ ] Re-check external links, and dataset access terms in Module 9.
- [ ] Compare Module 12's directory tree with `git ls-files`.
- [ ] Ask the most recent cohort which parts confused them, and fix those first.

## Verification log

| Item | Verified on | How |
|---|---|---|
| Repository structure, classes and functions described in Module 12–13 | 2026-12-21 | Read the source; ran `pytest` (43 passed + 1 skipped without PyTorch; 44 passed with it) and `ruff check .` |
| Synthetic data generator and all exercise solutions | 2026-12-21 | Executed in a separate environment (Python 3.12, CPU-only PyTorch) |
| Dataset facts (PI-CAI, PROSTATEx, PROSTATEx-2, PROMISE12, Prostate158) | 2026-12-21 | Official dataset pages, label repositories and papers. See Module 9 |
| Module 9–10 Phase 1/2 updates (dataset roles, PI-CAI marksheet checks, external test set, approved research plan, evaluation settings) | 2026-12-21 | Project docs in `docs/` (DATASETS, EXTERNAL_DATASET_VERIFICATION, PAIRED_DATA_ASSESSMENT, RESEARCH_QUESTIONS, EXPERIMENTAL_DESIGN, PHASE_1_SUMMARY); counts re-computed from the downloaded `picai_labels` files |
| Exercise P1 (starter and solution) | 2026-12-21 | Both scripts run in the project venv on synthetic phantoms (solution 2–7 s on CPU); `--picai-root` path tested on a PI-CAI-layout folder only, not on real images |
| Module 14 and exercise P2 (starter and solution) | 2026-12-21 | Read `src/prostate_vlm/evaluation/`, `models/cnn3d.py`, `training/`; both scripts run in the project venv on synthetic data (solution 4.5 s, 10.9 s with the CNN part, identical output on re-run); `ruff check` and `ruff format --check` clean. Project numbers taken from aggregate reports (evaluation cohorts v1; annotation text analysis) |
| Module 15, exercise P3 (starter and solution), Module 12 refresh | 2026-12-21 | At commit `9db496e`: read `src/prostate_vlm/training/cv.py`, `evaluation/metrics.py`, `utils/seed.py`; both P3 scripts run in the project venv on synthetic data (solution about 26 s on CPU, needs PyTorch; expected output in HANDS_ON matches a fresh run); `ruff check` and `ruff format --check` clean; `pytest` 150 passed. Project numbers taken from EXPERIMENT_REGISTRY, EVALUATION_PROTOCOL §4, VLM_BENCHMARK_RESULTS, PRETRAINED_ENCODER_VERIFICATION §4, TRACK_B_FEASIBILITY_REVIEW and the aggregate report `reference_analyses_e1_v1.json` (within-tertile AUROCs) |
| External links | 2026-12-21 | HTTP check of every URL. Exceptions: `docs.monai.io` could not be reached from the verification network (DNS failure), so the MONAI GitHub repository is given as well. Radiopaedia, BMJ, RSNA and Zenodo block automated checks but were confirmed to exist. |

← Back to the [repository README](../../README.md)
