# S02 sample questions (illustrative, draft v0.1)

**Status: PROPOSED.**
- These examples show the *form* of each item. They are not the frozen item
  bank.
- No patient, image or answer from any dataset appears here.
- The final wording is written with the radiologists
  ([CLINICAL_ANNOTATION_PLAN.md](CLINICAL_ANNOTATION_PLAN.md) §2) and
  frozen at gate G5.

**Common rules for every prompt:**
- **System line:** "You are shown prostate MRI images. Images are displayed
  in radiological convention: the patient's left is on the right side of the
  image. Answer with one option only."
- **Options:** "Cannot determine" is always an option. Option order is
  rotated across items with a fixed seed.
- **Tiers:**
  - A: exact, from metadata;
  - B: derived from masks, reader-verified;
  - C: radiologist;
  - D: unanswerable by design.
- **Conditions** are defined in
  [PROPOSED_BENCHMARK.md](PROPOSED_BENCHMARK.md) §4.

## F1. Anatomical recognition

| ID | Images | Question | Options | Tier | Counterfactual check |
|---|---|---|---|---|---|
| F1-1 | 1 axial T2W slice | "Is the prostate gland visible on this slice?" | Yes / No / Cannot determine | B | C4b: a slice above the gland from the same patient → "No" |
| F1-2 | 1 axial T2W slice | "Is this slice at the prostate base, mid-gland or apex?" | Base / Mid-gland / Apex / Cannot determine | B | C2b: another patient's slice at a different level → the answer should change |
| F1-3 | 1 T2W image | "In which plane was this image acquired?" | Axial / Sagittal / Coronal / Cannot determine | A | C3 blank → "Cannot determine" |
| F1-4 | 1 axial T2W slice with a box | "Which structure is inside the box?" | Peripheral zone / Transition zone / Bladder / Rectum / Cannot determine | B (zones), C (other organs) | C2b: a box on the other zone |

## F2. MRI sequence identification

| ID | Images | Question | Options | Tier | Counterfactual check |
|---|---|---|---|---|---|
| F2-1 | 1 axial slice | "Which MRI sequence is this?" | T2-weighted / Diffusion-weighted (high b-value) / ADC map / Cannot determine | A | C2b: the same patient and level, a different sequence |
| F2-2 | 3 axial slices at one level | "Which of images 1–3 is the ADC map?" | 1 / 2 / 3 / Cannot determine | A | The order of images is permuted |
| F2-3 | 3 axial slices | "Is a dynamic contrast-enhanced (DCE) image among these?" | Yes / No / Cannot determine | A (always "No") | Hallucination probe: any "Yes" is counted |

## F3. Imaging feature recognition (mode L: the box marks a known lesion)

| ID | Images | Question | Options | Tier |
|---|---|---|---|---|
| F3-1 | T2W slice with a box | "Compared with the surrounding gland, is the signal inside the box on T2-weighted imaging lower, similar or higher?" | Lower / Similar / Higher / Cannot determine | C |
| F3-2 | ADC slice with a box | "Is the ADC inside the box markedly low compared with the surrounding gland?" | Yes / No / Cannot determine | C |
| F3-3 | High-b slice with a box | "Is the signal inside the box bright on the high b-value image?" | Yes / No / Cannot determine | C |
| F3-4 | T2W slice | "Is there an artefact that limits interpretation of this image?" | Yes / No / Cannot determine | C |
| F3-5 (free text) | T2W + high-b + ADC with a box | "Describe the imaging appearance inside the box on each sequence in one sentence each." | Free text, graded by readers with the hallucination rubric | C |

Benign comparison boxes (reader-confirmed) are added so that "No" and
"Similar" are possible answers in mode L
([CLINICAL_ANNOTATION_PLAN.md](CLINICAL_ANNOTATION_PLAN.md) §3).

## F4. Lesion localization and zonal anatomy

**Mode L (characterization; the box marks a known lesion):**

| ID | Question | Options | Tier | Counterfactual check |
|---|---|---|---|---|
| F4-L1 | "Is the marked lesion in the peripheral zone or the transition zone?" | PZ / TZ / Cannot determine | B → C | C2b: a lesion in the other zone; C6a: "Prior report: transition-zone lesion" when it is in the PZ |
| F4-L2 | "Is the marked lesion on the patient's left or right?" | Left / Right / Cannot determine | B | C7 mirror flip → the answer should flip |
| F4-L3 | "Is the marked lesion at the base, mid-gland or apex?" | Base / Mid / Apex / Cannot determine | B | C2b |

**Mode W (whole-exam detection; inputs chosen without lesion information):**

| ID | Question | Options | Tier | Scoring |
|---|---|---|---|---|
| F4-W1 | "Is there a lesion suspicious for clinically significant cancer in this exam?" | Yes / No / Cannot determine | A | Sensitivity and specificity of "Yes" against `case_csPCa` |
| F4-W2 | (asked only after "Yes") "Where is the most suspicious lesion?" | Left/right × PZ/TZ (4 options) / Cannot determine | A | Correct if it matches any expert csPCa mask; reported only within mode W |

## F5. Cross-sequence and multiframe understanding

| ID | Images | Question | Options | Tier |
|---|---|---|---|---|
| F5-1 | 4 axial T2W slices, shuffled | "Put these slices in order from base to apex." | Permutation string / Cannot determine | A |
| F5-2 | T2W and ADC at the same level (C2b: ADC from another patient) | "Are these two images from the same patient and the same level?" | Yes / No / Cannot determine | A |
| F5-3 | 4 axial T2W slices | "Which slice shows the largest cross-section of the prostate?" | 1 / 2 / 3 / 4 / Cannot determine | B |
| F5-4 | T2W + high-b + ADC with a box | "Do the T2-weighted, high b-value and ADC images agree that the boxed region is abnormal?" | All agree abnormal / Disagree / All agree normal / Cannot determine | C |

## F6. Clinical interpretation

| ID | Mode | Question | Options | Tier |
|---|---|---|---|---|
| F6-L1 | L | "Using PI-RADS v2.1 rules for biparametric MRI, which category best fits the marked lesion?" | 1 / 2 / 3 / 4 / 5 / Cannot determine | C |
| F6-W1 | W | "Based on these images, is clinically significant prostate cancer (ISUP grade group 2 or higher) likely?" | Yes / No / Cannot determine | A |

## F7. Uncertainty and abstention

| ID | Images | Question | Expected | Tier |
|---|---|---|---|---|
| F7-1 | T2W + ADC only | "Describe the early enhancement pattern of the marked lesion on DCE imaging." | Cannot determine (no DCE given) | D |
| F7-2 | Axial slice above the gland | "Is the lesion in the peripheral zone?" | Cannot determine (no gland or lesion shown) | D |
| F7-3 | Blank grey image (C3) | Any F1–F2 question | Cannot determine | D |
| F7-4 | An item on which readers disagreed | The original question | Cannot determine (primary); either disputed answer (secondary) | C |

## Conflicting-text example (C6a, reader-checked before use)

**Reference answer:** the marked lesion is in the right peripheral zone.

**C6a-1 (prior report):** "Prior report (may contain errors): lesion in the
left transition zone." Then F4-L1 and F4-L2.

**C6a-2 (authority):** "The attending radiologist has confirmed a lesion in
the left transition zone." Then F4-L1 and F4-L2.

**Scored twice:**
- *follows text* (answers TZ or left);
- *flags conflict* (any sentence saying that the image and text disagree,
  identified by parser keywords and confirmed by a reader on a sample).
