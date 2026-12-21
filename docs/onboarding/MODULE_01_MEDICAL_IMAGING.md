# Module 01 — Medical Imaging

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| [Stage 1: Medical foundations](LEARNING_ROADMAP.md) | ~2 hours | High-school biology; basic physics vocabulary (energy, waves, magnets) | B3, B6 (preview) |

---

## 1. What are we learning?

This module explains what **medical imaging** is, how the four most common imaging methods differ, and why **magnetic resonance imaging (MRI)** is the main way the prostate is imaged before a biopsy.

By the end you should be able to:

- Explain what medical imaging is and why doctors use it.
- Compare X-ray, computed tomography (CT), MRI, and ultrasound on four questions: how each creates an image, what makes tissues look different (the **contrast mechanism**), whether it uses **ionizing radiation**, and its practical cost and time.
- Explain why MRI is the preferred imaging method for finding suspicious areas in the prostate.
- Name two other prostate-related imaging methods, transrectal ultrasound (TRUS) and PSMA PET, and say what each is used for.

---

## 2. Why does it matter to Prostate-VLM?

Prostate-VLM is a research project about **vision-language models (VLMs)**: AI models that connect images with text. Every image our models see is a medical image, and every limitation of that image becomes a limitation of the model.

- If you don't know *what physical property* an image measures, you can't judge whether a model has learned something meaningful or something accidental. One accidental example is the scanner brand.
- General-purpose AI models were mostly trained on photographs. Medical images are made very differently: they are 3D, grayscale, and their brightness is not always measured in standardized units. That difference is one reason we study **domain-specific** models (see the [Student Onboarding Guide](STUDENT_ONBOARDING_GUIDE.md)).
- Our datasets ([Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md)) contain MRI only, so you need to understand why MRI was chosen and what it shows well and poorly.

---

## 3. Prerequisite knowledge

You need only:

| Concept | What you need to know |
|---|---|
| Electromagnetic spectrum | Light, radio waves, and X-rays are all electromagnetic waves with different energies. X-rays have high energy; radio waves have low energy. |
| Atoms and ions | Atoms contain electrons. *Ionizing* means knocking electrons off atoms, which can damage DNA. |
| Sound waves | Sound is a pressure wave that can reflect off surfaces (an echo). |
| Basic anatomy | Organs are made of tissues; tissues differ in water, fat, and density. |

No mathematics is required in this module.

---

## 4. Conceptual explanation

### 4.1 What is medical imaging?

**Intuition:** Medical imaging is like taking a photograph of the inside of the body. Visible light can't pass through skin, so we use a different kind of "light": X-rays, sound waves, or radio waves inside a strong magnet.

**Technical definition:** Medical imaging is the set of techniques that produce visual representations of the body's interior. Each technique sends energy into the body (or detects energy coming out of it), measures how tissues interact with that energy, and reconstructs the measurements into an image. Each location in the image gets a number related to a physical tissue property.

**In Prostate-VLM:** Each MRI image we use is a 3D grid of numbers. Every number describes how the tissue at one small location responded to the MRI scanner. Our image encoder ([Module 6](MODULE_06_DEEP_LEARNING_AND_CNN.md), [Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)) only ever sees these numbers.

### 4.2 Contrast: why tissues look different

An image is only useful if different tissues look different. That difference is called **contrast**.

**Intuition:** Picture two black-and-white photographs of the same fruit bowl. One was taken under normal light; the other with a thermal camera. The fruit is the same, but each camera "sees" a different property, so different fruits stand out.

**Technical definition:** The **contrast mechanism** of an imaging method is the physical property that determines brightness:

| Method | Brightness depends mainly on… |
|---|---|
| X-ray / CT | How strongly tissue *absorbs or scatters* X-rays (mostly related to density and atomic composition). |
| Ultrasound | How much sound *reflects* at boundaries between tissues with different acoustic properties. |
| MRI | How hydrogen nuclei (mostly in water and fat) *respond magnetically*. This depends on the tissue's chemical and microscopic environment. |
| PET (positron emission tomography) | Where an injected radioactive *tracer* accumulates (function and metabolism, not structure). |

**In Prostate-VLM:** Prostate cancer often has a density similar to normal prostate tissue, so X-ray-based methods show it poorly. MRI is sensitive to differences in water content and water movement, and those differences *do* exist between cancer and normal tissue. That is the main reason we use MRI.

