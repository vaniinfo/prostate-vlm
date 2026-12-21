# Module 02 — Prostate Anatomy and Cancer

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| [Stage 1: Medical foundations](LEARNING_ROADMAP.md) | ~3 hours | [Module 01](MODULE_01_MEDICAL_IMAGING.md); high-school biology (cells, DNA, organs) | B2, B3, I1 |

> **Research and education only.** Nothing in this module, or in Prostate-VLM, is medical advice or a diagnostic tool.

---

## 1. What are we learning?

This module teaches the biology and clinical vocabulary behind every label in our datasets:

- **Anatomy:** where the prostate is, what is around it, and its internal **zones**: the peripheral zone (PZ), transition zone (TZ), central zone (CZ), and anterior fibromuscular stroma (AFMS).
- **Cancer biology:** what prostate cancer is at the cellular level.
- **Grading:** the Gleason score and the ISUP (International Society of Urological Pathology) **Grade Groups**.
- **Clinically significant prostate cancer (csPCa)** and why the definition matters.
- **PSA** (prostate-specific antigen) and **PSA density**.
- **Biopsy and histopathology:** how tissue is obtained and examined.
- **The most important distinction in this module:** an *imaging finding* (suspicion) versus a *pathological diagnosis* (confirmation).

---

## 2. Why does it matter to Prostate-VLM?

Every label we train or evaluate on comes from this vocabulary:

| What you will see in data | Where it comes from | Module |
|---|---|---|
| `lesion_PIRADS` (PI-CAI marksheet), `pirads` (synthetic data) | Radiologist reading MRI | This module + [Module 3](MODULE_03_MRI_FUNDAMENTALS.md) |
| `lesion_GS` (PI-CAI), `isup` (synthetic) | Pathologist examining tissue | This module |
| csPCa = 1 or 0 | Derived from ISUP Grade Group (≥2) | This module |
| `psa`, `psad` | Blood test, and blood test ÷ prostate volume | This module |
| Zone masks (PZ/TZ) | Expert or AI segmentation of MRI | This module + [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md) |

If you mix up "the radiologist suspected cancer" with "the pathologist confirmed cancer", you can build a model that learns the wrong target or reports a misleading result. In Track B of the project, any text we pair with images must describe these facts honestly. Text generated from annotations (Track B1) must never be presented as a real radiology report.

---

## 3. Prerequisite knowledge

| Concept | What you need |
|---|---|
| Cells and DNA | Cells divide; mutations in DNA can make division uncontrolled. |
| Glands | A gland is tissue that makes and releases a substance (secretion). |
| Directions in anatomy | **Anterior** = front, **posterior** = back, **superior** = toward the head, **inferior** = toward the feet. |
| Imaging basics | [Module 01](MODULE_01_MEDICAL_IMAGING.md): imaging shows suspicion, not diagnosis. |

---

## 4. Conceptual explanation

### 4.1 Where is the prostate?

**Intuition:** The prostate is a walnut-sized gland sitting just below the bladder, like a ring around the start of the drain pipe (the urethra) that leads out of the bladder.

**Technical definition:** The prostate is a male accessory reproductive gland in the pelvis. It lies inferior to the urinary bladder, anterior to the rectum, and surrounds the proximal (first part of the) **urethra**. It produces part of the seminal fluid, including the enzyme PSA. In young adults its volume is typically about 20–25 mL. It often enlarges with age because of benign growth (BPH, see 4.4).

**In Prostate-VLM:** On an axial (horizontal) MRI slice you see the prostate in the middle of the pelvis, the rectum directly behind it, and the bladder above it on the uppermost slices. The synthetic phantom imitates this with an ellipsoid "gland" and a fluid-filled "bladder" in the top slices.

### 4.2 The zones of the prostate

**Intuition:** A peach has skin, flesh, and a pit. The prostate also has distinct regions that look different on MRI and that tend to develop different diseases.

