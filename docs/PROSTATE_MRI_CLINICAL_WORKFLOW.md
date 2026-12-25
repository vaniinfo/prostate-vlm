# The prostate MRI clinical workflow, and where this project fits

**Who this is for:**
- students starting on the project (first-year college or high school);
- radiologists and urologists who are new to AI.

**What it is:**
- An educational summary, **not clinical advice**.
- Clinical statements were checked on 2026-12-25 against primary sources:
  - PI-RADS v2 and v2.1 publications;
  - EAU 2026 and AUA/SUO 2023 guidelines;
  - major trials and meta-analyses.
- Each fact carries a reference number ([R#], listed at the end).
- Per-statement evidence notes:
  [CLINICAL_WORKFLOW_FINDINGS.md](evidence/workflow_2026-12-25/CLINICAL_WORKFLOW_FINDINGS.md).

**Three kinds of content, kept apart:**

| Marker | Meaning |
|---|---|
| 🩻 **Published example** | A figure from an open-access article (CC BY 4.0). It is not our data. Credits: [IMAGE_CREDITS.md](assets/prostate-mri/IMAGE_CREDITS.md). |
| ✏️ **Original diagram** | A conceptual diagram we drew (Mermaid code). It is not a medical image. |
| 📊 **Our result** | From our own experiments, labelled *verified*, *exploratory* or *proposed*. |

**Current guideline versions:**
- **PI-RADS v2.1 (2019) is the current version.** There is no v2.2 or v3. A
  "PI-RADS pathway" statement has been announced, but it is not a new scoring
  version [R3, R30].
- **Guidelines differ.** EAU 2026 and AUA/SUO 2023 (with a 2026 amendment)
  disagree on several points. Where they differ, both are shown.

---

## Overview

✏️ **Original diagram:** the eight stages and the loop back from pathology.

```mermaid
flowchart LR
    S1["1 · Clinical risk<br/>PSA, DRE, history"] --> S2["2 · MRI acquisition<br/>and quality"]
    S2 --> S3["3 · Anatomy<br/>zones, gland"]
    S3 --> S4["4 · Measurements<br/>volume, PSA density"]
    S4 --> S5["5 · Lesion detection<br/>and characterization"]
    S5 --> S6["6 · PI-RADS<br/>assessment"]
    S6 --> S7["7 · Report and<br/>verification"]
    S7 --> S8["8 · Decision, biopsy,<br/>pathology, follow-up"]
    S8 -. "pathology feedback,<br/>audit, surveillance MRI" .-> S2
```

| Stage | In one line | Our work so far (📊) | Research ideas |
|---|---|---|---|
| 1 Clinical risk | Decide who needs MRI | PSA/volume in annotation-derived text; volume baseline | S05, R04 |
| 2 Acquisition and quality | Get diagnostic-quality images | Sequence QA; HBV vs full bpMRI | S02, R03 |
| 3 Anatomy | Find the gland and its zones | Gland masks for crops; mask-source check | S02, R04 |
| 4 Measurements | Volume, PSA density, lesion size | Gland-volume analyses (D-24.23) | R04, S05 |
| 5 Lesions | Find and describe suspicious areas | CNN csPCa classifier; CLIP encoders | S01, S02, S05, R01 |
| 6 PI-RADS | Give a 1–5 suspicion score | Operating-point work (D-24.24) | R03, S06 |
| 7 Report | Write and check the report | Annotation-derived text (B1); Track B review | S03, S04, R05 |
| 8 Decision and pathology | Biopsy, grading, follow-up | Reference-standard rules; biopsy window | S06, R02 |

The study and review IDs are in the [research portfolio](RESEARCH_PORTFOLIO.md).

---

## Stage 1: Clinical risk assessment

**What the team does.** Before any MRI, the primary-care doctor or urologist
decides whether a man needs further tests:
- They discuss screening with him (shared decision-making).
- They measure **PSA** (a blood protein) and **repeat a newly raised PSA**:
  25–40% return to normal [R11].
- They may do a digital rectal examination (DRE).
- They consider age, ancestry, family history and genes (e.g. BRCA2).
- They may use a risk calculator or another biomarker.

**Information involved:**
- PSA and its history;
- DRE;
- age, ancestry, family history, germline variants;
- prior biopsy;
- medications (5-alpha-reductase inhibitors lower PSA);
- risk-calculator output;
- biomarkers (e.g. PHI, 4Kscore, Stockholm3).

**Key facts:**
- There is no single "abnormal" PSA cut-off [R11].
- EAU 2026 [R10]:
  - "Perform MRI before prostate biopsy" in suspected organ-confined disease
    (strong).
  - Do **not** use MRI as a first screening test.
- AUA 2023 [R12]: clinicians "**may**" use MRI before a first biopsy. The
  2026 amendment revised this, but its new wording was not verified [R13].
- The trials behind MRI-first:
  - **PROMIS** [R6]: MRI sensitivity 93% vs 48% for TRUS biopsy; about 27%
    of men could avoid biopsy.
  - **PRECISION** [R7]: csPCa found in 38% vs 26%; 28% avoided biopsy.
- Risk calculators lose calibration in populations unlike the one they were
  built on [R10].

**Where AI is proposed.** Risk models that combine clinical data with MRI.
EAU lists post-MRI calculators with AUC of about 0.82–0.86. Calibration
drift is a known problem [R10].

**📊 Our work so far:**
- PSA and gland volume appear in our *annotation-derived clinical text* (not
  real reports).
- In external evaluation, **gland volume alone** gave AUROC 0.613 (verified,
  D-24.26). That is no worse than our HBV image model (0.579).
- This is a reminder that simple clinical numbers are strong baselines.

**Limitations and open clinical questions:**
- Our public datasets lack DRE, family history and medications.
- UCLA has no age, and UCSF has no raw PSA (see
  [DATASET_COMPARABILITY.md](DATASET_COMPARABILITY.md)).
- Open question: how much does an image model add *beyond* PSA density and
  volume?

---

## Stage 2: MRI acquisition and quality assessment

**What the team does:**
- A radiographer and a radiologist choose the protocol:
  - **mpMRI**: T2W + DWI + contrast DCE;
  - or **bpMRI**: no contrast.
- They prepare the patient and scan at 1.5 T or 3 T.
- They check image quality and repeat failed sequences [R2].
- Quality may be scored with **PI-QUAL** [R15, R16].

🩻 **Published example: the four main sequences on one slice.**
![Four axial prostate MRI images of one slice: T2-weighted, high-b-value DWI, ADC map and DCE. A yellow outline on T2 marks a lesion in the right peripheral zone.](assets/prostate-mri/mri_sequences.png)
*T2W shows anatomy. High-b DWI and the ADC map show how tightly packed the
cells are: cancer is bright on DWI and dark on ADC. DCE shows early contrast
uptake. The radiologist outlined this lesion (yellow). In the source study,
a fully automated AI method **missed** it.
Boellaard et al., Diagnostics 2025, Fig. 2, CC BY 4.0.*

**Information involved:**
- T2W, DWI (several b-values), ADC map, high-b-value image, DCE.
- DICOM acquisition settings.
- The coil (with or without an endorectal coil).
- Artefacts: motion, rectal gas, hip implants.

**Key facts (PI-RADS v2.1):**

| Sequence | Main settings |
|---|---|
| T2W | 3 mm slices, no gap; axial **plus at least one other plane** [R2, R5] |
| DWI | ≤ 4 mm slices. ADC from low (50–100) and intermediate (800–1000) b-values. A **high-b image ≥ 1400 s/mm² is required**; it may be **acquired or calculated** [R3, R5] |
| DCE | Temporal resolution ≤ 15 s [R2, R5] |

- 1.5 T and 3 T can both give adequate exams. The endorectal coil is
  optional [R2].
- **bpMRI vs mpMRI:**
  - The **PRIME** trial (JAMA 2025; prospective; 22 centres; 490 men) found
    bpMRI non-inferior for csPCa (29.2% vs 29.6%), provided image quality is
    good [R14].
  - EAU allows bpMRI only with high-quality imaging, expert reading and the
    ability to recall patients [R10].
- **PI-QUAL:**
  - v1 (2020) scores quality 1–5 [R15].
  - v2 (2024) uses a simpler **3-point scale** and also covers bpMRI [R16].

**Where AI is proposed:**
- Automatic quality scoring. Retrospective agreement with experts was only
  κ 0.42 (T2W) and 0.61 (ADC) [R18].
- Deep-learning reconstruction for faster scans (systematic review) [R20].

**📊 Our work so far:**
- Sequences were identified from DICOM headers (verified).
- ADC units were checked per exam.
- Acquisition subgroups (1.5 T, GE/Philips, 2D T2W) are **flagged, not
  excluded** ([DATASETS_PHASE2.md](DATASETS_PHASE2.md)).
- Our CNN comparison selected **HBV alone** over full bpMRI on development
  data (D-24.14). Externally, the two did not differ (verified, D-24.26).

**Limitations and open clinical questions:**
- Our external data use a **calculated** b ≈ 1400 image (UCLA), while
  PI-CAI's is acquired. UCSF uses b 600 **or** 1350.
- This "same name, different image" problem is a likely cause of our
  external performance drop. That is a hypothesis, not tested.
- Open question: would PI-QUAL scores explain AI failures?

---

## Stage 3: Anatomical assessment

**What the radiologist does:**
- Identifies the gland, its **zones** and the base, mid-gland and apex.
- Recognises benign enlargement (BPH), cysts and post-biopsy bleeding.
- Checks the seminal vesicles, the neurovascular bundles and the capsule.
- Maps findings to the PI-RADS **sector map**.

🩻 **Published example: the zones on one slice.**
![Axial T2-weighted prostate MRI with the whole gland outlined in green, the transition zone in blue, and the central zone in purple.](assets/prostate-mri/anatomy.png)
*The peripheral zone (between the green and blue outlines) holds 70–80% of
the glandular tissue, and about 70–75% of cancers start there. The
transition zone (blue) enlarges with BPH. The central zone (purple) sits
near the base, at the back.
Montagne et al., Insights Imaging 2021, Fig. 1, CC BY 4.0. Facts from [R2].*

**Information involved:**
- T2W in several planes;
- zone boundaries;
- the **41-sector** map of v2.1: 38 prostate + 2 seminal vesicle + 1
  sphincter. v2 had 39 [R5].

**Key facts:**
- In v2.1, a typical, fully encapsulated BPH nodule scores **T2W 1** (it was
  2 in v2) [R3, R5].
- Pitfalls that mimic cancer [R2, R5]:
  - a normal central zone;
  - prostatitis;
  - post-biopsy haemorrhage;
  - BPH nodules pushed into the peripheral zone.

**Where AI is proposed.** Automatic segmentation of the gland and zones,
needed for volume, sector mapping and lesion AI. Example: Dice 0.90 vs
manual on hard cases (retrospective) [R21].

🩻 **Published example: from outline to 3D model.**
![Three panels: prostate outlined in green on T2 MRI, the same outline as a white binary mask, and a 3D model of gland (green) and tumour (orange).](assets/prostate-mri/gland_segmentation_3d.png)
*A drawn boundary becomes a mask (what a computer uses), and then a 3D model
that can help plan surgery.
Boellaard et al., Diagnostics 2025, Fig. 1, CC BY 4.0.*

**📊 Our work so far:**
- Our CNN crops are centred on gland masks:
  - PI-CAI: AI masks;
  - UCLA: semi-automatic masks (Eigen ProFuse).
- We checked whether the two mask sources measure the same thing: **not
  established** (criterion C4, D-24.23).

**Limitations and open clinical questions:**
- UCLA and UCSF have no zonal masks.
- Our models do not use zones explicitly.
- Open question: does adding the peripheral/transition-zone distinction
  (the PI-RADS "dominant sequence" rule) help generalisation?

---

## Stage 4: Quantitative measurements

**What the radiologist does:**
- Reports **gland volume**.
- Computes **PSA density** (PSAD = PSA ÷ volume).
- Measures each lesion.

🩻 **Published example: the three diameters for volume.**
![Left: sagittal T2 MRI with a red line for prostate length (L) and a yellow line for AP depth. Right: axial T2 MRI with a blue line for transverse width (T).](assets/prostate-mri/gland_measurements.png)
*Ellipsoid volume ≈ L × AP × T × 0.52. Length and AP come from the
mid-sagittal image, width from the axial image (v2.1).
Scott et al., SA J Radiol 2021, Fig. 3, CC BY 4.0. Facts from [R2, R3].*

**Key facts:**
- PI-RADS says volume "should always be reported". The ellipsoid formula or
  segmentation may be used [R2].
- **PSAD is not part of the PI-RADS score.** The category uses MRI findings
  only [R2].
- **PSAD cut-offs depend on the guideline:**
  - **0.15** ng/mL/cc is the classic threshold.
  - EAU 2026 suggests omitting biopsy if PI-RADS ≤ 2 **and** PSAD < 0.20, or
    PI-RADS 3 **and** PSAD < 0.10, when there is no family history (weak
    recommendations) [R10, R22].
- **Lesion size** [R3, R5]:
  - Measure peripheral-zone lesions on **ADC** and transition-zone lesions on
    **T2W**.
  - MRI tends to **underestimate** tumour size.
- Volume methods are not standardised:
  - TRUS volumes run about 8% smaller than MRI volumes [R10].
  - The ellipsoid formula overestimates volume when the median lobe is
    enlarged [R21].
- ADC numbers vary by vendor and b-value. **Visual reading is primary** [R2,
  R10].

**Where AI is proposed:**
- Automatic volume and PSAD from segmentation [R21].
- Lesion volume tracking in active surveillance (review) [R24].

**📊 Our work so far (verified):**
- Gland-volume development analyses.
- Volume-alone external baseline AUROC 0.613.
- Measurement comparability:
  - PI-CAI mask vs reported volume: Spearman 0.89.
  - UCLA "reported" volume is the segmentation itself (0.999), so it is not
    an independent check.
  - We therefore **dropped the planned volume + CNN predictor** (D-24.23).

**Limitations and open clinical questions:**
- "Volume" is a different measurement in each dataset:
  - PI-CAI: reported and AI;
  - UCLA: semi-automatic;
  - UCSF: probably report-derived.
- Absolute PSAD cut-offs therefore do not transfer between datasets.
- Open question for radiologists: which volume method should a research
  benchmark treat as reference?

---

## Stage 5: Lesion detection and characterization

**What the radiologist does:**
- Searches each zone for focal abnormalities.
- Uses the **dominant sequence**: DWI for the peripheral zone, T2W for the
  transition zone [R2, R3].
- Describes each lesion's size, location, margins and signs of spread
  outside the gland.

🩻 **Published example: peripheral-zone PI-RADS 1–5.**
![A five-row table of MRI images (PI-RADS 1 to 5) with columns for high-b DWI, ADC and T2-weighted images; arrows mark peripheral-zone findings.](assets/prostate-mri/lesion_examples.png)
*Teaching examples of peripheral-zone categories 1–5. A suspicious lesion is
**bright on high-b DWI, dark on ADC and dark on T2W**. Category 4 is
markedly abnormal on both DWI and ADC and under 1.5 cm. Category 5 is the
same but ≥ 1.5 cm, or with extraprostatic extension.
Scott et al., SA J Radiol 2021, Fig. 4, CC BY 4.0. Our caption: the original
caption's T2 "hyperintense" wording is not used.*

**Key facts:**
- MRI reliably finds intermediate- to high-grade cancers of **≥ 0.5 cc**.
  Small or low-grade cancers can be missed [R2].
- Signs of extraprostatic extension [R2, R5]:
  - bulging or irregular contour;
  - neurovascular-bundle asymmetry;
  - capsular contact of more than about 1 cm;
  - seminal-vesicle invasion.

**Where AI is proposed.** This is the most-studied stage.
- **PI-CAI** (Lancet Oncol 2024) [R25]:
  - AI AUROC 0.91 vs 0.86 for 62 radiologists on 400 cases.
  - It was **not** non-inferior to routine multidisciplinary reads.
  - Evidence type: a challenge plus a retrospective reader study, not a
    prospective trial.
- EAU 2026 [R10]: performance falls on other vendors or protocols, and "only
  a few AI systems" have been tested prospectively.

🩻 **Published example: AI vs radiologist segmentation.**
![The same axial T2 MRI twice: left, radiologist's prostate (green) and tumour (yellow); right, fully automated AI prostate (red) and tumour (orange).](assets/prostate-mri/ai_vs_radiologist_segmentation.png)
*In this example the two look alike. The source study measures agreement
across many patients, and its Fig. 2 (in Stage 2 above) shows a lesion the
AI missed.
Boellaard et al., Diagnostics 2025, Fig. 4, CC BY 4.0.*

**📊 Our work so far:**
- Our CNN does **patient-level classification** (csPCa yes/no from a gland
  crop), **not** lesion detection. We never use ground-truth lesion
  locations as input.
- Internal research test (PI-CAI): AUROC 0.713 (verified).
- **External UCLA test: 0.579** [0.542, 0.613], a large drop (verified,
  D-24.26).
- Frozen general-purpose image encoders (OpenCLIP, BiomedCLIP) were
  benchmarked ([VLM_BENCHMARK_RESULTS.md](VLM_BENCHMARK_RESULTS.md)).

**Limitations and open clinical questions:**
- Our external drop agrees with EAU's warning about vendors and protocols.
- UCLA lesion ROIs are "suspicious targets", not confirmed cancers, so
  lesion-level metrics are not comparable.
- Open question: which errors would a radiologist call "understandable"
  versus "alarming"? This is the basis of S05 and S06.

---

## Stage 6: Clinical interpretation and PI-RADS assessment

**What the radiologist does.** Combines the sequence scores into one
**PI-RADS category** per lesion, and an overall category.

✏️ **Original diagram: how the sequence scores combine (PI-RADS v2.1 [R3, R5]).**

```mermaid
flowchart TB
    subgraph PZ["Peripheral zone: DWI decides"]
      P1["DWI 1, 2, 4, 5 → same category"]
      P3["DWI 3"] -->|"DCE negative"| P3a["PI-RADS 3"]
      P3 -->|"DCE positive"| P3b["PI-RADS 4"]
    end
    subgraph TZ["Transition zone: T2W decides"]
      T2["T2W 2"] -->|"DWI ≤ 3"| T2a["PI-RADS 2"]
      T2 -->|"DWI ≥ 4 (new in v2.1)"| T2b["PI-RADS 3"]
      T3["T2W 3"] -->|"DWI ≤ 4"| T3a["PI-RADS 3"]
      T3 -->|"DWI 5"| T3b["PI-RADS 4"]
      T1["T2W 1, 4, 5 → same category"]
    end
```
*DCE never changes a transition-zone score. One published v2.1 review table
lists "T2W 3 + DWI ≤ 4 → 4". That is a misprint; the correct result is 3
[R5].*

| PI-RADS | Meaning [R2, R3] | csPCa found, per patient (v2.1 meta-analysis) [R27] |
|---|---|---|
| 1 | Very low: highly unlikely | 6% |
| 2 | Low: unlikely | 9% |
| 3 | Intermediate: equivocal | 16% |
| 4 | High: likely | 59% |
| 5 | Very high: highly likely | 85% |

**Key facts:**
- These are **predictive values**. They depend on how common cancer is in
  the population, and they vary widely between centres: across 26 US
  centres, the interquartile range of PPV was 27–48% [R29].
- PI-RADS 4 is not "cancer".
- Readers agree only moderately: κ about 0.61–0.65 [R33, R34].
- PI-RADS itself gives no management rules beyond "biopsy should be
  considered for 4–5, not 1–2" [R2].

**Where AI is proposed.** AI as a second or concurrent reader, to reduce
disagreement between readers. The evidence is mostly retrospective [R10,
R25, R26].

**📊 Our work so far:**
- We treat PI-RADS as a **label proxy**, never as an input or a target that
  could leak the answer.
- Our threshold work (D-24.24) showed that an operating point chosen on
  PI-CAI did **not** transfer to UCLA:
  - sensitivity 0.92 with specificity 0.12 (method A);
  - 0.96 / 0.06 (method C).
  Both are verified, and neither is clinically useful.
- UCLA uses its own **UCLA score**, which is not PI-RADS.

**Limitations and open clinical questions:**
- A probability from an AI model is not a PI-RADS category.
- Open question: how should an AI output be shown next to PI-RADS without
  confusing the reader?

---

## Stage 7: Reporting and evidence verification

**What the radiologist does.** Writes a structured report [R2, R3, R5]
containing:
- gland volume (PSAD optional);
- up to four lesions of category 3–5, each with its sector, size (with
  sequence and image number) and scores;
- the **index lesion**;
- extraprostatic extension, seminal-vesicle and neurovascular-bundle
  involvement;
- lymph nodes and bone;
- the overall category.

Results are discussed in **multidisciplinary meetings with pathology
feedback** (EAU, strong) [R10]. Men on active surveillance are reported with
**PRECISE v2**, not PI-RADS [R23].

✏️ **Original diagram: what "evidence verification" means for an AI-written statement.**

```mermaid
flowchart LR
    A["Report statement<br/>e.g. 'PI-RADS 4 lesion,<br/>left PZ mid, 12 mm'"] --> B{"Is it supported<br/>by the images?"}
    B -->|"location, size,<br/>sequence signal"| C["Check against<br/>image evidence"]
    B -->|"score"| D["Check against<br/>PI-RADS rules"]
    C --> E["Supported / not supported /<br/>cannot tell"]
    D --> E
```

**Where AI is proposed:**
- Generating structured reports.
- Checking reports for internal consistency (e.g. size vs category).
- Linking each statement to image evidence.

This is an **emerging area with very little clinical evidence** [R24].

**📊 Our work so far:**
- No public dataset we hold has real radiology reports.
- Our "text" is **annotation-derived clinical text** built from labels
  ([ANNOTATION_TEXT_SCHEMA.md](ANNOTATION_TEXT_SCHEMA.md)).
- The Track B review chose a revised plan (Option B). Phase 4 is **not
  authorized** (D-24.20).

**Limitations and open clinical questions:**
- Text built from labels can leak the answer, so it must never be called a
  "report".
- Open question: which report errors matter most to radiologists and
  urologists?

---

## Stage 8: Clinical decisions, biopsy, pathology and follow-up

**What the team does:**
- Decides whether to biopsy, how (targeted, systematic or perilesional) and
  by which route.
- The pathologist grades the cores.
- The team chooses treatment or **active surveillance**.

**Key facts:**
- **Biopsy rules differ between guidelines:**
  - **EAU 2026** [R10]:
    - targeted + perilesional biopsy if PI-RADS ≥ 4;
    - PI-RADS 3 depends on PSAD;
    - **transperineal** route recommended (strong).
  - **AUA 2023** [R12]:
    - abnormal MRI = PI-RADS 3–5;
    - targeted biopsy, with systematic biopsy optional;
    - systematic biopsy if MRI is negative but risk is high;
    - either route.
- **Grade groups (ISUP 2014)** [R37]:

  | Grade group | Gleason score |
  |---|---|
  | GG1 | ≤ 6 |
  | GG2 | 3+4 |
  | GG3 | 4+3 |
  | GG4 | 8 |
  | GG5 | 9–10 |

  ISUP 2019 and GUPS 2019 disagree on some details, e.g. intraductal
  carcinoma [R38, R39].
- **"Clinically significant" has several definitions:**
  - most guidelines and PI-CAI: **GG ≥ 2**;
  - PROMIS: Gleason ≥ 4+3 or a core length ≥ 6 mm [R6];
  - PI-RADS v2: adds volume ≥ 0.5 cc or extraprostatic extension [R2].
  Always state which definition is used.
- **Reference standards are imperfect:**
  - Biopsy can miss cancer.
  - Prostatectomy is available only for men who have surgery
    (**verification bias**).
  - PI-CAI used histopathology plus ≥ 3 years of follow-up [R25].

**Where AI is proposed:**
- Biopsy targeting and fusion.
- Pathology grading [R38].
- Longitudinal surveillance [R24].

Prospective outcome evidence is lacking.

**📊 Our work so far (verified):**
- csPCa = GG ≥ 2 everywhere
  ([REFERENCE_STANDARD.md](REFERENCE_STANDARD.md)).
- UCLA labels use the earliest biopsy within 180 days, with a sensitivity
  analysis.
- In UCLA, more than half of "negatives" have GG1 cancer, so **"negative"
  means "no csPCa", not "no cancer"**
  ([EXTERNAL_COHORT_VALIDATION.md](EXTERNAL_COHORT_VALIDATION.md)).

**Limitations and open clinical questions:**
- Each dataset uses a different reference standard (see
  [DATASET_COMPARABILITY.md](DATASET_COMPARABILITY.md)).
- Open question for the clinical team: which decision would an AI output
  actually change (biopsy or no biopsy, or targeting), and what error rate
  would be acceptable? This is the basis of S06.

---

## Common misconceptions (checked 2026-12-25)

| Claim | Correct statement |
|---|---|
| "There is a PI-RADS v3." | v2.1 (2019) is current [R30]. |
| "The high-b image must be acquired." | It may be calculated (≥ 1400 s/mm²) [R3]. |
| "DCE upgrades transition-zone lesions." | Only peripheral-zone DWI-3 → 4 [R3]. |
| "PSA density is part of PI-RADS." | It is separate [R2]. |
| "PI-RADS 4 means cancer." | csPCa is found in about 40–59% [R27, R28]. |
| "MRI-positive means PI-RADS ≥ 3 everywhere." | AUA: 3–5; EAU: ≥ 4 for routine targeted biopsy [R10, R12]. |
| "PI-QUAL is 1–5." | Only v1. v2 uses 3 points [R16]. |

## References (accessed 2026-12-25)

Numbers follow the evidence file, so the list has gaps.

- R2. Weinreb JC et al. PI-RADS v2. *Eur Urol* 2016;69:16-40. [doi:10.1016/j.eururo.2015.08.052](https://doi.org/10.1016/j.eururo.2015.08.052)
- R3. Turkbey B et al. PI-RADS v2.1. *Eur Urol* 2019;76:340-351. [doi:10.1016/j.eururo.2019.02.033](https://doi.org/10.1016/j.eururo.2019.02.033)
- R5. Scott R et al. PI-RADS v2.1: what has changed and how to report. *SA J Radiol* 2021;25:a2062. [doi:10.4102/sajr.v25i1.2062](https://doi.org/10.4102/sajr.v25i1.2062)
- R6. Ahmed HU et al. PROMIS. *Lancet* 2017;389:815-822. [doi:10.1016/S0140-6736(16)32401-1](https://doi.org/10.1016/S0140-6736(16)32401-1)
- R7. Kasivisvanathan V et al. PRECISION. *N Engl J Med* 2018;378:1767-1777. [doi:10.1056/NEJMoa1801993](https://doi.org/10.1056/NEJMoa1801993)
- R10. EAU-EANM-ESTRO-ESUR-ISUP-SIOG Guidelines on Prostate Cancer, 2026 edition, ch. 5. https://uroweb.org/guidelines/prostate-cancer/chapter/diagnostic-evaluation
- R11. Wei JT et al. AUA/SUO Early Detection guideline, Part I. *J Urol* 2023;210:46-53. [doi:10.1097/JU.0000000000003491](https://doi.org/10.1097/JU.0000000000003491)
- R12. Wei JT et al. AUA/SUO guideline, Part II. *J Urol* 2023;210:54-63. [doi:10.1097/JU.0000000000003492](https://doi.org/10.1097/JU.0000000000003492)
- R13. Lin DW et al. Updates to the AUA/SUO guideline (2026). *J Urol* 2026;215:491-501. [doi:10.1097/JU.0000000000004995](https://doi.org/10.1097/JU.0000000000004995) (abstract only)
- R14. Ng ABCD et al. PRIME. *JAMA* 2025;334:1170-1179. [doi:10.1001/jama.2025.13722](https://doi.org/10.1001/jama.2025.13722)
- R15. Giganti F et al. PI-QUAL v1. *Eur Urol Oncol* 2020;3:615-619. [doi:10.1016/j.euo.2020.06.007](https://doi.org/10.1016/j.euo.2020.06.007)
- R16. de Rooij M et al. PI-QUAL v2. *Eur Radiol* 2024;34:7068-7079. [doi:10.1007/s00330-024-10795-4](https://doi.org/10.1007/s00330-024-10795-4)
- R18. Alis D et al. Deep learning image-quality assessment in bpMRI. *Eur J Radiol* 2023;165:110924. [doi:10.1016/j.ejrad.2023.110924](https://doi.org/10.1016/j.ejrad.2023.110924)
- R20. AI-accelerated prostate MRI: a systematic review. *Br J Radiol* 2024;97:1234-1242. [doi:10.1093/bjr/tqae093](https://doi.org/10.1093/bjr/tqae093)
- R21. Salvaggio G et al. Deep-learning segmentation with median-lobe enlargement. *Curr Probl Diagn Radiol* 2022;51:328-333. [doi:10.1067/j.cpradiol.2021.06.006](https://doi.org/10.1067/j.cpradiol.2021.06.006)
- R22. Schoots IG, Padhani AR. Risk-adapted biopsy decision with MRI and PSA density. *BJU Int* 2021;127:175-178. [doi:10.1111/bju.15277](https://doi.org/10.1111/bju.15277)
- R23. Englman C et al. PRECISE v2. *Eur Urol* 2024;86:240-255. [doi:10.1016/j.eururo.2024.03.014](https://doi.org/10.1016/j.eururo.2024.03.014)
- R24. AI-enabled MRI surveillance of prostate cancer (narrative review). *Abdom Radiol* 2026. [doi:10.1007/s00261-026-05634-7](https://doi.org/10.1007/s00261-026-05634-7)
- R25. Saha A et al. PI-CAI. *Lancet Oncol* 2024;25:879-887. [doi:10.1016/S1470-2045(24)00220-1](https://doi.org/10.1016/S1470-2045(24)00220-1)
- R26. Sushentsev N et al. Systematic review of AI for csPCa detection. *Insights Imaging* 2022;13:59. [doi:10.1186/s13244-022-01199-3](https://doi.org/10.1186/s13244-022-01199-3)
- R27. Oerther B et al. Cancer detection rates of PI-RADS v2.1 categories. *Prostate Cancer Prostatic Dis* 2022;25:256-263. [doi:10.1038/s41391-021-00417-1](https://doi.org/10.1038/s41391-021-00417-1)
- R28. Mazzone E et al. PPV of PI-RADS v2. *Eur Urol Oncol* 2021;4:697-713. [doi:10.1016/j.euo.2020.12.004](https://doi.org/10.1016/j.euo.2020.12.004)
- R29. Westphalen AC et al. PPV variability across 26 centres. *Radiology* 2020;296:76-84. [doi:10.1148/radiol.2020190646](https://doi.org/10.1148/radiol.2020190646)
- R30. Ponsiglione A, Schoots IG, Padhani AR. The evolving PI-RADS paradigm. *Cancer Imaging* 2026;26:86. [doi:10.1186/s40644-026-01035-7](https://doi.org/10.1186/s40644-026-01035-7)
- R33. Park KJ et al. Inter-reader agreement, PI-RADS v2. *J Urol* 2020;204:661-670. [doi:10.1097/JU.0000000000001200](https://doi.org/10.1097/JU.0000000000001200)
- R34. Wen J et al. Inter-reader agreement, PI-RADS v2.1. *Front Oncol* 2022;12:1013941. [doi:10.3389/fonc.2022.1013941](https://doi.org/10.3389/fonc.2022.1013941)
- R37. Epstein JI et al. 2014 ISUP grading conference. *Am J Surg Pathol* 2016;40:244-252. [doi:10.1097/PAS.0000000000000530](https://doi.org/10.1097/PAS.0000000000000530)
- R38. van Leenders GJLH et al. 2019 ISUP grading conference. *Am J Surg Pathol* 2020;44:e87-e99. [doi:10.1097/PAS.0000000000001497](https://doi.org/10.1097/PAS.0000000000001497)
- R39. Epstein JI et al. 2019 GUPS white paper. *Arch Pathol Lab Med* 2021;145:461-493. PMID 32589068.

**Not yet verified:**
- The ACR PI-RADS v2.1 PDF could not be opened (it redirects to a login
  page). The v2.1 details come from Turkbey 2019 and Scott 2021.
- The full text of the AUA 2026 amendment and the PI-QUAL v2 category names
  were not read.
