# R05 literature inventory (scoping stage, 2026-12-25)

**Status: EXPLORATORY.**
- These are published or preprint records as reported by their authors.
- Full tables (DOIs, verification level, error categories, reference
  standards, limitations) and the search log (20 PubMed queries, more than 40
  arXiv lookups plus 8 field queries, 4 web queries) are in
  [evidence/R05_reporting_findings.md](evidence/R05_reporting_findings.md).

**Status marks:**

| Mark | Meaning |
|---|---|
| PR | Peer-reviewed |
| CONF | Peer-reviewed conference or workshop |
| PP | Preprint |
| ABS | Abstract only |
| FT | Full text read |

**Input-type rule (from the user's brief).**
- **TXT** models read report text and never see the MRI.
- **IMG** models read MRI pixels.

The two are listed separately throughout.

## 1. Text-only (TXT) prostate MRI report studies: 24 records

None of these models sees an image.

| Group | Records | Typical finding (author-reported) |
|---|---|---|
| **Field extraction** | Di Palma 2025 *Tomography* (FT); Odisho 2026 *JCO CCI*; Dykstra 2026 *JCO CCI*; Culnan 2025 *JCO CCI* (rule-based); Wang MK 2026 *J Urol*; Aksglæde 2026 *BJU Int*; Strata 2025 *Sci Rep*; Lee VA 2026 (medRxiv, PP); Collado-Montañez 2024 *MBEC* | Stated fields extracted at about 93–99%. **Lesion location is the weakest field** (Odisho: 87.7% at the base). Ambiguous wording causes most misses |
| **Completeness and quality assurance** | Zhang D 2023 *Acad Radiol* (150 of 344 "no info" reports had no numeric PI-RADS in the impression); Ventimiglia 2026 *Scand J Urol* (reports with an identifiable PI-RADS rose from 38% to 83%) | Real reports often omit required elements |
| **PI-RADS assigned or inferred** | Firoozeh 2026 *Radiol Imaging Cancer*; Kadirli 2026 *Eur J Radiol*; Lee KL 2025 *BJR*; Akdal Dölek 2026 *BMC Urol*; Wen 2026 *Front Oncol*; Zhang S 2026 *Acad Radiol* | Close to a lookup when the report is structured (κ 0.89–0.91). Inference is weaker (Kadirli κ 0.54; **transition zone κ 0.08**; wrong DWI subscore most common). **PI-RADS 3 is the weak class.** Bard produced "PI-RADS 6" twice. Over-calling, with low specificity |
| **Grade or csPCa from report text** | Niu 2026 *Abdom Radiol*; Qiu 2026 *Zhonghua Wai Ke Za Zhi*; Shi 2025 *Mil Med Res* (FT: text only, despite the title) | ISUP accuracy 33–50% vs a senior radiologist's 73–76% |
| **Patient summaries** | Chung EM 2023 *Digit Health* (5 reports) | Harm rated 3.5/5 |
| **Perspective** | **Cavallo 2026** *Abdom Radiol* (ABS) | Names wrong laterality, sector, size, hallucinated measurements, flipped negations and overconfidence. Recommends bounded tasks and "no new facts" generation |

## 2. Image-based prostate MRI work: 13 records

| Record | Status | Input | What it shows |
|---|---|---|---|
| A4-MR (arXiv 2610.13056) | PP, FT | IMG→TXT | The **only quantitative prostate report-generation test** (60 studies; fields PI-RADS ≥ 4 and volume read from the generated text). Balanced accuracy 60.0 ("weak signal"); zero-shot VLMs at or below chance |
| EmbeddingProstate (arXiv 2611.35785) | PP, FT | IMG (text used in training) | Image→report retrieval, R@10 about 0.40. No generated text |
| Prost-LM (*npj Digit Med* 2026) | PR, FT | IMG+TXT (report as input) | Report text at inference; specificity falls from 87.9% internally to 16–42% externally at about 95% sensitivity |
| Wang Y, *QIMS* 2026 | PR | IMG ± history ± description | **Images did not improve correctness** (OR 0.89, p = 0.52) |
| Ma 2025, ICML (MedRationale) | CONF | IMG→TXT (retrieved rationales) | Visual-evidence accuracy and expert factuality ratings (see the R01 evidence file for numbers) |
| PICG (arXiv 2405.08786; MICCAI 2024 per R01) | CONF / PP | IMG + guideline text | PI-RADS scoring only |
| KAMP-Net (*MedIA*) | PR, ABS | IMG + knowledge prompts | Diagnosis and localisation |
| Align-then-Refine (EMBC 2026) | CONF | IMG + fixed prompt | Segmentation |
| Wang K (*Acad Radiol* 2026) | PR, ABS | IMG | MedGemma used as a classifier |
| Hu 2026, "Policy optimized MedGemma" (*npj Digit Med*) | PR | IMG → structured rationale | Reward includes factuality, grounding and consistency. Audit: 7.5% unsupported assertions (R01 evidence) |
| Khoramfar (arXiv 2611.36166) | PP | IMG to general VLMs | Near chance on PI-CAI |
| Bosma 2023 / Chen 2024 RG-SSL | PR / PP | Report → training labels | Report sector and count used as weak supervision |
| CCELLA (*IEEE TBME*) | PR | TXT→IMG | Image synthesis; out of scope |

**Not found:**
- a peer-reviewed study that generates free-text prostate MRI reports and
  scores them for clinical errors;
- a prostate MRI VQA benchmark;
- grounding of report phrases to sector or zone at evaluation time.

## 3. Report-evaluation methods from other modalities

| Method | Status | Modality validated | Validation against radiologists |
|---|---|---|---|
| BLEU / ROUGE / METEOR; BERTScore | — | — | Weak (BERTScore Kendall τ 0.49 on ReXVal) |
| F1-CheXbert | CONF (EMNLP 2020) | Chest X-ray | Labeler validated |
| RadGraph F1; RadCliQ | PR (NeurIPS 2021; *Patterns* 2023) | Chest X-ray | τ 0.57 / 0.61 |
| **GREEN** | CONF (Findings of EMNLP 2024), FT | Chest X-ray (plus 15 CT pairs) | τ 0.63 vs inter-expert 0.81. **No radiologist validation outside chest X-ray** |
| RaTEScore | CONF (EMNLP 2024) | Multi-domain | Human-preference benchmark |
| FineRadScore; CheXprompt | PP; PR (*Nat Commun* 2025) | Chest X-ray | Reported alignment |
| **RadFact** (MAIRA-2) | PP, FT | Chest X-ray | The metric itself was not validated against radiologists |
| ReXErr; ReXrank; RadEval | PP | Chest X-ray / multi | Error categories built with radiologists; more than 450 expert error labels (RadEval) |
| HeadCT-ONE | PP | Head CT | Aligns with radiologists on significant errors |
| **RadMatch** | PP | Chest X-ray + body CT | Reaches inter-expert agreement. **Many CT generators leave more significant errors than an image-blind normal template** |
| **CERA-Bench** | PP (Dec 2026) | Chest CT | **Best existing metric τ = 0.58**. Metrics change with the format of the reference report alone |
| AtomiMed | PP | X-ray, CT, MRI, US | Higher correlation (abstract) |
| ReXTrust | CONF (workshop) | Chest X-ray | Finding-level AUROC 0.875 (needs access to model internals) |
| FactCheXcker | CONF (CVPR 2025) | Chest X-ray | Reduces measurement hallucination |
| **Phrase-grounded fact-checking** | CONF (MICCAI 2025) | Chest X-ray | Checks finding–location pairs against the image; trained on synthetic perturbations |
| Med-HallMark, ProbMed, CARES, MedHEval | Mixed | VQA | Hallucination benchmarks (VQA only) |
| Discrete semantic entropy filtering (Wienholt, *Eur Radiol* 2026) | PR, ABS | VQA + CT/MRI cases | Abstains on questions likely to be hallucinated |
| Error detection in **human-written** reports | PR (Salam 2025; Sun 2025 *Radiology*; Schmidt 2024; Kim 2026; Li 2026; Zhou 2026; Wang 2026; Yang 2026; Pan 2025; López-Úbeda 2026; and others) | Mixed | Error categories include **negation, left/right**, numerical, omission/insertion, findings–impression mismatch. **No prostate MRI subset named** |

## 4. Grounding and evidence-linking

| Method | Status | Relevance (our inference) |
|---|---|---|
| MS-CXR / BioViL (ECCV 2022) | CONF | Phrase-to-box annotations. **No prostate equivalent** (phrase → sector or zone mask) |
| MAIRA-2 grounded reporting | PP, FT | The sentence + region format fits PI-RADS lesion entries |
| MedGrounder | PP | Each sentence maps to zero, one or many regions. Suits the many negative statements in prostate reports (EPE, SV, NVB) |
| **EviGround-CT** | PP | 3D sentence-to-volume grounding; reports an "unsupported positive finding rate". **Closest 3D analogue** |
| Evidence-linked CT reporting (Zheng 2026); FORA; Reg2RG | PP | Findings linked to a mask and a measurement line (analogue for size statements) |
| **AutoRG-Brain / RadGenome-Brain MRI** | PP | **Closest MRI analogue**: multi-sequence, pixel-grounded reports, radiologist workflow study |
| Hallucinated-prior suppression (several preprints) | PP | Relevant to PRECISE surveillance comparisons |
| **Walter-Rittel 2025**, *Eur J Radiol* | PR, ABS | **Radiologists named the correct sector in only 55% of reads** (71% with a sector map; algorithm 80%). Location "truth" is noisy |

## 5. Structured reporting in prostate MRI

| Record | Finding |
|---|---|
| Magnetta 2018 *AJR* | Structured reports improved completeness and urologists' ratings |
| Zhong 2020 *KJR* | Structured reports were preferred; fewer calls back to the radiologist |
| Caputo 2021 *World J Urol* | Structured reports improved clarity and urologists' confidence |
| Ponsiglione 2025 *Eur J Radiol* | Structured reports improved completeness and speed |
| Costa 2023 | Apical-lesion flag checked against whole-mount pathology |
| ESUR quality-improvement roadmap (Dias 2026) | Reporting varies widely |
| Laschena 2024; Messina 2026 | Proposed report items; PI-RADS, PRECISE and related systems |

No prostate-specific systematic review of structured reporting was found.
That search was not done in depth.

## 6. Reference standards for checking report statements

From evidence file §2G:
- **Cancer presence:** histopathology plus follow-up.
- **PI-RADS category:** reader consensus. A category is a reader judgement,
  not a pathology fact.
- **Location:**
  - expert re-read with a sector map;
  - whole-mount registration.

  Both are noisy.
- **Size and volume:** re-measurement or segmentation (AI volume error 4.3–31.4%, Song 2025).
- **Signal descriptors:** only an independent re-read.
- **EPE, SV, NVB:** prostatectomy pathology, so only for patients who had surgery.
- **Change over time:** PRECISE comparison with prior scans.

## 7. Not verified or inaccessible

Listed in the evidence file §5. In particular:
- MedRationale numbers (search summary only in the R05 pass; R01 read the full text);
- whether the CheXprompt judge sees images;
- the composition of RaTE-Eval;
- truncated abstracts;
- Embase, Scopus, IEEE, the ACL Anthology and Google Scholar were not searched;
- **every review-overlap rating is based on abstracts only.**

## Added after the full-text check (2026-12-25)

Six primary methods for image-grounded, sentence- or claim-level hallucination detection were missing from this inventory. All are arXiv preprints, read at **abstract level only**, mostly chest X-ray, and **none is prostate**:

| arXiv ID | Short description |
|---|---|
| 2611.00785 (CheXPoT) | Presence checks against a Grad-CAM evidence table |
| 2411.00299 (RadFlag) | Hallucination flagging in generated reports (details to confirm from the full text) |
| 2510.23217 | Process-reward sentence-level verification |
| 2606.18609 | Counter-evidence verification |
| 2606.28520 | Counterfactual visual-grounding uncertainty |
| 2612.14150 (RadXAI) | Report verification (details to confirm from the full text) |

- Cavallo 2026 is still **abstract only**. Its abstract does not mention checking against the images. Every overlap rating in R05 still rests on abstracts.
- A cited "Survey of Medical Hallucination…" (ACL Findings 2025) **could not be verified**. Do not cite it until located.
- Recommendation (proposed): the verification-methods part of R05 becomes S03's background; see the [novelty verification matrix](../../NOVELTY_VERIFICATION_MATRIX.md).