**Technical definition:** The prostate is divided into zones (the McNeal zonal model). Proportions below are approximate and vary between sources ([Radiopaedia: zonal anatomy](https://radiopaedia.org/articles/zonal-anatomy-of-the-prostate)):

| Zone | Location | Share of glandular tissue (young adult) | Share of cancers arising there | Notes |
|---|---|---|---|---|
| **Peripheral zone (PZ)** | Posterior and lateral outer region, closest to the rectum | ~70% | ~70–75% | Most cancers arise here. Bright on T2-weighted MRI when normal. |
| **Transition zone (TZ)** | Surrounds the urethra in the central/anterior gland | ~5% (grows with age) | ~20–25% | Site of benign prostatic hyperplasia (BPH). |
| **Central zone (CZ)** | Posterior part of the base, around the ejaculatory ducts | ~20–25% | ~5% or less | Can mimic cancer on MRI (a known "pitfall"). |
| **Anterior fibromuscular stroma (AFMS)** | Front of the gland | Non-glandular (muscle and fibrous tissue) | Cancers rarely originate here | Dark on T2-weighted MRI. |

The prostate is also described from top to bottom:

| Level | Meaning |
|---|---|
| **Base** | Superior part, touching the bladder |
| **Mid-gland** | Middle third |
| **Apex** | Inferior tip, where the urethra exits |

**In Prostate-VLM:** PI-CAI and Prostate158 provide (or allow) zone-level information, and radiology descriptions use zone + side + level ("left mid-gland PZ"). The synthetic generator produces a `zone_mask` (1 = PZ, 2 = TZ) and metadata columns `lesion_zone`, `lesion_side`, `lesion_level`.

> **Simplification alert:** The synthetic phantom has only two zones (PZ and TZ). It has no CZ, AFMS, urethra, seminal vesicles, or rectum, and its zones are perfect ellipsoids. Real zonal anatomy varies a lot between people, especially as BPH enlarges the TZ.

### 4.3 What is prostate cancer?

**Intuition:** Normal prostate glands are like neatly organized, separate rooms. Cancer cells ignore the "building plan". As cancer becomes more aggressive, the rooms become smaller, merge, and eventually disappear into sheets of cells.

**Technical definition:** More than 90% of prostate cancers are **acinar adenocarcinomas**, cancers arising from glandular epithelial cells. Accumulated genetic changes cause uncontrolled growth. The pathologist grades how much the tumour's **architecture** (gland shape and organization under the microscope) deviates from normal. Cancer behaviour ranges from very slow-growing tumours that may never cause harm, to aggressive tumours that spread (**metastasize**), most often to lymph nodes and bones.

**In Prostate-VLM:** Because many prostate cancers are low-risk, the clinical goal is to find **clinically significant** cancer while avoiding overdiagnosis of insignificant cancer. Our classification labels (csPCa yes/no) reflect this goal, not just "any cancer".

### 4.4 Benign prostatic hyperplasia (BPH)

**BPH** is a non-cancerous enlargement of the TZ that is very common in older men. It produces nodules that can look heterogeneous on MRI and sometimes resemble cancer. BPH also raises PSA. Both effects make the TZ harder to interpret than the PZ.

---

## 5. Technical explanation

### 5.1 Gleason grading and ISUP Grade Groups

A pathologist looks at tissue under a microscope and assigns **Gleason patterns** based on gland architecture. In modern practice, patterns 3, 4, and 5 are used for cancer: higher means more abnormal.

- **Gleason score** = primary pattern + secondary pattern. For example, 3 + 4 = 7.
- Order matters: **3+4** (mostly pattern 3) behaves better on average than **4+3** (mostly pattern 4), even though both sum to 7.

To make this easier to interpret, the **ISUP Grade Group** system (2014, widely adopted) maps scores to five groups:

| ISUP Grade Group | Gleason score | Interpretation (simplified) |
|---|---|---|
| 1 | ≤ 6 (3+3) | Low grade; often managed with active surveillance |
| 2 | 3+4 = 7 | Intermediate, favourable |
| 3 | 4+3 = 7 | Intermediate, less favourable |
| 4 | 8 (4+4, 3+5, 5+3) | High grade |
| 5 | 9–10 | Highest grade |

> **Simplification alert:** In biopsies, the score is usually the *most common* pattern + the *highest* pattern seen. In surgical specimens it is primary + secondary, sometimes with a "tertiary" pattern noted. Details of reporting continue to evolve. For this project, the table above is the essential mapping.

The mapping in code, which you could use in a data-cleaning script:

```python
def isup_grade_group(primary: int, secondary: int) -> int:
    """Map a Gleason score (primary + secondary pattern) to an ISUP Grade Group."""
    total = primary + secondary
    if total <= 6:
        return 1
    if total == 7:
        return 2 if primary == 3 else 3   # 3+4 -> GG2, 4+3 -> GG3
    if total == 8:
        return 4                           # 4+4, 3+5 or 5+3
    return 5                               # 9 or 10

for p, s in [(3, 3), (3, 4), (4, 3), (4, 4), (3, 5), (4, 5), (5, 5)]:
    gg = isup_grade_group(p, s)
    print(f"Gleason {p}+{s}={p+s} -> ISUP GG{gg} -> csPCa (ISUP>=2): {gg >= 2}")
```

Output:

```text
Gleason 3+3=6 -> ISUP GG1 -> csPCa (ISUP>=2): False
Gleason 3+4=7 -> ISUP GG2 -> csPCa (ISUP>=2): True
Gleason 4+3=7 -> ISUP GG3 -> csPCa (ISUP>=2): True
Gleason 4+4=8 -> ISUP GG4 -> csPCa (ISUP>=2): True
Gleason 3+5=8 -> ISUP GG4 -> csPCa (ISUP>=2): True
Gleason 4+5=9 -> ISUP GG5 -> csPCa (ISUP>=2): True
Gleason 5+5=10 -> ISUP GG5 -> csPCa (ISUP>=2): True
```

### 5.2 Clinically significant prostate cancer (csPCa)

**Intuition:** Not every cancer needs treatment. "Clinically significant" means "worth finding because it may affect the patient's health".

**Technical definition:** A common research definition, and the one used by the **PI-CAI** challenge, is: **csPCa = ISUP Grade Group ≥ 2** (Gleason 3+4 or higher). Other studies use different definitions, for example adding tumour-volume thresholds or using ISUP ≥ 3. **Always check which definition a dataset or paper uses before comparing results.**

**In Prostate-VLM:** Our main binary label will be csPCa (ISUP ≥ 2) unless a specific experiment says otherwise. The synthetic metadata has a `cspca` column computed exactly this way (`cspca = isup >= 2`).

### 5.3 PSA and PSA density

**PSA (prostate-specific antigen)** is a protein made by prostate cells and measured in blood, in **ng/mL** (nanograms per millilitre).

- Higher PSA *can* indicate cancer, but also BPH, inflammation (prostatitis), recent ejaculation, or simply a larger gland.
- So PSA is **not cancer-specific**. No single PSA value cleanly separates cancer from no cancer ([NCI PSA fact sheet](https://www.cancer.gov/types/prostate/psa-fact-sheet)).

**PSA density (PSAD)** adjusts PSA for gland size:

$$\text{PSAD} = \frac{\text{PSA}}{V}$$

| Symbol | Meaning | Unit |
|---|---|---|
| PSA | Blood PSA level | ng/mL |
| V | Prostate volume, usually measured on MRI or ultrasound | mL |
| PSAD | PSA per unit of gland volume | ng/mL² (often written ng/mL/cc) |

**Worked example:** Two patients have the same PSA of 6 ng/mL.

- Patient A: volume 60 mL → PSAD = 6 / 60 = **0.10**
- Patient B: volume 25 mL → PSAD = 6 / 25 = **0.24**

Patient B produces more PSA *per mL of prostate*, which raises suspicion more than in Patient A, whose large (likely BPH) gland may explain the PSA. In the literature, thresholds of roughly 0.10–0.20 ng/mL² are discussed (0.15 is frequently cited). This is a risk factor, not a diagnosis.

**In Prostate-VLM:** PI-CAI's `marksheet.csv` includes `psa`, `prostate_volume`, and `psad`. The synthetic data has `psa_ng_ml`, `prostate_volume_ml`, and `psa_density`. Some of these values may be missing in real data (Module 9).

### 5.4 PI-RADS: the imaging suspicion score (overview)

**PI-RADS** (Prostate Imaging–Reporting and Data System, current version 2.1) is a standardized way for radiologists to score how likely a lesion seen on MRI is to be csPCa:

| PI-RADS | Likelihood of csPCa (as defined by PI-RADS) |
|---|---|
| 1 | Very low: highly unlikely |
| 2 | Low: unlikely |
| 3 | Intermediate: equivocal |
| 4 | High: likely |
| 5 | Very high: highly likely |

PI-RADS is a **radiologist's assessment of suspicion from images**. It is not a pathological result. [Module 3](MODULE_03_MRI_FUNDAMENTALS.md#55-pi-rads-v21-how-sequences-are-combined) explains which MRI sequences drive the score in each zone.

### 5.5 Biopsy and histopathology

A **biopsy** removes small tissue cores with a needle. A **pathologist** examines them under a microscope (**histopathology**) and reports whether cancer is present and its Gleason/ISUP grade.

| Choice | Options | Notes |
|---|---|---|
| Which areas are sampled | **Systematic** biopsy (typically ~10–12 cores spread across the gland) vs **MRI-targeted** biopsy (cores aimed at the PI-RADS lesion). Often both are combined. | Targeting can use cognitive registration, MRI-TRUS software fusion, or in-bore MRI guidance. |
| Route of the needle | **Transrectal** (through the rectal wall) vs **transperineal** (through the skin between scrotum and anus) | The transperineal route is associated with a lower infection risk. |

**Biopsies are also imperfect.** A needle can miss a small tumour (a **sampling error**), so a negative biopsy doesn't prove absence of cancer. The most complete reference is examination of the whole gland after surgical removal (**radical prostatectomy**), which only happens for patients who have surgery.

### 5.6 Who says what?

This is the single most important table in the module.

| Source | What they produce | What it is | What it is **not** |
|---|---|---|---|
| Laboratory | PSA value | A blood biomarker (risk factor) | A diagnosis |
| Radiologist (reads MRI) | Lesion location, size, **PI-RADS score**, report text | **Imaging suspicion** | Proof of cancer |
| Urologist | Decision to biopsy, biopsy procedure | A clinical decision | A label |
| Pathologist (reads tissue) | Cancer yes/no, **Gleason score → ISUP Grade Group** | **Pathological diagnosis** (reference standard) | Perfect: subject to sampling error and inter-observer variation |
| Dataset curators | Labels such as csPCa = 1, lesion masks | A combination of the above, sometimes AI-derived | Automatically "ground truth"; always read how labels were made |

**In Prostate-VLM:** When a dataset gives you a label, ask: *who* produced it, *from what* (images, tissue, follow-up), and *how certain* is it? For example, PI-CAI provides human-expert *and* AI-derived lesion annotations, and its csPCa labels are based on histopathology (with clinical follow-up used for some negative cases; read the PI-CAI documentation for exact definitions). [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md) goes deeper.

---

## 6. Real project example

The synthetic dataset deliberately reproduces the most important lesson of this module: **imaging suspicion and pathology do not always agree**. Generate the data first (see [Module 4](MODULE_04_PYTHON_AND_PYTORCH.md)):

```bash
python docs/onboarding/exercises/synthetic_prostate.py --out data/synthetic_onboarding
```

Then compare the PI-RADS-like score with the csPCa label:

```python
import pandas as pd

meta = pd.read_csv("data/synthetic_onboarding/metadata.csv")

# Imaging suspicion (PI-RADS-like) versus "pathology" label (cspca) in the TOY data
print(pd.crosstab(meta["pirads"], meta["cspca"], margins=True))

# PSA density = PSA / prostate volume
meta["psad_check"] = meta["psa_ng_ml"] / meta["prostate_volume_ml"]
print(meta[["patient_id", "psa_ng_ml", "prostate_volume_ml", "psa_density", "psad_check"]].head())
```

Output with the default seed:

```text
cspca    0   1  All
pirads
1       14   0   14
2       19   0   19
3        6   3    9
4        3   6    9
5        2   7    9
All     44  16   60
```

Read it like a researcher:

- Some PI-RADS 4–5 "patients" have `cspca = 0`. In the toy data these are lesions graded ISUP 1, or "imaging false positives".
- Some PI-RADS 3 patients have `cspca = 1`.
- A model trained to predict PI-RADS and a model trained to predict csPCa learn **different targets**.

> **Simplification alert:** These numbers come from a random generator, not from patients. Real agreement between PI-RADS and pathology is studied in the clinical literature and depends on the population, the radiologists, and the biopsy method. Never quote toy numbers as medical facts.

---

## 7. Visual explanation

### 7.1 Axial (horizontal) slice through the mid-gland

```text
                    ANTERIOR (toward the pubic bone)
                 ______________________________
               /   AFMS (fibromuscular, dark)   \
              /   ___________________________    \
             |   /    TZ       ·       TZ    \    |
             |  |   (right)  urethra  (left)  |   |
             |   \___________________________/    |
             |  PZ                           PZ   |
              \     peripheral zone (bright on T2) /
               \______________________________/
                    POSTERIOR → rectum lies just behind

   Image LEFT = patient's RIGHT (standard radiological convention)
```
*Caption: The PZ wraps around the back and sides, closest to the rectum; the TZ surrounds the urethra in the centre-front.*

### 7.2 Side (sagittal) view, schematic

```text
          superior (head)
               ▲
        ┌──────────────┐
        │   BLADDER    │
        └──────┬───────┘          seminal vesicles
     BASE  ┌───┴──────────┐ ◄──── (behind and above the base)
           │ TZ  │ CZ     │
     MID   │ TZ  │ PZ     │ ──►  RECTUM (posterior)
           │     │ PZ     │
     APEX   \____│_______/
                 │ urethra exits
               ▼
          inferior (feet)
   anterior ◄──────────────► posterior
```
*Caption: Base touches the bladder, apex points down; the rectum is directly behind, which is why transrectal ultrasound and biopsy are possible.*

### 7.3 Structure overview

```mermaid
flowchart TD
    P["Prostate"] --> G["Glandular zones"]
    P --> N["Non-glandular: AFMS"]
    G --> PZ["Peripheral zone (PZ): most cancers"]
    G --> TZ["Transition zone (TZ): BPH, some cancers"]
    G --> CZ["Central zone (CZ): few cancers"]
    P --> L["Levels: base / mid-gland / apex"]
    P --> NB["Neighbours: bladder (above), rectum (behind), urethra (through), seminal vesicles (behind base)"]
```
*Caption: The vocabulary used to localize findings: zone + side + level.*

### 7.4 From suspicion to diagnosis to label

```mermaid
flowchart LR
    A["PSA test / clinical suspicion"] --> B["MRI (Module 3)"]
    B --> C["Radiologist: PI-RADS 1-5<br/>(imaging suspicion)"]
    C -->|"often PI-RADS >= 3"| D["Biopsy: systematic and/or targeted"]
    C -->|"low suspicion"| F["Follow-up (no biopsy)"]
    D --> E["Pathologist: Gleason -> ISUP Grade Group<br/>(pathological diagnosis)"]
    E --> L["Research label: csPCa = ISUP >= 2"]
    F --> L2["Label may rely on follow-up"]
```
*Caption: Labels in our datasets sit at the end of this chain. Each step adds information and uncertainty. Biopsy decisions in practice depend on more than PI-RADS alone.*

---

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "PI-RADS 5 means the patient has cancer." | PI-RADS 5 means *very high suspicion* on imaging. Only histopathology confirms cancer. |
| "A negative biopsy means no cancer." | Biopsies sample a tiny fraction of the gland and can miss tumours. |
| "High PSA = cancer." | PSA also rises with BPH, inflammation, and gland size. PSA density helps but is still only a risk factor. |
| "Gleason 3+4 and 4+3 are the same because both equal 7." | They are different Grade Groups (2 vs 3) with different average outcomes. |
| "All prostate cancer must be found and treated." | Many low-grade cancers (ISUP 1) are monitored rather than treated. This is why research focuses on *clinically significant* cancer. |
| "csPCa has one universal definition." | ISUP ≥ 2 is common (PI-CAI uses it), but definitions vary. Check every paper. |
| "The dataset label is the truth." | Labels come from people and processes with known error rates. Read how they were produced. |

---

## 9. Hands-on exercise

### In-module activity (30–40 minutes)

1. Run the crosstab code in section 6 on the synthetic data.
2. Write 4–5 sentences explaining why a model predicting `pirads` is not the same as a model predicting `cspca`.
3. Using the ISUP table, convert these scores to Grade Groups and csPCa yes/no: 3+3, 4+3, 3+5, 5+4.
4. Compute PSAD for PSA = 8 ng/mL with volumes 40 mL and 80 mL. Which is more suspicious, and why is neither a diagnosis?

### Related exercises in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md)

- **B2**: read the metadata CSV with pandas and summarize label balance.
- **B3**: display slices with the zone mask overlaid, and identify PZ and TZ.
- **I1**: train a logistic-regression classifier on metadata (PSA, PSAD, volume) to predict csPCa, and interpret why imaging might add information.

---

## 10. Knowledge check

Quick self-check:

1. Which zone gives rise to most prostate cancers, and how does it look on T2-weighted MRI when normal?
2. A patient has PI-RADS 4 and a biopsy shows Gleason 3+3. Is this csPCa under the PI-CAI definition? Explain.
3. Why can two patients with the same PSA have very different PSA densities?

Full question set: [Knowledge checks → Module 02](KNOWLEDGE_CHECKS.md#module-02)

---

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [NCI: Prostate Cancer](https://www.cancer.gov/types/prostate) | Authoritative overview of prostate cancer, screening, and treatment. |
| [NCI: Prostate Cancer Treatment (PDQ®), patient version](https://www.cancer.gov/types/prostate/patient/prostate-treatment-pdq) | Anatomy, staging, Gleason/Grade Group, and biopsy explained for non-specialists. |
| [NCI: Prostate Cancer Screening (PDQ®), health professional version](https://www.cancer.gov/types/prostate/hp/prostate-screening-pdq) | Optional, more technical: evidence on PSA screening, overdiagnosis. |
| [NCI: PSA Test fact sheet](https://www.cancer.gov/types/prostate/psa-fact-sheet) | Why PSA isn't cancer-specific. |
| [NCI Dictionary: Gleason score](https://www.cancer.gov/publications/dictionaries/cancer-terms/def/gleason-score) | Short, precise definition. |
| [NCI Dictionary: Benign prostatic hyperplasia](https://www.cancer.gov/publications/dictionaries/cancer-terms/def/benign-prostatic-hyperplasia) | Definition of BPH. |
| [Radiopaedia: Zonal anatomy of the prostate](https://radiopaedia.org/articles/zonal-anatomy-of-the-prostate) | Zone proportions and MRI appearance, with images. |
| [ACR: PI-RADS](https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/PI-RADS) | The official home of the PI-RADS reporting system. |

---

## 12. Completion criteria

You have completed this module when you can:

- [ ] Draw (roughly) an axial slice and label PZ, TZ, AFMS, urethra, and rectum.
- [ ] Explain base / mid-gland / apex.
- [ ] Convert any Gleason score to an ISUP Grade Group and state whether it is csPCa (ISUP ≥ 2).
- [ ] Compute PSA density and explain its purpose and limits.
- [ ] Explain the "who says what" table, especially PI-RADS (suspicion) vs ISUP (pathology).
- [ ] Run the section 6 code and interpret the crosstab.
- [ ] Score at least 4/5 on the Module 02 multiple-choice questions in [KNOWLEDGE_CHECKS.md](KNOWLEDGE_CHECKS.md#module-02).

---

← Previous: [Module 01 — Medical Imaging](MODULE_01_MEDICAL_IMAGING.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 03 — MRI Fundamentals](MODULE_03_MRI_FUNDAMENTALS.md) →
