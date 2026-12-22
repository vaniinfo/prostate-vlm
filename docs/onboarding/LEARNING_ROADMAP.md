# Learning Roadmap

This roadmap arranges the Prostate-VLM curriculum into **seven stages**. Each stage builds on the ones before it. Within each stage, the modules teach concepts, and the [hands-on exercises](HANDS_ON_EXERCISES.md) make you use them.

```mermaid
flowchart TD
    S1["Stage 1<br/>Medical foundations<br/>M01–M03"] --> S2["Stage 2<br/>Programming foundations<br/>M04 + Git (M13)"]
    S2 --> S3["Stage 3<br/>Machine learning<br/>M05"]
    S3 --> S4["Stage 4<br/>Deep learning & vision<br/>M06"]
    S4 --> S5["Stage 5<br/>Vision-language models<br/>M07–M08"]
    S5 --> S6["Stage 6<br/>Medical AI research<br/>M09–M11"]
    S6 --> S7["Stage 7<br/>Project-specific training<br/>M12–M15"]
    S2 -. "can already contribute:<br/>docs, dataset exploration,<br/>visualization" .-> C(("First<br/>contributions"))
    S7 --> C2(("Supervised project<br/>contribution"))
```

*The diagram shows the stage order. Useful contributions start after Stage 2, not only at the end.*

## How to use this roadmap

- **Time estimates assume a student new to the topic.** Count them in focused hours, at roughly 3–5 hours per week. If you already know Python, Stage 2 goes much faster. If biology is new to you, Stage 1 takes longer. Both are fine.
- **"Core" vs "extension".** Each stage lists core work, which is required to move on, and extension work, which deepens skill and is recommended before contributing in that area.
- **No calculus required to start contributing.** Gradient-based learning is explained intuitively in Module 5. The optional calculus view is clearly marked.
- **Checkpoints** are short conversations or quizzes with your mentor, using the questions in [KNOWLEDGE_CHECKS.md](KNOWLEDGE_CHECKS.md). They exist to find gaps early. They are not grades.
- Unfamiliar word? Check the [Glossary](GLOSSARY.md).

## Time overview

| Stage | Modules | Core hours | Extension hours | Can contribute to… |
|---|---|---|---|---|
| 1. Medical foundations | M01, M02, M03 | ~10 | — | Literature notes (with help) |
| 2. Programming foundations | M04, M13 (Git parts) | ~14 | — | Documentation, dataset exploration, visualization |
| 3. Machine learning | M05 | ~8 | — | Simple analyses of metadata |
| 4. Deep learning & vision | M06 | ~9 | A5 (~3) | Preprocessing, embedding visualization |
| 5. Vision-language models | M07, M08 | ~14 | A1–A4 (~14) | Track A model runs, paper summaries |
| 6. Medical AI research | M09, M10, M11 | ~15 | A6 (~4), P1 (~2.5) | Evaluation and statistics, data QA |
| 7. Project-specific training | M12, M13, M14, M15 | ~20 | P2 (~3), P3 (~3) | Supervised code contributions, Phase 3 evaluations and baselines, cross-validated experiments |
| **Total** | 15 modules | **~90** | **~21** (plus P1, P2, P3) | |

At 3–5 hours per week, the core path takes roughly **4–6 months**. [FIRST_30_DAYS.md](FIRST_30_DAYS.md) describes a lighter first pass through the essentials, so you are oriented and making a small contribution within a month. You then return to each module in depth.

---

## Stage 1: Medical foundations

**Modules:** [M01 Medical imaging](MODULE_01_MEDICAL_IMAGING.md) · [M02 Prostate anatomy and cancer](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md) · [M03 MRI fundamentals](MODULE_03_MRI_FUNDAMENTALS.md)

**Learning objectives.** By the end you can:
- Name the main imaging modalities and explain why MRI is used for the prostate.
- Locate the peripheral zone, transition zone, central zone, and anterior fibromuscular stroma, and explain why zone matters.
- Distinguish an imaging finding (e.g., "PI-RADS 4") from a pathological diagnosis (e.g., "ISUP Grade Group 2 on biopsy").
- Explain what T1W, T2W, DWI, ADC, and DCE images show, and why they are complementary.
- Describe an MRI study as a set of 3D volumes made of voxels with a physical spacing.

**Required concepts:** human anatomy relevant to prostate MRI (bladder, rectum, urethra, seminal vesicles); prostate zonal anatomy; prostate cancer basics; Gleason score and ISUP Grade Groups; PSA; biopsy and histopathology; MRI physics at a conceptual level; T1-weighted vs T2-weighted imaging; diffusion-weighted imaging; ADC maps; multiparametric (mpMRI) vs biparametric (bpMRI) MRI; PI-RADS.

