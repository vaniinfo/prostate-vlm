# Prostate-VLM Student Onboarding Guide

Welcome to Prostate-VLM. This guide explains what the project is, why it is worth doing, and what you will actually do as a student researcher. Read it first. It takes about 45 minutes.

> **Research and education only.** Nothing in this project diagnoses patients or guides medical decisions. We study how AI models behave on medical images. We do not build clinical tools.

---

## A. What is this project?

### The one-paragraph version

Prostate-VLM studies **vision-language models (VLMs)**. A VLM is an AI model that can work with images and text together. We apply VLMs to **prostate MRI (magnetic resonance imaging)** scans. We ask two questions. First, how well do existing medical VLMs understand prostate MRI? Second, can we build a prostate-specific model that learns to connect MRI images with clinical text? That second model is similar to **CLIP**, a well-known image-text model.

Each idea in that paragraph is explained step by step below.

### What is prostate MRI?

The **prostate** is a small gland in the male pelvis, below the bladder and in front of the rectum. Prostate cancer is one of the most commonly diagnosed cancers in men.

**MRI** uses a strong magnet and radio waves to make detailed pictures of soft tissue, without ionizing radiation such as X-rays. A prostate MRI exam is not one picture. It is a **study** made of several **sequences**. Each sequence is a 3D stack of 2D **slices**, and each highlights different tissue properties:

| Sequence | What it mainly shows | Where you'll learn it |
|---|---|---|
| T2-weighted (T2W) | Anatomy: the gland's zones and their boundaries | [Module 3](MODULE_03_MRI_FUNDAMENTALS.md) |
| Diffusion-weighted imaging (DWI) | How freely water molecules move in tissue | [Module 3](MODULE_03_MRI_FUNDAMENTALS.md) |
| Apparent diffusion coefficient (ADC) map | A number per voxel computed from DWI; dense tumors often show low values | [Module 3](MODULE_03_MRI_FUNDAMENTALS.md) |
| Dynamic contrast-enhanced (DCE) | How an injected contrast agent flows into tissue over time | [Module 3](MODULE_03_MRI_FUNDAMENTALS.md) |

Radiologists combine these sequences and summarize how suspicious a region looks with a score called **PI-RADS** (Prostate Imaging–Reporting and Data System), on a scale from 1 to 5. A PI-RADS score is an *imaging suspicion*, not a diagnosis. Only a **biopsy** examined under a microscope (**histopathology**) confirms cancer and its grade. [Module 2](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md) covers this distinction carefully, and it matters throughout the project.

### Why can AI be useful in medical imaging research?

- **Volume and consistency.** A prostate MRI study contains many slices across several sequences. Reading it takes expertise and time, and readers can disagree. Researchers study whether AI can produce more consistent measurements, or flag regions for a second look.
- **Pattern discovery.** Models can be used to test which image features relate to pathology outcomes.
- **Research infrastructure.** Searching large image archives by content ("find studies similar to this one") is useful for research even when no clinical claim is involved.

Caution matters just as much. Medical AI models often look excellent on the data they were developed on and fail on data from a different hospital or scanner. A large part of good research in this field is measuring honestly, without overclaiming. [Module 10](MODULE_10_RESEARCH_METHODOLOGY.md) and [Module 11](MODULE_11_EVALUATION_METRICS.md) teach how.

### What does a vision-language model do?

**Intuition:** A VLM is a model that "speaks" both pictures and words. Some VLMs answer questions about an image. Others measure how well an image and a sentence match.

**Technical definition:** A VLM contains a **vision encoder**, which turns an image into numbers, and a **language component**, which turns text into numbers or generates text. The two are trained so that information from both modalities can be compared or combined.

**In Prostate-VLM:** We want models that relate an MRI slice or volume to clinical text such as "focal lesion in the left peripheral zone, PI-RADS 4".

### Why match images with clinical text?

Radiologists describe what they see in words. If a model learns which images go with which descriptions, a single model can support several tasks:

- **Retrieval:** given an image, find the best-matching description, or the reverse.
- **Zero-shot classification:** compare an image with prompts like "PI-RADS 2" vs "PI-RADS 5" without training a separate classifier.
- **Representation learning:** the image features learned this way can be reused for other tasks with few labels.

