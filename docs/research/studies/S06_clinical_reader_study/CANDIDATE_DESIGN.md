# S06 candidate design (proposed, draft v0.1)

**Status: CANDIDATE DESIGN for clinical and methodological review
(2026-12-25).**
- **Not approved.**
- No physician has been recruited, no case has been selected or
  distributed, and no ethics application has been made.
- This document must not be presented as an approved study.

> **Lead decision D-24.35 (2026-12-25):**
> - Only planning for an exploratory clinical consultation is approved.
> - Usability comes before any formal reader study.
> - **All of these numbers are provisional:**
>   - case sources (§8);
>   - reader numbers and sample sizes (§3, §6);
>   - the rate of deliberately incorrect AI outputs (about 15–20% in §4).
> - No recruitment, case selection or image distribution.

## 1. Question

**Main question:** do radiologists read prostate MRI more accurately and rely
on AI more appropriately when the AI gives **evidence** (where, how large,
which sequence, independently checked) rather than a **cancer-risk score and
lesion map**?

**Terms:**
- **Appropriate reliance:** following the AI when it is right, and
  overriding it when it is wrong.
- **Over-reliance (automation bias):** following it when it is wrong.
- **Under-reliance:** ignoring it when it is right.

## 2. Candidate reader conditions

| Code | Condition | What the reader sees | AI component needed | Exists in this project today? |
|---|---|---|---|---|
| **A0** | Radiologist alone | Images (+ PSA, age) | — | Yes |
| **A1** | AI-assisted lesion localization | Candidate lesion map + per-lesion score | A lesion detector | **No.** The project's CNNs are patient-level classifiers. |
| **A2** | AI-assisted quantitative measurements | Gland volume, PSA density, lesion diameter, ADC in the region | Validated segmentation (S03 E2/E3) | Partly (AI gland masks; not locally validated) |
| **A3** | AI-generated imaging description | Short text: location, size, signal on each sequence | A VLM or template generator | **No validated generator.** S02 expects near-chance image grounding. |
| **A4** | AI description + independent evidence verification | A3 text, with S03 verdicts and evidence beside each claim | S03 verifier | **No** (S03 is a proposal) |

**Recommended primary comparison (three arms):** A0 vs A1 (score + map; the
active comparator used in the literature) vs A4 (verified evidence). A2 and
A3 are secondary or explored in the usability stage. Five arms in one MRMC
study would be too heavy
([FEASIBILITY_ASSESSMENT.md](FEASIBILITY_ASSESSMENT.md) §3).

**The key feasibility problem:** the AI components for A1, A3 and A4 do not
exist in validated form. There are two options:

| Option | Description | Strength | Weakness |
|---|---|---|---|
| **Real AI** | Wait until S02/S03 (and a lesion detector) are built and validated | The tested AI is real | Years away. The result mixes "form of assistance" with "quality of this particular AI". |
| **Controlled (simulated) AI** | AI outputs constructed from reference annotations with a **pre-set error rate and error types**, the same in every arm (as in Dratsch 2023, Bernstein 2023, Gaube 2026) | Isolates the **form** of assistance at matched accuracy; available sooner; measures automation bias directly | Needs ethics approval for deception and a debrief. Does not evaluate any real model. |

**Recommendation for review:** controlled AI for the formal study, with the
same underlying "AI judgement" rendered as a score+map (A1) or as verified
evidence (A4). Real-AI arms only after S02/S03 succeed.

## 3. Staged plan

| Stage | Purpose | Size (planning) | Output |
|---|---|---|---|
| **Stage 0: clinical consultation** | Confirm relevance; answer S03/S06 clinical questions; choose the conditions | 2–4 radiologists, about 1–2 h | Decision on arms and endpoints |
| **Stage 1: usability study** (DECIDE-AI style; recommended **before** any formal reader study) | Display design; whether readers engage with evidence; time per case; misunderstandings | 5–8 radiologists × 10–20 non-study cases; think-aloud; SUS; workload (e.g. NASA-TLX) | Revised display; engagement rate; time estimates |
| **Stage 2: pilot MRMC** | Variance components for sample size; check washout and logistics | 4–6 readers × 40–60 cases, all arms | Sizing inputs (Hillis–Schartz / iMRMC) |
| **Stage 3: formal MRMC** | The comparison | Planning guess **≥ 8–12 readers × ≥ 150–200 cases** for A1 vs A4; sized formally from Stage 2 | Primary result |

**Why a usability study first:**
1. Prostate studies show that readers often ignore AI (Arslan 2023: 0–1.9% of
   scores changed).
2. Evidence displays are new, and it is not known how readers will use them.
3. The time per case for an evidence display is unknown, and it drives
   feasibility.
4. DECIDE-AI recommends early human-factors evaluation before comparative
   studies.