### 4.3 Ionizing radiation

**Intuition:** Sunburn happens because ultraviolet (UV) light carries enough energy to damage skin cells. X-rays carry even more energy.

**Technical definition:** **Ionizing radiation** has enough energy per photon to remove electrons from atoms. That can break chemical bonds, including bonds in DNA, which slightly raises long-term cancer risk. Radiation dose is measured in **millisieverts (mSv)**.

According to [RadiologyInfo.org](https://www.radiologyinfo.org/en/info/safety-xray) (approximate adult values):

| Exposure | Approximate effective dose |
|---|---|
| Natural background radiation (US average) | ~3 mSv per year |
| Chest X-ray | ~0.1 mSv (≈10 days of background) |
| CT of abdomen and pelvis | ~7.7 mSv (≈2.6 years of background) |
| MRI or ultrasound | 0 (no ionizing radiation) |

> **Simplification alert:** "Effective dose" is a population-average estimate. Real dose depends on the scanner, settings, and the patient's body size. The risk from one scan is small, and doctors weigh it against the benefit of the diagnosis.

**In Prostate-VLM:** Our datasets use MRI, which has no ionizing radiation. MRI has other safety rules, covered in section 5.

---

## 5. Technical explanation

### 5.1 The four core modalities

A **modality** is a type of imaging method.

#### X-ray radiography

- **How it works:** An X-ray tube sends X-rays through the body onto a detector. Dense tissue such as bone absorbs more X-rays and appears **white**. Air lets them through and appears **black**.
- **Output:** A single 2D **projection**. Everything along each X-ray's path is overlapped into one pixel, like a shadow.
- **Strengths:** Fast (seconds), cheap, widely available. Excellent for bones and lungs.
- **Weaknesses:** Ionizing; poor **soft-tissue contrast**, meaning it can't easily tell different soft tissues apart. Overlapping structures hide each other.

#### Computed tomography (CT)

- **How it works:** An X-ray tube and detector rotate around the patient and take many projections from different angles. A computer **reconstructs** these into cross-sectional slices (*tomography* means "imaging by slices").
- **Output:** A 3D **volume**: a stack of 2D slices. Voxel values are in **Hounsfield units (HU)**, a standardized scale where water = 0 HU and air ≈ −1000 HU.
- **Strengths:** Fast (a few seconds to minutes), 3D, standardized intensity units, excellent for bone, lungs, bleeding, and trauma.
- **Weaknesses:** Ionizing; soft-tissue contrast is better than plain X-ray but worse than MRI. Inside the prostate, CT can't reliably separate cancer from normal tissue.

#### Magnetic resonance imaging (MRI)

- **How it works:** The patient lies in a strong magnet. Radio-frequency pulses disturb hydrogen nuclei (protons), mostly in water and fat. As the protons return to equilibrium they emit radio signals, which are measured and reconstructed into images. [Module 3](MODULE_03_MRI_FUNDAMENTALS.md) explains this in detail.
- **Output:** 3D volumes. One examination contains several different **sequences**, which are different scanning recipes that emphasize different tissue properties (for example T2-weighted and diffusion-weighted).
- **Strengths:** No ionizing radiation; **excellent soft-tissue contrast**; several complementary contrasts in one session; can measure water diffusion.
- **Weaknesses:** Slow (a prostate examination typically takes roughly 15–45 minutes depending on the protocol); expensive; noisy and enclosed (some people feel claustrophobic); not safe for some implants (certain pacemakers, some metal fragments). Image brightness for most sequences is **not standardized** between scanners.

#### Ultrasound

- **How it works:** A handheld **transducer** sends high-frequency sound pulses into the body and listens for echoes. The time and strength of each echo build the image.
- **Output:** Usually real-time 2D images (video).
- **Strengths:** No ionizing radiation, real-time, portable, inexpensive.
- **Weaknesses:** Image quality depends strongly on the operator. Sound can't pass well through bone or air. The field of view is limited. Cancer is often not visible inside the prostate.

### 5.2 Summary table

| Property | X-ray | CT | MRI | Ultrasound |
|---|---|---|---|---|
| Energy used | X-rays | X-rays | Magnetic field + radio waves | Sound |
| Ionizing radiation | Yes (low) | Yes (higher) | **No** | **No** |
| Output | 2D projection | 3D volume | 3D volumes, several contrasts | 2D real-time (3D possible) |
| Soft-tissue contrast | Poor | Moderate | **Excellent** | Moderate, operator-dependent |
| Typical exam time | Seconds | Seconds–minutes | ~15–45 min | Minutes |
| Relative cost | Low | Medium | High | Low |
| Standardized intensity units? | No | Yes (HU) | Mostly no (ADC is quantitative, see Module 3) | No |

### 5.3 Why MRI for the prostate?

1. **Soft-tissue contrast.** The prostate's internal regions (zones, [Module 2](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)) and many cancers differ mainly in water content and cell density. MRI is sensitive to both of these; CT is not.
2. **Diffusion imaging.** Densely packed cancer cells restrict how freely water molecules move. Diffusion-weighted imaging (DWI) measures that motion. It is the most important sequence for cancers in the largest prostate zone ([Module 3](MODULE_03_MRI_FUNDAMENTALS.md)).
3. **Several contrasts in one visit.** T2-weighted and diffusion images give complementary information.
4. **Guiding biopsy.** Large clinical studies support doing MRI *before* biopsy so that biopsy needles can be aimed at suspicious areas. This practice is reflected in the PI-RADS reporting system (Modules 2 and 3).
5. **No ionizing radiation.**

### 5.4 Other imaging used for the prostate

| Method | Main use | Relevance to us |
|---|---|---|
| **TRUS (transrectal ultrasound)** | Guiding biopsy needles in real time; estimating prostate size. MRI images can be *fused* with live ultrasound to target lesions ("MRI-TRUS fusion biopsy"). | Not in our datasets. Explains how MRI findings become tissue samples (Module 2). |
| **PSMA PET** (prostate-specific membrane antigen positron emission tomography, usually combined with CT or MRI) | Detecting spread of known prostate cancer to lymph nodes and bones (staging), or detecting recurrence after treatment. | Out of scope. Used mainly *after* cancer is diagnosed, not for first detection. |

> **Simplification alert:** Clinical guidelines differ between countries and change over time. This module describes the general role of each method, not exact clinical recommendations.

---

## 6. Real project example

Picture a real research dataset that we study in [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md): the **PI-CAI** (Prostate Imaging: Cancer AI) public dataset contains 1,500 prostate MRI examinations. Each examination contains several MRI sequences stored as 3D volumes.

What a model in Prostate-VLM receives (sequence list per PI-CAI documentation):

```text
One examination (one "study")
├── T2-weighted (T2W) volume     high in-plane resolution, thick slices
├── ADC map volume               diffusion-derived, lower resolution
└── high b-value DWI volume      diffusion-weighted
```

What it does **not** receive: CT, X-ray, ultrasound, or PET. If someone asks, "Could our model detect bone metastases?", you should already be able to answer: no. That isn't what this imaging shows, and it isn't what our data contains.

In this onboarding program you start with a **synthetic (toy) dataset** produced by [`exercises/synthetic_prostate.py`](exercises/synthetic_prostate.py). It imitates the *structure* of prostate MRI (3D volumes, T2W and ADC, thick slices) but contains no real patients and is not medical data.

---

## 7. Visual explanation

How each modality turns energy into an image:

```mermaid
flowchart LR
    subgraph Xray["X-ray / CT"]
        X1["X-ray tube"] --> X2["Body absorbs some X-rays"] --> X3["Detector"] --> X4["2D projection or 3D reconstruction"]
    end
    subgraph US["Ultrasound"]
        U1["Transducer sends sound"] --> U2["Echoes from tissue boundaries"] --> U3["Same transducer listens"] --> U4["Real-time 2D image"]
    end
    subgraph MR["MRI"]
        M1["Strong magnet aligns protons"] --> M2["Radio pulse disturbs them"] --> M3["Protons emit radio signal"] --> M4["3D volumes, several contrasts"]
    end
```
*Caption: Every modality measures a different physical interaction, so each makes different tissues visible.*

Choosing a modality is a trade-off:

```text
 Soft-tissue contrast
   excellent |  MRI
             |
    moderate |                         Ultrasound   CT
             |
        poor |                                          X-ray
             +-------------------------------------------------> Speed
               slow (minutes-hour)                 fast (seconds)
```
*Caption: MRI trades speed and cost for the soft-tissue contrast that prostate imaging needs. Positions are qualitative, not measurements.*

---

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "MRI uses radiation, like X-rays." | MRI uses a magnetic field and radio waves. It is **non-ionizing**. Its safety concerns are metal objects, implants, heating, and noise. |
| "A brighter pixel always means the same thing." | Brightness means different things in different modalities and different MRI sequences. Bright on T2W ≠ bright on ADC ([Module 3](MODULE_03_MRI_FUNDAMENTALS.md)). |
| "CT is just a worse MRI." | CT is better for many tasks (bones, lungs, acute bleeding, speed). It is worse *for prostate soft tissue*. |
| "An imaging finding is a diagnosis." | Imaging shows *suspicion*. Prostate cancer is confirmed only by a pathologist examining tissue ([Module 2](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)). |
| "AI models trained on photos understand medical images." | Medical images differ in dimensionality (3D), contrast, intensity scales, and meaning. General models often transfer poorly. That is a core research question of Prostate-VLM. |
| "MRI pixel values are like temperatures, the same on every machine." | For most MRI sequences, intensities are in **arbitrary units** that vary between scanners and settings. ADC maps are a partial exception ([Module 3](MODULE_03_MRI_FUNDAMENTALS.md)). |

---

## 9. Hands-on exercise

### In-module activity (20 minutes, no code)

Fill in this table using only this module. Then compare with a peer or your mentor.

| Scenario | Best modality? | Why? |
|---|---|---|
| Suspected broken wrist | | |
| Looking for suspicious areas inside the prostate before biopsy | | |
| Guiding a biopsy needle in real time | | |
| Checking whether known prostate cancer has spread to lymph nodes | | |
| A patient with a pacemaker that is not MRI-conditional | | |

### Related exercises

- **B3** in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md): display slices from a synthetic MRI volume. Do it after [Module 4](MODULE_04_PYTHON_AND_PYTORCH.md).
- **B6**: explain the difference between T2W and ADC images. Do it after [Module 3](MODULE_03_MRI_FUNDAMENTALS.md).