### What is CLIP?

**CLIP** (Contrastive Language–Image Pre-training; [Radford et al., 2021](https://arxiv.org/abs/2103.00020)) trains two separate encoders, one for images and one for text. It places their outputs in the same **shared embedding space**, a space of numerical vectors where matching image-text pairs end up close together and non-matching pairs end up far apart. It learns this by **contrastive learning**: in each training batch, the model is rewarded for picking the correct partner of each image among all the texts in the batch.

**Intuition:** An **embedding** is like a numerical fingerprint of an image or a sentence. CLIP learns to give an image and its correct description similar fingerprints.

[Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md) explains CLIP in detail, including a worked numerical example.

### Why a prostate-specific model?

General-purpose models, and even "medical" ones, are mostly trained on 2D images: natural photos, chest X-rays, and figures from scientific papers. Prostate MRI is different:

- It is **3D** and **multi-sequence**. T2W and ADC must be read together.
- Its important findings are often **small** compared with the image.
- Its vocabulary is **specialized** (zones, PI-RADS, ISUP grade).

It is an open research question whether general medical VLMs handle this well, or whether a prostate-specific model trained on prostate data does better. That question motivates our two research tracks.

### The two research tracks

```mermaid
flowchart LR
    subgraph A["Track A: Evaluate existing models"]
        A1["Pick existing medical VLMs"] --> A2["Run them on prostate MRI"]
        A2 --> A3["Measure: classification, retrieval,<br/>VQA, localization"]
    end
    subgraph B["Track B: Build a prostate-specific CLIP"]
        B1["MRI image encoder"] --> B3["Shared embedding space"]
        B2["Clinical text encoder"] --> B3
        B3 --> B4["Contrastive training"]
        B4 --> B5["Downstream tasks"]
    end
    A3 -- "baselines to beat,<br/>failure modes to fix" --> B4
    B5 -- "new model to compare<br/>with the same benchmark" --> A3
```

*The diagram shows how the tracks feed each other: Track A sets the baselines and benchmark, and Track B's model is measured with that same benchmark.*

**Track A — Existing model evaluation.** We take published models (for example dual-encoder models like [BiomedCLIP](https://arxiv.org/abs/2303.00915), or generative models like [LLaVA-Med](https://arxiv.org/abs/2306.00890) and [MedGemma](https://arxiv.org/abs/2507.05201)) and test:

- **Image understanding:** do their image embeddings carry information about prostate anatomy and lesions?
- **Image-text retrieval:** can they match prostate MRI images with the right descriptions?
- **Classification:** can they separate, for example, clinically significant cancer from non-significant findings, zero-shot or with a simple classifier on top?
- **Visual question answering (VQA):** for generative models, are their answers to questions about an image correct, and do they invent findings?
- **Localization,** when the model supports it: can it point to where a finding is?

**Track B — Prostate-specific CLIP.** We build and train:

- an **MRI image encoder** that turns T2W/ADC slices or volumes into embeddings,
- a **clinical text encoder** that turns clinical text into embeddings,
- a **shared embedding space**, reached through small projection layers,
- **contrastive training** so that matching image-text pairs align,
- and then **downstream applications**: retrieval, zero-shot and linear-probe classification, and exploratory localization.

Public prostate MRI datasets do **not** include free-text radiology reports ([Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md)). Track B is therefore organized in three stages:

| Stage | Text source | Status |
|---|---|---|
| **B1** | *Annotation-derived text*: sentences built from structured labels such as zone, lesion size, PI-RADS, and ISUP grade. This is **never** called "real reports". | Possible with public data |
| **B2** | Authentic, de-identified radiology reports | Only after ethics (IRB) approval and data agreements |
| **B3** | Train on B1 first, then continue on B2 | Depends on B2 |

**How the tracks complement each other.** Track A tells us how well existing models already perform and where they fail. Those results become the **baselines** that Track B must beat. Track B produces a new model that is evaluated with **the same benchmark** as Track A, so the comparison is fair. Without Track A, we could not tell whether Track B is an improvement. Without Track B, we could only describe the limits of existing models, not try to overcome them.

---

## B. Why does this research matter?

The value of this research is **scientific understanding**, not a product. In concrete terms:

- **Medical image interpretation is hard and variable.** Prostate MRI reading requires specialized training, and agreement between readers is imperfect. Understanding what AI models can and cannot extract from these images is a useful research contribution in itself.
- **Prostate cancer imaging is a well-defined, well-studied testbed.** Standardized reporting (PI-RADS), large public datasets (e.g., the [PI-CAI challenge](https://doi.org/10.1016/S1470-2045(24)00220-1) data), and pathology-confirmed labels make it possible to evaluate models rigorously.
- **Radiologist reporting connects images and language.** Radiology reports are a natural source of image-text pairs. Learning from that pairing is the core idea behind CLIP-style medical models.
- **AI-assisted research tools.** Embedding models enable content-based search across archives and help researchers explore large datasets.
- **Domain-specific foundation models are an open question.** "Foundation models" are trained on very broad data and adapted to many tasks. Whether a narrow, domain-specific model beats a broad one on a specialized task such as prostate MRI is debated, and careful experiments help answer it.
- **General-purpose models have measurable limitations.** They may ignore 3D context, misread MRI contrasts, or generate confident but wrong text ("hallucinations"). Documenting these failures carefully is valuable work.

**What we do *not* claim:** we are not improving patient care directly. A model performing well on a research benchmark is very far from being safe or useful in a hospital. That would require prospective clinical studies, regulatory review, and much more. Write and speak about the project with that modesty.

---

## C. What will students actually do?

You will contribute to real research tasks, matched to your skill level. Typical responsibilities:

| Activity | What it looks like here | Learn first |
|---|---|---|
| **Reading research papers** | Summarize a paper on a medical VLM: data used, task, metrics, limitations | Modules 7–8, 10 |
| **Understanding datasets** | Document what PI-CAI or Prostate158 actually contains: sequences, labels, licenses | Modules 2–3, 9 |
| **Writing preprocessing scripts** | Load `.mha` volumes, resample, normalize intensities, extract slices | Modules 3–4, 9 |
| **Evaluating models** | Run an existing VLM on a test split and compute metrics | Modules 7–8, 11 |
| **Analyzing results** | Confidence intervals, error analysis, comparison with baselines | Modules 10–11 |
| **Building visualizations** | Slice viewers, embedding plots, retrieval examples, metric charts | Modules 4, 6 |
| **Running experiments** | Launch a configured, seeded, logged training or evaluation run | Modules 12–13 |
| **Documenting findings** | Write up what you did, why, results, and limitations | Module 10, [Contribution guide](CONTRIBUTION_GUIDE.md) |

### You do not need to understand everything immediately

This project combines medicine, physics, programming, statistics, and machine learning. **Nobody starts out knowing all of these.** The curriculum is designed so that:

- you can make useful contributions (documentation, dataset exploration, visualization) **after Stages 1–2**, long before you understand transformers;
- calculus is **not required** to start; [Module 5](MODULE_05_MACHINE_LEARNING.md) explains optimization intuitively first;
- every module says what you need beforehand and what "done" looks like.

Being confused is a normal part of research. Being confused *and saying so early* is a skill we value. Ask your mentor.

### Ground rules from day one

1. **Never commit patient data**, model weights, or credentials to Git. The repository's `.gitignore` and a test ([test_repo_hygiene.py](../../tests/test_repo_hygiene.py)) guard against this, but you are the first line of defense. The GitHub repository is **public**.
2. **Work on synthetic data first.** All exercises run on a clearly labelled synthetic "phantom" dataset ([synthetic_prostate.py](exercises/synthetic_prostate.py)). Access to real datasets is arranged with your mentor and follows each dataset's license.
3. **Imaging findings are not diagnoses.** Keep "PI-RADS 4 lesion" and "biopsy-confirmed ISUP grade 3 cancer" separate, in your code and in your words.
4. **Record everything needed to reproduce a result:** configuration, seed, data split, code version ([Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)).
5. **Report honestly,** including negative results and limitations.

---

## Where to go next

1. Read [README.md](README.md) for the map of all onboarding documents.
2. Look at the [Learning roadmap](LEARNING_ROADMAP.md) to see the seven stages.
3. Follow [Your first 30 days](FIRST_30_DAYS.md) week by week.
4. Keep the [Glossary](GLOSSARY.md) open in another tab.