## 4. Formal study design (Stage 3 candidate)

| Element | Proposal |
|---|---|
| Design | Split-plot MRMC: reader groups each read a case block under all arms across sessions (Obuchowski 2012). Each reader sees each case once per arm, with sessions separated by a washout. |
| Randomization | Arm order counterbalanced across reader groups (Latin square; Gaube 2026 used 6 order groups). Case order randomized within sessions with a fixed seed. |
| Washout | ≥ 4 weeks between sessions that contain the same case (Sun 2023, 2025) |
| Blinding | Readers blinded to the reference standard, to the case prevalence and to other readers. Not blinded to the arm (impossible). The analysts are blinded to arm labels until the analysis code is frozen. |
| Primary reading | **Independent** (not sequential "unaided then aided" on the same case), to avoid built-in anchoring |
| Cases | Enriched (about 40–50% csPCa), with **seeded AI errors in about 15–20%** of cases (false lesion, missed lesion, wrong zone or side, wrong size). Same seeded cases in A1 and A4. |
| Reference standard | Histopathology (targeted + systematic biopsy or prostatectomy), plus follow-up for MRI-negative cases, as in PI-CAI |
| Reader task | Per lesion: location (sector), PI-RADS category, size. Per patient: highest PI-RADS; biopsy recommendation (yes/no); confidence (1–5). |

## 5. Endpoints

| Type | Endpoint |
|---|---|
| **Primary (candidate; to be decided at review)** | Option 1: patient-level AUROC for csPCa (highest PI-RADS as the rating), A4 vs A1. Option 2 (recommended if the pilot shows small AUROC differences): **accuracy on seeded-error cases** (over-reliance), A4 vs A1. |
| Secondary | Lesion-level sensitivity and PPV (they can move in opposite directions; Gelikman 2025); sextant-level localisation; inter-reader κ; size agreement (coverage probability or ICC); beneficial vs harmful answer switches; under-reliance on correct AI; time per case; confidence calibration; errors in readers' final statements (hallucination carried over from A3/A4 text) |
| Usability | SUS; workload; qualitative themes |

## 6. Statistical methods (candidate)

- **AUROC endpoints:** Obuchowski–Rockette with the Hillis degrees of freedom
  (random readers and cases), using iMRMC or the RJafroc / MRMCaov packages.
  Split-plot variance structure.
- **Binary endpoints** (seeded-error accuracy, switches): mixed-effects
  logistic regression, with crossed random effects for reader and case and
  fixed effects for arm, session and order.
- **Agreement:** MRMC U-statistic agreement (Gallas 2016) or a patient
  cluster bootstrap.
- **Multiplicity:** one primary endpoint. Secondary endpoints are reported
  with CIs. Holm only if the lead pre-specifies several primary comparisons.
- **Sample size:** from Stage 2 variance components with the Hillis–Schartz
  program. A 0.03 ΔAUROC between two assisted arms is likely to need large
  numbers. Twilt 2025 used 61 readers, each reading 60 of 360 cases (6 sub-studies), to estimate a 0.033
  difference against **unassisted** reading.
- **Pre-registration** of the protocol and the analysis plan before Stage 3
  (e.g. OSF or ClinicalTrials.gov, as appropriate).
- **Reporting:** CLAIM 2024, STARD-AI and DECIDE-AI (Stages 1–2).

## 7. Automation-bias safeguards

- Readers are told before consent that some AI outputs **may be incorrect**,
  and the proportion may be withheld.
- They are fully debriefed after the final session.
- The deception element and the debrief need ethics approval.
- No reader's individual performance is reported by name. Results are
  reported in aggregate or by reader code.
- No case result is fed back into clinical care. The study uses retrospective
  cases only.

## 8. Case source (unresolved; a key decision)

| Option | Status | Issue |
|---|---|---|
| PI-CAI development pool | Used to train the project's CNNs | Not independent of any PI-CAI-trained AI. Acceptable only for the controlled-AI design, where no trained model is evaluated. |
| PI-CAI research test (444) | Already observed | Allowed only for locked, approved configurations, with every look logged. Needs explicit lead approval. |
| UCLA (Prostate-MRI-US-Biopsy) | Reserved for pre-specified VLM evaluations | Needs its own protocol. It uses a different reference standard (biopsy, no PI-RADS). |
| UCSF ProstateMR | Unopened | No access request without approval |
| **A clinical partner's own retrospective cases** | Not available | **Most clinically relevant.** Needs a partner, ethics approval and a data agreement ([CLINICAL_COLLABORATION_REQUIREMENTS.md](CLINICAL_COLLABORATION_REQUIREMENTS.md)). |

Public datasets are de-identified, but reading cases that radiologists may
have seen in published challenges (PI-CAI was read by 62 radiologists) adds a
recall risk. This is recorded as a limitation.