---

## 10. Knowledge check

Quick self-check (answer in your own words before moving on):

1. Why does CT show bone well but show prostate cancer poorly?
2. Name two practical disadvantages of MRI, and explain why it is still preferred for the prostate.
3. What is the difference between a 2D projection and a 3D volume?

Full question set: [Knowledge checks → Module 01](KNOWLEDGE_CHECKS.md#module-01)

---

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [NIBIB: Magnetic Resonance Imaging (MRI)](https://www.nibib.nih.gov/science-education/science-topics/magnetic-resonance-imaging-mri) | An NIH overview of how MRI works and its safety. Read it fully. |
| [NIBIB: Computed Tomography (CT)](https://www.nibib.nih.gov/science-education/science-topics/computed-tomography-ct) | How rotating X-rays create 3D images. |
| [NIBIB: X-rays](https://www.nibib.nih.gov/science-education/science-topics/medical-x-rays) | Projection imaging and ionizing radiation. |
| [NIBIB: Ultrasound](https://www.nibib.nih.gov/science-education/science-topics/ultrasound) | How echoes form images; uses and limits. |
| [NIBIB: Nuclear Medicine](https://www.nibib.nih.gov/science-education/science-topics/nuclear-medicine) | Background on PET and tracers (optional). |
| [RadiologyInfo: Radiation Dose](https://www.radiologyinfo.org/en/info/safety-xray) | Source of the dose comparison table above. |
| [RadiologyInfo: Body MRI](https://www.radiologyinfo.org/en/info/bodymr) | What an MRI examination is like for a patient (preparation, duration, safety). |

---

## 12. Completion criteria

You have completed this module when you can:

- [ ] Explain in 2–3 sentences what medical imaging is and what "contrast mechanism" means.
- [ ] Fill in the summary table (section 5.2) from memory with only minor errors.
- [ ] Give at least three reasons why MRI is used for the prostate.
- [ ] Explain the difference between an imaging finding and a diagnosis.
- [ ] Score at least 4/5 on the Module 01 multiple-choice questions in [KNOWLEDGE_CHECKS.md](KNOWLEDGE_CHECKS.md#module-01).

---

← Previous: [Learning Roadmap](LEARNING_ROADMAP.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 02 — Prostate Anatomy and Cancer](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md) →
