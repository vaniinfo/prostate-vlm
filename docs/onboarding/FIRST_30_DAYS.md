# Your First 30 Days

This plan covers your first four weeks at about **3–5 hours per week** (12–20 hours in total). By the end of the month you will:

- understand what Prostate-VLM is trying to do and why;
- be able to open, inspect, and visualize MRI-like volumes in Python;
- have seen a small image model and a small CLIP-style calculation run;
- have made a first, small, reviewed contribution to the repository.

## Read this first: what 30 days can and can't do

The full core curriculum is about 90 hours ([Learning roadmap](LEARNING_ROADMAP.md)). Four weeks at 3–5 hours per week cannot cover all of it, and this plan doesn't pretend to. Instead, it is a **first pass**: for each module it tells you which sections to read now (⭐ **must read**) and which to leave for your second, deeper pass. After day 30 you continue through the roadmap stage by stage.

**People progress at different rates.** Each week has a *minimum* (✅) and a *stretch* (➕) goal. Meeting only the minimum is a perfectly good month. If you fall behind, do not skip ahead. Tell your mentor, and the plan will be adjusted. Typical adjustments:

| If you… | Then… |
|---|---|
| are new to Python | spend Week 2 entirely on Module 4 sections 1–5 and exercise B1–B3. Move B4–B5 to Week 3. |
| already program in Python | do Week 2's stretch goals and start Module 5 early. |
| find biology/MRI hard | keep Module 2–3 open as reference in Weeks 2–4. Ask questions in each check-in. |
| are ahead overall | take an exercise from the extension list in the roadmap (e.g., I7, A2), or, after B4 and I7, the project-data exercise [P1](HANDS_ON_EXERCISES.md#p1--your-first-prostate-mri-exam). After I6, try [Module 14](MODULE_14_BASELINES_AND_EVALUATION.md) section 4.7 (prevalence) and parts 2.1–2.3 of [P2](HANDS_ON_EXERCISES.md#p2--baselines-and-fair-evaluation). After that, [Module 15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md) section 4.4 (why validation scores are too good) pairs well with part 3.2 of [P3](HANDS_ON_EXERCISES.md#p3--validation-cross-validation-and-simple-baselines). |

## Weekly rhythm

- **One mentor check-in per week (15–30 min).** Bring your deliverable and at least one question.
- **A learning log.** Keep a simple document (it doesn't go in the repository) noting what you did each session, what confused you, and what you want to ask. Writing down confusion is a research skill.
- **Knowledge checks** come from [KNOWLEDGE_CHECKS.md](KNOWLEDGE_CHECKS.md). They are for finding gaps, not for grades.

---

## Week 1: Understanding the project

**Goal:** Know what the project is for, the basic anatomy, and what an MRI study contains. Get the repository running.

| Task | Time | What to do |
|---|---|---|
| Onboarding guide | 0.75 h | Read [STUDENT_ONBOARDING_GUIDE.md](STUDENT_ONBOARDING_GUIDE.md) completely. |
| Prostate anatomy & cancer | 1.25 h | [Module 2](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md) ⭐ sections 1, 4, 5.1 (Gleason/ISUP), 5.6 (who says what: imaging vs pathology), 7 and 8. |
| MRI basics | 1.25 h | [Module 3](MODULE_03_MRI_FUNDAMENTALS.md) ⭐ sections 1, 2, 4.1–4.5 (signal, T1/T2, DWI, ADC), 5.4 (volumes, slices, voxels) and 7. [Module 1](MODULE_01_MEDICAL_IMAGING.md) section 4 if time allows. |
| Explore the repository | 0.75 h | Follow the setup steps in [CONTRIBUTION_GUIDE.md](CONTRIBUTION_GUIDE.md): clone, create a virtual environment, `pip install -e ".[dev]"`, run `pytest`. Skim [Module 12](MODULE_12_PROJECT_ARCHITECTURE.md) sections 4.1 and 5.1 (project phases and directory tree). |

**Total:** ~4 h.

**Deliverables**
- ✅ `pytest` runs on your machine. Note the summary line, e.g. "43 passed, 1 skipped" without PyTorch, or "44 passed" with it.
- ✅ A short paragraph in your log: "What is Prostate-VLM, and what are Track A and Track B?"
- ➕ A hand-drawn sketch of an axial prostate slice labelling PZ, TZ, rectum, and bladder location.

**Knowledge checkpoint:** Multiple-choice questions for Modules 2 and 3 in [KNOWLEDGE_CHECKS.md](KNOWLEDGE_CHECKS.md).

**Mentor review point (end of week 1):** A 15-minute conversation. You explain (1) the difference between a PI-RADS score and a biopsy result, and (2) why ADC is useful. Your mentor checks that your environment works and helps with any setup problems.

---

## Week 2: Programming and data

**Goal:** Load, inspect, and visualize MRI-like volumes and their metadata.

| Task | Time | What to do |
|---|---|---|
| Python refresher | 1 h | [Module 4](MODULE_04_PYTHON_AND_PYTORCH.md) ⭐ Python and NumPy sections. Skip what you know. |
| Generate synthetic data | 0.25 h | `pip install -e ".[dev,imaging,viz]" pandas` then `python docs/onboarding/exercises/synthetic_prostate.py --out data/synthetic_onboarding --nifti --mha` |
| NumPy and image loading | 1.5 h | Exercises **B1** (load a case) and **B4** (dimensions, spacing, NIfTI/MHA axis order) in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md). |
| Visualize an MRI volume | 1 h | Exercise **B3**: T2W and ADC slices side by side with a lesion overlay. |
| Dataset metadata | 0.5 h | Exercise **B2**: read `metadata.csv`, count patients with lesions, check PSA by group. |

**Total:** ~4.25 h.

**Deliverables**
- ✅ A figure from B3 showing T2W, ADC, and the lesion overlay for one synthetic case.
- ✅ The printed shape, dtype, and spacing of a volume (B4), with one sentence explaining the physical size of the volume in millimetres.
- ➕ Exercise **B5** (intensity histograms) and **B6** (explain T2W vs ADC).

**Knowledge checkpoint:** Module 4 questions.

**Mentor review point (end of week 2):** Show your B3 figure. Your mentor reviews your code style (variable names, use of `pathlib`) and checks your understanding of array shapes such as `(16, 64, 64)`.

---

## Week 3: Machine learning

**Goal:** Understand how models learn, what a CNN and an embedding are, and how classification is measured.

| Task | Time | What to do |
|---|---|---|
| How models learn | 1.25 h | [Module 5](MODULE_05_MACHINE_LEARNING.md) ⭐ sections 4.1–4.5 (vocabulary, data splits, overfitting, class imbalance) and 5.3 (gradient descent without calculus). |
| CNNs and embeddings | 1.25 h | [Module 6](MODULE_06_DEEP_LEARNING_AND_CNN.md) ⭐ sections 4.1, 4.4 (neurons, embeddings) and 5.1–5.3 (convolution by hand, stride/padding, pooling). |
| Classification metrics | 0.75 h | [Module 11](MODULE_11_EVALUATION_METRICS.md) ⭐ sections 4.1–4.4 (confusion matrix, metrics, the accuracy trap) and 4.6 (AUROC). |
| Baseline demonstration | 0.75 h | Run the tiny CNN example in Module 6, section 5.5. Read and run each line, and write down the shape of the tensor after every layer. |

**Total:** ~4 h.

**Deliverables**
- ✅ In your log: a hand-computed 3×3 convolution on a small patch (as in Module 6), checked with NumPy.
- ✅ A completed confusion-matrix calculation: given TP/FP/TN/FN, compute accuracy, sensitivity, specificity, and precision.
- ➕ Exercise **I1** (logistic regression on metadata) or **I7** (patient-level split with a leakage demonstration).

**Knowledge checkpoint:** Modules 5, 6 and 11 multiple-choice questions.

**Mentor review point (end of week 3):** Explain why a model with 72% accuracy can be useless on data with 28% positives, and what "embedding" means. Agree with your mentor on a **first contribution** for Week 4 (see the options below).

---

## Week 4: Vision-language models and a first contribution

**Goal:** Understand CLIP and contrastive learning, run the toy retrieval calculation, and complete a small contribution.

| Task | Time | What to do |
|---|---|---|
| Transformers & VLM families | 0.75 h | [Module 7](MODULE_07_TRANSFORMERS_AND_VLMS.md) ⭐ sections 4.2–4.5 (tokens, embeddings, attention) and 5.3 (the four model families). |
| CLIP and contrastive learning | 1.5 h | [Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md) ⭐ sections 1–4 and 5.1–5.3 (the numerical toy example, verified in NumPy and PyTorch), plus 6.2–6.3 (text sources and false negatives). |
| Retrieval demonstration | 0.5 h | Run the Module 8 toy-example code (sections 5.2–5.3). Change one text embedding so it matches the wrong image, and observe how the similarity matrix and loss change. |
| First contribution | 1.5–2.5 h | One small task agreed with your mentor (options below), submitted as a pull request following [CONTRIBUTION_GUIDE.md](CONTRIBUTION_GUIDE.md). |

**Total:** ~4.25–5.25 h.

**First-contribution options** (pick one with your mentor; all are real and useful):
1. **Fix or clarify onboarding material.** Anything that confused you in Weeks 1–3 is, by definition, worth improving: a typo, a missing step, an unclear sentence, a broken link.
2. **Add a knowledge-check question** you think tests real understanding, together with its answer sent privately to your mentor.
3. **Improve an exercise**, e.g., add a helpful assertion or a clearer error message to a starter file in [exercises/](exercises/).
4. **Write a one-page paper summary** of one paper from Module 8's further reading (task, data, method, metrics, limitations), for your mentor to review.

**Deliverables**
- ✅ In your log: the Module 8 similarity matrix with the diagonal (positive pairs) highlighted, and one sentence on what the temperature does.
- ✅ Your first pull request opened (merged if review finishes in time).
- ➕ Exercise **I4** (cosine similarity) or **A2** (implement the contrastive loss).

**Knowledge checkpoint:** Modules 7 and 8 multiple-choice questions, plus the Module 8 application question.

**Mentor review point (end of month):** A 30-minute review covering:
- the pull request (code review comments are normal and a sign of a real review);
- your learning log: what was hardest;
- the plan for the next stage of the [roadmap](LEARNING_ROADMAP.md), at your pace (most students continue with Stage 2–3 depth next).

---

## Checklist at day 30

- [ ] I can explain the project's two tracks and how they complement each other.
- [ ] I can explain what T2W and ADC images show, and why imaging findings are not diagnoses.
- [ ] I can load a volume, report its shape and spacing, and display slices.
- [ ] I can compute sensitivity and specificity from a confusion matrix.
- [ ] I can explain what CLIP's shared embedding space and contrastive loss do.
- [ ] I have opened a pull request.
- [ ] I know which roadmap stage I'm working on next.

Any unchecked box is fine. Talk to your mentor about it. That is what the review is for.

← [Learning roadmap](LEARNING_ROADMAP.md) | [README](README.md)