**Estimated time:** ~10 h (M01 2 h, M02 3 h, M03 4 h, exercise B6 1 h).

**Recommended resources:**
- [NIBIB: Magnetic Resonance Imaging](https://www.nibib.nih.gov/science-education/science-topics/magnetic-resonance-imaging-mri): a plain-language explanation of how MRI works and its safety. Read it before Module 3.
- [National Cancer Institute: Prostate cancer](https://www.cancer.gov/types/prostate): authoritative background on prostate cancer, PSA testing, and diagnosis.
- [MRI Questions (mriquestions.com)](https://mriquestions.com/index.html): short Q&A pages on MRI physics. Use the T1/T2 and diffusion sections as a reference when Module 3 is too brief.
- [ACR PI-RADS page](https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/PI-RADS): the official home of the PI-RADS standard. Skim it to see how radiologists score findings.
- [Radiopaedia: Zonal anatomy of the prostate](https://radiopaedia.org/articles/zonal-anatomy-of-the-prostate): labelled anatomy for comparing with Module 2's diagrams.

**Hands-on activity:** Exercise **B6** (explain T2W vs ADC using the synthetic phantom images), plus the in-module activities.

**Knowledge checkpoint:** Answer the Module 1–3 questions in [KNOWLEDGE_CHECKS.md](KNOWLEDGE_CHECKS.md), then do a 15-minute conversation with your mentor. You explain the prostate MRI study diagram from Module 3 in your own words.

**Completion criteria:**
- [ ] You can explain, without notes, what prostate MRI is and what information T2W and ADC contain.
- [ ] You can state why a PI-RADS score is not a diagnosis.
- [ ] Score ≥ 4/5 on the multiple-choice questions of each of Modules 1–3, and give acceptable short answers.

---

## Stage 2: Programming foundations

**Modules:** [M04 Python and PyTorch](MODULE_04_PYTHON_AND_PYTORCH.md), plus the Git and environment sections of [M13 Reproducible experiments](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md).

**Learning objectives.** By the end you can:
- Set up a Python virtual environment and install the project in editable mode.
- Use variables, data types, functions, and classes, and read type hints in project code.
- Manipulate 3D image arrays with NumPy, including slicing, masking, and statistics.
- Read and summarize tabular metadata with pandas.
- Visualize MRI slices and masks with Matplotlib.
- Load medical image files (NIfTI, MHA) and handle their axis-order differences correctly.
- Clone the repository, create a branch, commit, and run the tests.

**Required concepts:** Python variables and data types; functions; classes; NumPy; pandas; Matplotlib; image loading (SimpleITK, NiBabel); file handling with `pathlib`; virtual environments; Git and GitHub.

**Estimated time:** ~14 h (M04 8 h, B1–B5 5 h, Git sections of M13 ~1.5 h). Experienced programmers: 4–6 h.

**Recommended resources:**
- [The Python Tutorial](https://docs.python.org/3/tutorial/): the official tutorial. Sections 3–9 cover everything Stage 2 assumes.
- [NumPy: the absolute basics for beginners](https://numpy.org/doc/stable/user/absolute_beginners.html): array creation, shape, indexing, and reductions.
- [pandas: 10 minutes to pandas](https://pandas.pydata.org/docs/user_guide/10min.html): DataFrames, selection, and `groupby`.
- [Matplotlib quick start](https://matplotlib.org/stable/users/explain/quick_start.html): figures, axes, and `imshow`.
- [SimpleITK Notebooks](https://simpleitk.org/SimpleITK-Notebooks/): medical image I/O, spacing, and orientation, with runnable examples.
- [NiBabel getting started](https://nipy.org/nibabel/gettingstarted.html): loading NIfTI files and the meaning of the affine.
- [Pro Git book](https://git-scm.com/book/en/v2): chapters 1–3 cover commits and branches.
- [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow): the branch → pull request → review → merge cycle we use.

**Hands-on activity:** Exercises **B1–B5** on the synthetic dataset. Load a case, read metadata, display slices, identify dimensions and spacing, and plot intensity histograms.

**Knowledge checkpoint:** Module 4 and Module 13 questions in [KNOWLEDGE_CHECKS.md](KNOWLEDGE_CHECKS.md). Your mentor reviews your B3 figure and your first practice pull request.

**Completion criteria:**
- [ ] `pytest` passes on your machine in your own virtual environment.
- [ ] You can display a T2W slice and ADC slice side by side with a lesion-mask overlay.
- [ ] You can explain why a SimpleITK array is ordered (z, y, x) while its spacing is (x, y, z).
- [ ] You have opened at least one pull request. A documentation typo fix counts.

---

## Stage 3: Machine learning foundations

**Module:** [M05 Machine learning](MODULE_05_MACHINE_LEARNING.md)

**Learning objectives.** By the end you can:
- Explain how a model learns from examples by reducing a loss.
- Distinguish training, validation, and test data, and say what each one is for.
- Recognize overfitting and underfitting, and explain generalization.
- Explain why class imbalance is a problem and name remedies.

**Required concepts:** what machine learning is; supervised vs unsupervised (and self-supervised) learning; training/validation/testing; features and labels; classification; regression; overfitting; generalization; loss functions; gradient descent; neural networks (first look).

**Estimated time:** ~8 h (M05 5 h, I1 1.5 h, I7 1.5 h).

**Recommended resources:**
- [Google Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course): short, well-made lessons on loss, gradient descent, generalization, and classification. Do the linear and logistic regression units.
- [3Blue1Brown: Neural networks](https://www.3blue1brown.com/topics/neural-networks): visual intuition for neural networks and gradient descent. Lessons 1–2 are enough for now.
- [scikit-learn: Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html): how data splitting is done in practice, including group-aware splitting.

**Hands-on activity:** **I1**, a logistic-regression classifier on synthetic metadata. **I7**, a patient-level data split with a demonstration of leakage.

**Knowledge checkpoint:** Module 5 questions. Explain to your mentor why the I7 slice-level split gave an optimistic result.

**Completion criteria:**
- [ ] You can describe gradient descent in words and carry out one update step by hand.
- [ ] Your I7 split has no patient appearing in more than one split, and you can explain why that matters.
- [ ] You can explain why 72% accuracy may be meaningless when 28% of patients are positive.

---

## Stage 4: Deep learning and computer vision

**Module:** [M06 Deep learning and CNNs](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**Learning objectives.** By the end you can:
- Describe a neural network as layers of weights, biases, and activation functions.
- Compute a convolution and a pooling operation by hand on a small example.
- Explain how a CNN turns an MRI slice into an embedding.
- Explain transfer learning and the domain-shift problem for medical images.

**Required concepts:** neural network architecture; layers; weights and biases; activation functions; CNNs; convolution; pooling; feature extraction; embeddings; transfer learning.

**Estimated time:** ~9 h core (M06 5 h, I2 2.5 h, I3 1 h). Extension: A5 (~3 h, best done after Stage 5).

**Recommended resources:**
- [CS231n: Convolutional Neural Networks](https://cs231n.github.io/convolutional-networks/): the classic explanation of convolution, filters, pooling, and architectures. Read the "Architecture Overview" and "ConvNet Layers" sections.
- [PyTorch: Learn the Basics](https://docs.pytorch.org/tutorials/beginner/basics/intro.html): tensors, datasets, models, and the training loop.
- [PyTorch: Training a classifier](https://docs.pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html): a complete small CNN training example to compare with I2.
- [He et al., 2015, *Deep Residual Learning* (ResNet)](https://arxiv.org/abs/1512.03385): the skip-connection architecture behind many image encoders. Read the abstract and Figure 2.

**Hands-on activity:** **I2**, train a small CNN on synthetic T2W+ADC slices with a patient-level split. **I3**, extract image embeddings from it.

**Knowledge checkpoint:** Module 6 questions. Show your mentor your I2 training curves and explain each tensor shape in your model.

**Completion criteria:**
- [ ] You can compute a 3×3 convolution on a 5×5 patch by hand.
- [ ] Your I2 model trains, and you can report test-set AUROC at the patient or slice level, stating which.
- [ ] You can explain what the embedding from I3 is and how its dimension was determined.

---

## Stage 5: Vision-language models

**Modules:** [M07 Transformers and VLMs](MODULE_07_TRANSFORMERS_AND_VLMS.md) · [M08 CLIP and contrastive learning](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Learning objectives.** By the end you can:
- Explain tokenization, text embeddings, and attention.
- Distinguish encoder-only, encoder-decoder, generative VLM, and dual-encoder VLM architectures.
- Explain the CLIP architecture and compute a contrastive (InfoNCE) loss on a toy batch.
- Explain how an MRI image and a clinical text can be represented in a shared embedding space, and the pitfalls specific to our data.

**Required concepts:** NLP fundamentals; tokenization; text embeddings; transformers; attention; vision encoders (CNNs and Vision Transformers); text encoders; multimodal learning; CLIP architecture; contrastive learning; cosine similarity; shared embedding spaces; temperature.

**Estimated time:** ~14 h core (M07 5 h, M08 6 h, I4 1 h, I5 1.5 h, review 0.5 h). Extension: A1–A4 (~14 h).

**Recommended resources:**
- [Radford et al., 2021, *Learning Transferable Visual Models From Natural Language Supervision* (CLIP)](https://arxiv.org/abs/2103.00020): the original CLIP paper. Read Sections 1, 2.1–2.5, and Figure 1. Figure 3 contains the pseudocode you implement in A2.
- [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/): the best visual walkthrough of attention. Read it alongside Module 7.
- [Vaswani et al., 2017, *Attention Is All You Need*](https://arxiv.org/abs/1706.03762): the original transformer paper. Read the abstract and Section 3.2 (attention) after the illustrated version.
- [Hugging Face LLM Course, Chapter 1](https://huggingface.co/learn/llm-course/chapter1/1): what transformer models are and how encoders and decoders differ.
- [Hugging Face Transformers: CLIP](https://huggingface.co/docs/transformers/model_doc/clip): how a CLIP model is used in code, including image and text features and similarity.
- [Zhang et al., ConVIRT](https://arxiv.org/abs/2010.00747) and [Zhang et al., BiomedCLIP](https://arxiv.org/abs/2303.00915): how CLIP-style training was adapted to medical images and text.

**Hands-on activity:** **I4**, cosine similarity. **I5**, compare text embeddings. Extension: **A1–A4**, build, train, and evaluate a small CLIP-style model on synthetic image–text pairs.

**Knowledge checkpoint:** Module 7–8 questions. Walk your mentor through the Module 8 toy example on paper.

**Completion criteria:**
- [ ] You can draw the CLIP dual-encoder diagram from memory and label every part.
- [ ] You can explain why the diagonal of the similarity matrix holds the positive pairs.
- [ ] You can explain why two patients with identical templated text cause a "false negative" in contrastive training.

---

## Stage 6: Medical AI research

**Modules:** [M09 Medical image datasets](MODULE_09_MEDICAL_IMAGE_DATASETS.md) · [M10 Research methodology](MODULE_10_RESEARCH_METHODOLOGY.md) · [M11 Evaluation metrics](MODULE_11_EVALUATION_METRICS.md)

**Learning objectives.** By the end you can:
- Describe the contents, labels, and access conditions of PI-CAI, PROSTATEx/PROSTATEx-2, PROMISE12, and Prostate158.
- Design a patient-level split and explain data leakage.
- Formulate a research question and hypothesis, and choose baselines and ablations.
- Choose and compute appropriate metrics, with confidence intervals.

**Required concepts:** medical datasets and file formats (DICOM, NIfTI, MHA); annotation quality (expert vs AI-derived labels); patient-level data splitting; data leakage; model evaluation; sensitivity and specificity; AUROC; macro-F1; Recall@K; confidence intervals; external validation; research reproducibility.

**Estimated time:** ~15 h core (M09 4 h, M10 4 h, M11 5 h, I6 1.5 h, review 0.5 h). Extension: A6 ablation study (~4 h).

**Recommended resources:**
- [Saha et al., 2024, PI-CAI study (*Lancet Oncology*)](https://doi.org/10.1016/S1470-2045(24)00220-1): the main paper on the PI-CAI dataset and challenge. Learn the definition of csPCa, the reference standard, and how AI was compared with radiologists.
- [picai_labels repository](https://github.com/DIAGNijmegen/picai_labels): the actual label files and their documentation. Learn the difference between human-expert and AI-derived labels.
- [Roberts et al., 2021, *Common pitfalls and recommendations…* (*Nature Machine Intelligence*)](https://www.nature.com/articles/s42256-021-00307-0): a sobering review of how medical-imaging AI studies go wrong, including leakage, bias, and missing external validation.
- [Maier-Hein et al., *Metrics Reloaded*](https://arxiv.org/abs/2206.01653): how to choose metrics that match the clinical/research question.
- [scikit-learn: Metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html): the reference for computing AUROC, F1, and other metrics.
- [CLAIM 2024 update](https://pubs.rsna.org/doi/10.1148/ryai.240300): a checklist for reporting AI studies in medical imaging. Use it when writing up results.

**Hands-on activity:** **I6**, compute AUROC and F1 by hand and with scikit-learn. Extension: **A6**, an ablation study with multiple seeds. Before working with real data: **P1**, [your first prostate MRI exam](HANDS_ON_EXERCISES.md#p1--your-first-prostate-mri-exam), using the project's data package.

**Knowledge checkpoint:** Module 9–11 questions. Present a one-page experimental plan for a small research question to your mentor.

**Completion criteria:**
- [ ] You can explain why random slice-level splitting leaks information, using PI-CAI's 1,500 studies from 1,476 patients as an example.
- [ ] You can compute sensitivity, specificity, precision, F1, and accuracy from a confusion matrix.
- [ ] You can explain when AUPRC is more informative than AUROC.
- [ ] Your experimental plan states a hypothesis, a baseline, the metric, the unit of analysis, and how uncertainty will be reported.

---

## Stage 7: Project-specific training

**Modules:** [M12 Project architecture](MODULE_12_PROJECT_ARCHITECTURE.md) · [M13 Reproducible experiments](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md) · [M14 Baselines and fair evaluation](MODULE_14_BASELINES_AND_EVALUATION.md) · [M15 Validation, uncertainty and honest results](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md) · [Contribution guide](CONTRIBUTION_GUIDE.md)

**Learning objectives.** By the end you can:
- Navigate the Prostate-VLM repository and explain what each implemented component does.
- Load and override a YAML configuration, seed an experiment, and record a run with `ExperimentRun`.
- Distinguish implemented components from planned ones (the data pipeline, evaluation package, E1 CNN baseline and cross-validation exist; the model registry and contrastive training are **planned**; see Module 12).
- Evaluate a model fairly with the Phase 3 evaluation package: baselines (including the supervised CNN, E1), linear probes, zero-shot prompts, VQA scoring, prevalence-aware metrics and the external-evaluation lock (Module 14).
- Read a result honestly: CIs and paired tests, validation optimism, threshold transfer, 5-fold cross-validation (protocol v2), seed vs sampling uncertainty, reproducibility, pretraining overlap, the reference standard and simple baselines such as gland volume (Module 15).
- Complete a small contribution through a reviewed pull request.

**Required concepts:** the Prostate-VLM repository layout; configuration system; experiment runs, logging, and checkpoints; tests and continuous integration; results analysis. The data pipeline, evaluation framework, CNN baseline and cross-validation code are part of this stage (Modules 12, 14 and 15). The model registry and contrastive training are introduced when they are implemented, and Module 12 is updated when that happens.

**Estimated time:** ~20 h (M12 3 h, remaining M13 1.5 h, M14 5 h, M15 5 h, first supervised contribution ~5 h). Extension: P2 (~3 h), P3 (~3 h).

**Recommended resources:**
- The repository itself: [README.md](../../README.md), [docs/ARCHITECTURE.md](../ARCHITECTURE.md), and the source code under [src/prostate_vlm/](../../src/prostate_vlm/).
- [pytest: Get started](https://docs.pytest.org/en/stable/getting-started.html): how our tests are written and run.
- [PEP 8](https://peps.python.org/pep-0008/): the Python style guide that our linter (ruff) enforces in part.
- [uv documentation](https://docs.astral.sh/uv/): the environment tool used in the project README.

**Hands-on activity:** Run a dummy experiment with `ExperimentRun` (Module 12). Do **P2**, [baselines and fair evaluation](HANDS_ON_EXERCISES.md#p2--baselines-and-fair-evaluation), with the project's evaluation package (Module 14), and **P3**, [validation, cross-validation and simple baselines](HANDS_ON_EXERCISES.md#p3--validation-cross-validation-and-simple-baselines) (Module 15). Then complete a first contribution from the [contribution guide](CONTRIBUTION_GUIDE.md).

**Knowledge checkpoint:** Module 12–15 questions. Your mentor reviews your pull request and your P2 and P3 output.

**Completion criteria:**
- [ ] You can explain the data flow `.env` → `configs/base.yaml` → `load_config` → `ProjectPaths` → run directory.
- [ ] You have created an experiment run directory and can explain each file in it.
- [ ] You can explain, with numbers, why PPV differs between the 28% and 51% cohorts, and why Recall@1 on label-free annotation text needs a chance level.
- [ ] You can explain why E1-a's validation AUROC (0.789) was higher than its test AUROC (0.701), and why gland volume alone (0.688) is a necessary comparator.
- [ ] One pull request has been reviewed and merged, with tests passing in CI.

---

## After the roadmap

You are now ready for supervised research work, for example running a Track A model on a test split or an ablation for Track B. Research skills keep growing through practice: read papers, ask "how could this result be wrong?", and document everything.

← [Onboarding guide](STUDENT_ONBOARDING_GUIDE.md) | [README](README.md) | [First 30 days](FIRST_30_DAYS.md) →
