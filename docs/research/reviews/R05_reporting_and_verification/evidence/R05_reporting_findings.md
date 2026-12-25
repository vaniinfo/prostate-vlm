# R05 literature findings: generative AI in prostate MRI reporting, from structured information extraction to image-grounded clinical verification

**Prepared:** 2026-12-25 (literature-research subagent; scoping input only, not a manuscript)
**Scope:** prostate MRI reporting. Other-modality methods are included only as candidates to adapt.
**Rules followed:** primary sources only; nothing cited from memory; no datasets or weights downloaded; no patient-level data inspected; no project or user details sent to external services.

## 0. Conventions

**Verification level (VL)**

| Code | Meaning |
|---|---|
| FT | Full text, or the relevant section of it, read in this session or in earlier project work recorded in `docs/evidence/literature.csv` as `verified_fulltext`. |
| ABS | PubMed or arXiv abstract and metadata read in this session. |
| CSV | Taken from an existing `literature.csv` record (`verified_record`). Not re-opened this session. |
| SRCH | Known only from a search-engine summary. Treat as unverified. |

**Status:** PEER-REVIEWED, PREPRINT, or INACCESSIBLE-FULL-TEXT.

**Input type**

| Code | Meaning |
|---|---|
| TXT | The model only ever sees text. |
| IMG | Image input with a label or mask output (no free text). |
| IMG+TXT | Image plus text input, such as a prompt, clinical text or the report. |
| IMG→TXT | The model generates text from images. |
| TXT+BOX | Text plus bounding boxes or masks, with no image pixels given to the judge. |

**Results:** all performance figures are author-reported, with the source location (abstract, table or text) given in brackets.

**Our own inferences** are marked **[inference]**. They are not findings from the literature.

---

## 1. Search log

### 1.1 PubMed (PubMed MCP connector, searched 2026-12-25)

| # | Query (as submitted) | Filter | Hits | Screened | Retained |
|---|---|---|---|---|---|
| P1 | prostate MRI reports large language model | 2023– | 27 | 27 | 17 |
| P2 | prostate MRI natural language processing radiology reports extraction | – | 3 | 3 | 3 |
| P3 | prostate MRI structured reporting completeness | – | 49 | 25 | 3 |
| P4 | (prostate MRI) AND (structured report OR template) AND (urologist OR free-text OR narrative) | – | 67 | 30 | 7 |
| P5 | (GPT-4V OR GPT-4o OR Gemini OR multimodal large language model OR vision-language) AND prostate MRI images | 2023– | 12 | 12 | 4 |
| P6 | (prostate MRI report) AND (patient OR simplif OR readability) AND (ChatGPT OR large language model) | – | 23 | 23 | 2 |
| P7 | large language model error detection radiology reports | – | 60 | 20 | 12 |
| P8 | MedGemma prostate MRI | – | 2 | 2 | 2 |
| P9 | (large language models) AND (radiology report generation OR radiology reporting) AND (systematic review[pt] OR review[ti]) | 2024– | 108 | 25 | 5 |
| P10 | (large language model OR ChatGPT) AND (urology OR prostate cancer) AND systematic review[pt] | – | 47 | 20 | 1 |
| P11 | structured reporting radiology systematic review completeness | – | 59 | titles only | 0 (not screened in depth) |
| P12 | (large language model) AND (information extraction) AND (radiology reports) AND (review[pt] OR scoping) | – | 24 | 15 | 3 |
| P13 | (large language models OR generative AI) AND prostate cancer AND review[ti] AND (imaging OR MRI OR radiology) | 2024– | 8 | 8 | 1 |
| P14 | hallucination (vision-language OR multimodal large language) medical imaging review | 2024– | 36 | 15 | 3 |
| P15 | (PI-RADS) AND (natural language processing OR BERT OR text mining OR rule-based) AND report | – | 6 | 6 | 4 |
| P16 | (reference standard) AND (artificial intelligence) AND prostate MRI AND (position paper OR consensus OR checklist) | – | 12 | 12 | 5 |
| P17 | Saha A[au] AND PI-CAI AND Lancet Oncol | – | 1 | 1 | 1 |
| P18 | Yu F[au] AND Rajpurkar P[au] AND radiology report generation metrics | – | 1 | 1 | 1 |
| P19 | (uncertainty OR hedging) AND radiology reports AND (large language model OR NLP) | – | 68 | 15 | 0 |
| P20 | (prostate) AND (MRI report) AND (patient-friendly OR lay OR plain language) AND (LLM OR ChatGPT OR GPT-4) | – | 1 | 1 | 1 (duplicate) |

### 1.2 arXiv API (export.arxiv.org, searched 2026-12-25)

The searches were:
- ID lookups for 40 or more known identifiers, including GREEN, RaTEScore, FineRadScore, MAIRA-2, FactCheXcker, ReXErr, AutoRG-Brain, BioViL/MS-CXR, RadGraph, CheXbert, LLaVA-Rad/CheXprompt, ReXrank, RadEval, ReXTrust, RadMatch, CERA-Bench and AtomiMed.
- Field queries, with the hits examined:

| Query | Hits examined |
|---|---|
| `ti:RadEval` | 1 |
| `ti:ReXrank` | 1 |
| `abs:"report generation" AND abs:metric AND abs:CT AND abs:radiologist` | 8 |
| `ti:hallucination AND ti:radiology AND ti:report` | 4 |
| `ti:"phrase grounding" AND abs:radiology` | 5 |
| `abs:prostate AND abs:MRI AND abs:"language model"` | 5 |
| `ti:survey AND ti:"report generation"` | 2 |
| `ti:grounded AND ti:report AND (CT OR MRI)` | 8 |

### 1.3 Web search (general engine, searched 2026-12-25)

Four queries were run:
1. Prostate MRI report generation VLM on arXiv. No prostate-MRI report-generation paper was found other than A4-MR, EmbeddingProstate and MedRationale.
2. Prostate MRI VQA benchmark. None was found.
3. GPT-4V/4o on prostate MRI images. Only text-input studies were found, plus the QIMS 2026 image study.
4. "Why Is There a Tumor" (MedRationale). Found at ICML 2025 (PMLR 267) and PMC13131034.

### 1.4 Full-text pulls

| Source | What was checked |
|---|---|
| Shi et al. 2025 (Europe PMC XML) | Input type: text only |
| GREEN (arXiv HTML) | Error categories and validation |
| MAIRA-2 (arXiv HTML) | RadFact definitions |

A PMC page returned a reCAPTCHA wall, so Europe PMC was used instead.

### 1.5 Not searched

- Embase, Scopus, IEEE Xplore and ACL Anthology were not searched directly. ACL items were reached through arXiv `journal_ref` and comment fields.
- Google Scholar was not used.
- **Search recall outside PubMed and arXiv is therefore uncertain.**

---

## 2. Inventory

### 2A. Text-only (TXT) work on prostate MRI reports

**None of these models ever sees an image.** Where a result is reported against biopsy, the model is scoring the radiologist's description, not the MRI.

| # | Citation | DOI / ID | Status | VL | Task | Error categories examined | Reference standard | Key results (author-reported) | Limitations |
|---|---|---|---|---|---|---|---|---|---|
| T1 | Di Palma et al., *Tomography* 2025 | 10.3390/tomography11060069 | PEER-REVIEWED | FT (CSV) | Extracting dimensions, volume, PSAD and lesion features with 5 open LLMs (Italian reports) | Field-level extraction errors; lesion count | Radiologist manual annotation | Average feature score 98.0–98.6%; lesion count 88.4–94.0%; review time 43 s → 16 s (Table 7A; Results) | Single site and single annotator |
| T2 | Odisho et al., *JCO CCI* 2026 | 10.1200/CCI-24-00334 | PEER-REVIEWED | ABS | GPT-4 extraction of 15 fields from 424 reports | Field accuracy, including **lesion location** | Manual abstraction plus adjudicator | Fields above 95%; **lesion location at the base 87.7%** (lowest); run-to-run variability 0.14–3.61%, inversely related to accuracy (abstract) | Single site; closed model |
| T3 | Dykstra et al., *JCO CCI* 2026 (VA) | 10.1200/CCI-25-00314 | PEER-REVIEWED | ABS | Llama-3.3-70B / GPT-4o extraction of 30 phenotypes across pathology, MRI, CT, PSMA and bone-scan reports | PI-RADS, lesion location, lesion dimension, nodal and bone metastasis | Independent test sets | MRI: PI-RADS 98.0%, location 100%, dimension 100%; nodal/bone PPV on pelvic MRI 84.2–86.4%, "largely due to ambiguous language" (abstract) | Ambiguous wording is the main failure |
| T4 | Culnan et al., *JCO CCI* 2025 (VA, rule-based) | 10.1200/CCI-25-00085 | PEER-REVIEWED | ABS | Rule-based NLP for PI-RADS, PSAD, volume and dimensions | Field extraction | 250 hand-annotated MRI reports from 78 centres | F1: PI-RADS 93.7, PSAD 99.5, volume 95.7 (abstract) | Misses come from vague or unusual wording |
| T5 | Zhang D et al., *Acad Radiol* 2023 (Duke RegEx) | 10.1016/j.acra.2022.06.024 | PEER-REVIEWED | ABS | RegEx PI-RADS categorisation used as **reporting-quality QA** | Missing PI-RADS in the impression | 502 manually reviewed reports | Accuracy 92.6%, F1 0.871; **150 of 344 "no info" reports had no numeric PI-RADS in the impression** (abstract) | Rule-based; single system |
| T6 | Ventimiglia et al., *Scand J Urol* 2026 (Sweden) | 10.2340/sju.v61.45540 | PEER-REVIEWED | ABS | Rule-based extraction from 108,361 MRI reports | Missing PI-RADS | National register (NPCR) | Reports with an identifiable PI-RADS rose from 38% (2015–16) to 83% (2022–23); r = 0.94 against the register (abstract) | Only PI-RADS and volume |
| T7 | Wang MK et al., *J Urol* 2026 (Mayo registry) | 10.1097/JU.0000000000005387 | PEER-REVIEWED | ABS | Dual-LLM (Gemini Flash) consensus extraction of 20 MRI variables from 4,739 patients | Error rate per element | Human abstraction | Median MRI consensus-LLM error 0.17% vs human 1.01% (abstract) | Human abstraction is an imperfect reference |
| T8 | Aksglæde et al., *BJU Int* 2026 | 10.1111/bju.70558 | PEER-REVIEWED | ABS (CSV) | On-premise LLM extraction from 8,028 first MRIs, linked to pathology | Extraction accuracy | Three blinded chart-review validations | 5-year csPCa incidence 4.2% (PI-RADS 1–2) to 72% (PI-RADS 4–5) (abstract) | Extraction is a means, not the study outcome |
| T9 | Strata, *Sci Rep* 2025 | 10.1038/s41598-025-28767-z | PEER-REVIEWED | ABS | LoRA-tuned Llama-3.1-8B extraction (prostate MRI plus 3 pathology datasets) | Exact-match extraction | Second human annotator | Non-inferior to the second annotator; mean exact match 90.0 ± 1.7 (abstract) | Prostate MRI numbers are not separated in the abstract |
| T10 | Lee et al. (VA NLP), medRxiv 2026 | 10.64898/2026.07.12.26357886 | PREPRINT | CSV | NER vs generative LLM extraction pipelines | Field accuracy | Manual | Top configurations 89.3–95.5% (CSV, abstract via mirror) | medRxiv returned HTTP 429 |
| T11 | Collado-Montañez et al., *Med Biol Eng Comput* 2024 (Spanish) | 10.1007/s11517-024-03131-x | PEER-REVIEWED | ABS | RoBERTa vs XGBoost PI-RADS classification from Spanish reports; deployed as an API | Classification | Not stated in abstract | RoBERTa > XGBoost (qualitative, abstract) | No numbers in the abstract |
| T12 | Firoozeh et al., *Radiol Imaging Cancer* 2026 | 10.1148/rycan.250119 | PEER-REVIEWED | ABS | Zero-shot PI-RADS assignment from 500 structured reports with the score removed | Category agreement | 2 radiologists plus adjudicator; **biopsy** for diagnostic accuracy | LLM–radiologist agreement 94.7–95.7% (κ 0.89–0.91); GPT-4 Turbo scored higher than the radiologists (abstract) | Structured reports make this close to a lookup |
| T13 | Kadirli et al., *Eur J Radiol* 2026 | 10.1016/j.ejrad.2026.112838 | PEER-REVIEWED | ABS | PI-RADS **inference** from semi-structured text, 1,205 lesions | **Zone-aware** errors; error mechanisms; severity; reproducibility | Radiologist-assigned category | Exact agreement 72.9% (κ 0.538); **PZ κ 0.476 vs TZ κ 0.077**; wrong DWI subscore was the most common mechanism; PI-RADS 4–5 → 1–2 downgrades 1.6%; GPT-5.2 better but some invalid outputs (abstract) | Single centre |
| T14 | Lee KL et al., *BJR* 2025 | 10.1093/bjr/tqae236 | PEER-REVIEWED | ABS | PI-RADS from 100 reports | Category accuracy; **non-existent category** | Original report category | Accuracy GPT-4o-mini 83%, Gemini 79%, GPT-3.5/Bard 67%; **Bard output "PI-RADS 6" twice** (abstract; CSV) | Small sample; older models |
| T15 | Akdal Dölek et al., *BMC Urol* 2026 | 10.1186/s12894-025-02038-5 | PEER-REVIEWED | ABS | PI-RADS from 146 structured reports | Category agreement by risk group | 2-radiologist consensus | Weighted κ 0.664–0.867; **PI-RADS 3 is the weak class** (abstract) | Small; closed models |
| T16 | Wen et al., *Front Oncol* 2026 | 10.3389/fonc.2026.1743096 | PEER-REVIEWED | ABS | PI-RADS from free text, GPT-4o vs Gemini 2.5 vs 3 readers | Agreement; diagnostic accuracy | Expert reader; pathology for AUC | Expert–GPT AC1 0.42; AUC GPT 0.85, Gemini 0.84 vs readers 0.81–0.89; GPT sensitivity 100% with specificity about 31% at PI-RADS ≥ 3 (abstract; search summary) | Over-calling |
| T17 | Zhang et al., *Acad Radiol* 2026 | 10.1016/j.acra.2025.12.020 | PEER-REVIEWED | ABS | PI-RADS from bpMRI text reports, 210 patients | Sensitivity/specificity by zone | **Targeted-biopsy pathology** | LLMs: high sensitivity, very low specificity; the senior reader was best, especially in the TZ (abstract) | Single centre |
| T18 | Niu et al., *Abdom Radiol* 2026 | 10.1007/s00261-026-05492-3 | PEER-REVIEWED | ABS (CSV) | Inferring ISUP grade group from mpMRI text | Reproducibility; accuracy | Pathology | LLM 32.7–50.0% vs senior radiologist 72.7–76.0% (CSV, abstract) | Shows the limit of what report text can tell you |
| T19 | Qiu et al., *Zhonghua Wai Ke Za Zhi* 2026 | 10.3760/cma.j.cn112139-20250814-00402 | PEER-REVIEWED | ABS (CSV) | csPCa prediction from report text plus clinical data (LoRA Qwen3), 1,077 patients | Discrimination | Systematic biopsy | DeepSeek-R1 AUC 0.848; PCD-Qwen3 0.831 (abstract) | Article in Chinese |
| T20 | Shi et al., *Mil Med Res* 2025 | 10.1186/s40779-025-00621-3 | PEER-REVIEWED | FT (methods) | GPT-4 biopsy recommendation **from clinical data plus descriptive mpMRI reports** (**TXT confirmed**: "We input clinical data, descriptive mpMRI reports, and artificial determiners as prompts"), 2,299 patients | Recommendation accuracy; generated-report quality | Histopathology | 20.8% of the PI-RADS 3–4 subset could avoid biopsy; generated-report accuracy rated 82.8% on a 6-criterion scale (abstract and text) | Outputs judged on a subjective scale |
| T21 | Chung EM et al., *Digit Health* 2023 | 10.1177/20552076231221620 | PEER-REVIEWED | ABS | ChatGPT patient summaries of 5 prostate cancer MRI reports | Factual correctness, completeness, potential for harm (Likert) | 12 radiation oncologists' ratings | FK grade 9.6 → 5.0; correctness 4.0/5; harm 3.5/5; likelihood to send 3.1/5 (abstract) | n = 5 reports |
| T22 | (First author not recorded) "Can chatGPT-4o reliably standardize PSMA PET/CT and PET/MRI reports using PROMISE V2 criteria?", *EJNMMI Res* 2026 | 10.1186/s13550-026-01475-z | PEER-REVIEWED | ABS | Structured classification of PSMA reports (not prostate MRI; analogue) | miTNM accuracy | Expert classification | miTNM accuracy PET/CT 79.8% vs PET/MRI 91.0% (abstract) | Different modality; first author not checked |
| T23 | World J Mens Health 2024 (4 LLMs, simulated reports) | 10.5534/wjmh.240173 | PEER-REVIEWED | ABS | Information retrieval and risk assessment from simulated multi-modality stage IV reports | IR/RA accuracy | 3-adjudicator consensus | See abstract (not extracted) | Simulated reports |
| T24 | Cavallo et al., *Abdom Radiol* 2026 (Perspective) | 10.1007/s00261-026-05719-3 | PEER-REVIEWED (opinion) | ABS | Roadmap for LLMs in prostate MRI reporting | Names **wrong laterality, sector localisation, lesion size, hallucinated measurements, omitted qualifiers, flipped negations, overconfidence** | n/a | Recommends bounded tasks: extraction, completeness checks, QA, source-linked patient addenda; "no new facts" generation (abstract) | Opinion piece, not empirical |

**Pattern across 2A [inference]:**
- Copying a PI-RADS category or field that is already written in the report is accurate, at roughly 93–99%.
- *Inferring* a category from the description is clearly weaker. It is zone-dependent and fails most around PI-RADS 3 (T13, T15, T17).
- Location fields are the weakest of the extracted fields (T2: lesion location at the base, 87.7%).
- No TXT study checks report statements against the images.

### 2B. Image-based prostate MRI work (input type checked)

| # | Citation | DOI / ID | Status | VL | Input | Task | Errors / outputs evaluated | Reference standard | Key results | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | A4-MR (D'souza et al.) | arXiv:2610.13056 | PREPRINT | FT (CSV) | IMG→TXT | General 3D MRI VLM; **prostate report generation** test (60 studies) | PI-RADS ≥ 4 and gland volume **extracted from the generated report** | Report-derived labels | PI-RADS ≥ 4 balanced accuracy 60.0 ± 5.7 ("weak signal"); Qwen2.5-VL 50.0/48.8 and MedGemma-1.5-4B 43.8 zero-shot, at or below chance; volume MAE 16.7 cc vs 21.8 cc for a constant median (Table 8) | Proprietary prostate data; 250 training reports |
| I2 | EmbeddingProstate (Liu et al.) | arXiv:2611.35785 | PREPRINT | FT (CSV) | IMG+TXT (contrastive) | Image–report alignment and retrieval; distilled encoder | Retrieval R@10 | Paired reports | Image→report R@10 about 0.40 (Table 1c); csPCa AUROC 0.830–0.859 (Table 1a) | Reports not released; no generated text evaluated |
| I3 | Prost-LM (Wang C et al.), *npj Digit Med* 2026 | 10.1038/s41746-026-02670-x | PEER-REVIEWED | FT (CSV) | IMG+TXT (**report used as input**) + PSA | Multimodal LLM diagnosis; VQA training set built from reports with GPT-4 (search summary) | csPCa AUC | Pathology | Internal AUC 0.954; PI-CAI 0.829, Prostate158 0.825; specificity at about 95% sensitivity falls from 87.9% internal to 16.2–42.3% external (CSV) | Report text as input may leak the label; inconsistent patient counts |
| I4 | Wang et al., *QIMS* 2026 | 10.21037/qims-2026-1778 | PEER-REVIEWED | ABS | **IMG** (9 JPEG key images: T2W/DWI/ADC) ± history ± radiologist description, given to ChatGPT | PI-RADS 3–4 risk stratification | csPCa discrimination; ablation of each input | Histopathology | I+H+D AUC 0.817; the **image did not improve correctness (OR 0.89, p = 0.52)**, while the description did (OR 3.64) (abstract) | Constrained 2D input; closed model |
| I5 | MedRationale, Ma et al., ICML 2025 (PMLR 267:41992–42008; PMC13131034) | proceedings.mlr.press/v267/ma25k | PEER-REVIEWED | SRCH plus project registry | IMG→TXT plus masks | Rationale generation with visual evidence; 1,500 PI-CAI cases, 180K rationales from radiologist PI-RADS reports | Rationale accuracy; visual evidence (Relevant Mass Accuracy); expert ratings of coherence, consistency, comprehensiveness and factuality | Research reports written by MSK radiologists for the study | Not extracted (search summary only) | Reports were written for research, not clinical care, and are not released (`DATASET_REGISTRY.csv`) |
| I6 | Zhang T et al., "Incorporating Clinical Guidelines through Adapting MLLM for PI-RADS Scoring" | arXiv:2405.08786 | PREPRINT (venue not found) | ABS | IMG (3D MRI) + guideline text as instruction | PI-RADS scoring with an MLLM distilled from guideline-guided features | Scoring accuracy | Public development set, in-house test | "Improves performance of current scoring networks" (abstract, qualitative) | No generated report |
| I7 | KAMP-Net (Yuan et al.), *Med Image Anal* 2026/27 | 10.1016/j.media.2026.104363 | PEER-REVIEWED | ABS | IMG+TXT (PI-RADS knowledge prompts) | Zone-aware VLM diagnosis and lesion localisation | Patient-level diagnosis, localisation; human-in-loop for PI-RADS 3 | 2 public + 1 private + external private dataset | "Competitive"; fewer false positives in PI-RADS 3 with the human-in-loop step (abstract) | Not report generation |
| I8 | Sun C et al., "Align then Refine", EMBC 2026 | 10.1109/EMBC60369.2026.11836744 | PEER-REVIEWED | ABS | IMG+TXT | Text-guided 3D lesion segmentation (PI-CAI) | Segmentation | PI-CAI labels | "New SOTA on PI-CAI" (abstract) | Lesion-level text semantics only |
| I9 | Wang et al., *Acad Radiol* 2026 | 10.1016/j.acra.2026.06.029 | PEER-REVIEWED | ABS | IMG (fine-tuned MedGemma-4B used as a **slice classifier**) | csPCa detection combined with V-Net | AUROC, DCA | Pathology; external cohort of 1,154 | Combined external AUROC 0.900 (abstract) | The "LLM" does not generate text |
| I10 | Hu et al., "Policy optimized MedGemma", *npj Digit Med* 2026 | 10.1038/s41746-026-03009-2 | PEER-REVIEWED | ABS | IMG (MRI/US/WSI) → task heads + **structured rationale decoder** | Segmentation, grade group, survival; RL-tuned rationale | The rationale reward includes **factuality, grounding and cross-output consistency** | Task-specific | Not given in the abstract | Rationale-evaluation method not visible in the abstract |
| I11 | Khoramfar et al., "Think More or Look Again?" | arXiv:2611.36166 | PREPRINT | ABS | IMG (multi-sequence) to general VLMs | Staged sequence presentation; mainly brain MRI, **also evaluated on prostate and liver MRI** | Balanced accuracy | Not specified | The order of sequences changes accuracy; benefits "transfer selectively" to prostate (abstract) | Prostate numbers not in the abstract |
| I12 | Bosma et al., *Radiol AI* 2023; Chen et al. 2024 (location-based RG-SSL) | 10.1148/ryai.230031; arXiv:2406.12177 | PEER-REVIEWED | CSV | Report text → pseudo-labels for image models | Uses **report lesion count and sector location** as weak spatial supervision | Detection | Histopathology / annotations | RG-SSL matched fully supervised training with 14× fewer annotated exams (abstract) | Reports used as training labels, not generated |
| I13 | Grabke et al. (CCELLA), *IEEE TBME* 2025 | 10.1109/TBME.2025.3648426 | PEER-REVIEWED | ABS | TXT→IMG (reverse direction) | Report-conditioned 3D prostate MRI synthesis | FID | n/a | 3D FID 0.025 (abstract) | Out of scope (image synthesis) |

**Findings for 2B [inference unless noted]:**
- **No peer-reviewed study was found that generates free-text prostate MRI reports from images and scores them with a clinical-efficacy or error-based metric.**
- The only quantitative report-generation test is A4-MR Table 8 (preprint). It converts generated text into two structured fields, PI-RADS ≥ 4 and volume.
- **No prostate MRI VQA benchmark was found.**
- **No grounding of report phrases to sector or zone at evaluation time was found.**
- I4 is the only direct test of a general-purpose MLLM given prostate images. There, the images added nothing measurable over the text.

### 2C. Report-evaluation methods from other modalities

| # | Method / citation | ID | Status | VL | Input to the judge | Modality validated | Validation against radiologists |
|---|---|---|---|---|---|---|---|
| E1 | BLEU / ROUGE / METEOR (n-gram overlap) | standard NLP metrics | – | Not re-verified (described in E5 and E9) | TXT | – | Weak; GREEN calls them blind to "factual correctness" (E5 abstract) |
| E2 | BERTScore | – | – | Through E5 | TXT | CXR | Kendall τ 0.49 against ReXVal error counts (E5, as reported by GREEN) |
| E3 | CheXbert labeler (Smit et al., EMNLP 2020) → F1-CheXbert | arXiv:2004.09167 | PEER-REVIEWED (EMNLP 2020 per arXiv comment) | ABS | TXT | CXR, 14 labels | Labeler validated against expert annotation |
| E4 | RadGraph (Jain et al., NeurIPS 2021 Datasets) → RadGraph F1; RadCliQ (Yu et al., *Patterns* 2023) | arXiv:2106.14463; 10.1016/j.patter.2023.100802 | PEER-REVIEWED | ABS | TXT | CXR (MIMIC-CXR, CheXpert) | RadGraph F1 and RadCliQ correlate better with radiologists' error scoring (Yu, abstract); τ 0.57 and 0.61 (GREEN Table) |
| E5 | GREEN (Ostmeier et al., Findings of EMNLP 2024) | 10.18653/v1/2024.findings-emnlp.21 | PEER-REVIEWED | FT (HTML) | TXT (candidate vs reference report) | CXR (ReXVal); training extended to MIMIC-IV X-ray/CT/MRI/US; 15 OOD abdominal CT pairs | τ 0.63 vs inter-expert 0.81 on ReXVal (6 radiologists, 200 pairs); **no radiologist validation for non-CXR** |
| E6 | RaTEScore (Zhao et al., EMNLP 2024) | arXiv:2406.16845 | PEER-REVIEWED (EMNLP 2024 per arXiv comment) | ABS | TXT (entity extraction plus embeddings) | Multi-domain RaTE-Eval (composition not verified) | "Aligns more closely with human preference" (abstract) |
| E7 | FineRadScore (Huang et al.) | arXiv:2405.20613 | PREPRINT | ABS | TXT (LLM line-by-line) | CXR | Corrections and severity "align with radiologist opinions" (abstract) |
| E8 | CheXprompt (in LLaVA-Rad; Zambrano Chaves et al., *Nat Commun* 2025) | 10.1038/s41467-025-58344-x | PEER-REVIEWED | ABS | GPT-4 judge (input format not verified) | CXR | "Parity with expert evaluation" (abstract) |
| E9 | RadFact (in MAIRA-2; Bannur et al.) | arXiv:2406.04449 | PREPRINT | FT (HTML) | TXT+BOX (LLM entailment plus box overlap; the judge sees no pixels) | CXR (MIMIC-CXR, PadChest-GR, GR-Bench) | **The metric itself was not validated against radiologists**; radiologists reviewed MAIRA-2 outputs (91% of 135 sentences acceptable) |
| E10 | ReXErr (Rao et al.) | arXiv:2409.10829 | PREPRINT | ABS | TXT (LLM error injection) | CXR | Error categories developed with board-certified radiologists |
| E11 | ReXrank (Zhang X et al.) | arXiv:2411.15122 | PREPRINT | ABS | Leaderboard of 8 metrics | CXR (10,000-study ReXGradient plus 3 public sets) | n/a (benchmark) |
| E12 | RadEval (Xu et al.) | arXiv:2509.18030 | PREPRINT | ABS | Framework (n-gram, BERTScore, F1-CheXbert, F1-RadGraph, RaTEScore, SRR-BERT, TemporalEntityF1, GREEN) | Multi-modality GREEN extension | Releases more than 450 expert clinically significant error labels; correlates metrics with radiologists (abstract) |
| E13 | HeadCT-ONE (Acosta et al.) | arXiv:2409.13038 | PREPRINT | ABS | TXT (ontology-normalised entities and relations) | Head CT, 3 health systems | Aligns with radiologists' assessment of clinically significant errors (abstract) |
| E14 | RadMatch (Corbière et al.) | arXiv:2609.01470 | PREPRINT | ABS | TXT (finding-level match, 10 attributes, significance tier) | ReXVal + **MetricEval-BodyCT** (chest/abdomen CT) | Reaches inter-expert agreement on ReXVal and on CT significant errors; radiologist audit confirmed 98.5% of matches and 93.6% of counted errors (abstract) |
| E15 | CERA-Bench (Ko et al.) | arXiv:2612.10377 | PREPRINT (Dec 2026) | ABS | Benchmark of 16 metrics | Chest CT, 200 pairs, 489 adjudicated errors | **Best existing metric τ = 0.58**; the fine-tuned baseline reached τ 0.78 (abstract) |
| E16 | AtomiMed (Wang Y et al.) | arXiv:2606.31292 | PREPRINT | ABS | TXT (atomic facts plus agentic cross-verification) | X-ray, CT, MRI, US (OmniMRG-Bench) | "Significantly higher correlation" with radiologists (abstract) |
| E17 | ReXTrust (Hardy et al., AIMedHealth) | arXiv:2412.15264 | PEER-REVIEWED (workshop, per comment) | ABS | **VLM hidden states** (white-box, image-conditioned) | CXR (MIMIC-CXR subset) | Finding-level AUROC 0.8751; 0.8963 on clinically significant findings (abstract) |
| E18 | FactCheXcker (Heiman et al., CVPR 2025) | arXiv:2411.18672 | PEER-REVIEWED (CVPR 2025 per comment) | ABS | Query–code–update with "specialized modules" (image-derived measurement, **[inference from abstract]**) | CXR (ETT position; 11 models) | Measurement-hallucination reduction (average improvement 135%); radiologist validation not stated in abstract |
| E19 | Phrase-grounded fact-checking (Mahmood et al., MICCAI 2025) | arXiv:2509.21356 | PEER-REVIEWED (MICCAI 2025 per comment) | ABS | **IMG+TXT** (finding plus location pairs against the image) | CXR (multiple datasets) | Concordance correlation coefficient 0.997 with ground-truth-based verification (abstract); trained on synthetic perturbations |
| E20 | EviGround-CT (Li Z et al.) | arXiv:2610.33038 | PREPRINT | ABS | **IMG+TXT** (sentence-to-volume 3D grounding) | Chest CT (CT-RATE; ReXGroundingCT subset, n = 100) | Evidence-supported precision 0.263 → 0.365; unsupported-positive rate 0.737 → 0.635 (abstract); uses existing annotations, no new reader study |
| E21 | Med-HallMark / MediHall Score; ProbMed; CARES; MedHEval | arXiv:2406.10185; ACL Findings 2025; arXiv:2406.06007; arXiv:2503.02157 | Mixed (see CSV) | CSV | IMG+TXT VQA / benchmark | Multi-modality VQA | Severity-weighted hallucination (MediHall); adversarial negated or hallucinated attributes (ProbMed) |
| E22 | Discrete semantic entropy filtering (Wienholt et al., *Eur Radiol* 2026) | 10.1007/s00330-026-12384-z | PEER-REVIEWED | ABS | Black-box VLM; rejects questions likely to hallucinate | VQA-Med 2019 plus 206 CT/MRI/radiograph cases | Abstract truncated; numbers not extracted |
| E23 | Human-report error detection with LLMs | See below | PEER-REVIEWED | ABS | TXT | Mixed modalities | See below |

**Error categories used in E23 (all TXT; they check human-written reports, not generated ones):**

| Study | Error categories / setting |
|---|---|
| Salam et al., *Eur Radiol* 2025 (10.1007/s00330-025-11438-y) | Typographical, **numerical**, findings–impression discrepancy, **omission/insertion**, interpretation (397 inserted errors) |
| Sun et al., *Radiology* 2025 (10.1148/radiol.242575) | **Negation, left/right**, interval change, transcription |
| Schmidt et al., *Radiol AI* 2024 (10.1148/ryai.230205) | Speech-recognition errors; GPT-4 F1 86.9% for clinically significant errors |
| Kim et al., *JMIR Med Inform* 2026 (10.2196/87368) | Multipass extractor, detector and false-positive verifier, built to address low error prevalence |
| Li et al., RadCoT, *Eur Radiol Exp* 2026 (10.1186/s41747-026-00804-0) | 1,170 clinician-validated real QA errors |
| Zhou et al., *JMIR* 2026 (10.2196/94689) | 1,551 real errors in Chinese reports |
| Wang et al., *JMIR* 2026 (10.2196/106250) | Multicentre QA against radiologists |
| Yang et al., RadQC-LLM, *JMIR* 2026 (10.2196/94110) | Liver MRI |
| Pan et al., RadCLARE, *Eur Radiol Exp* 2025 (10.1186/s41747-025-00659-x) | – |
| López-Úbeda et al., *Clin Radiol* 2026 (10.1016/j.crad.2026.107291) | Neuroradiology: completeness and use of grading systems |
| Shen et al., *JMIR* 2026 (10.2196/86841) | – |
| Tian et al., *J Imaging Inform Med* 2026 (10.1007/s10278-025-01577-5) | – |

**None of the E23 studies includes prostate MRI as a named subset** (from the abstracts).

### 2D. Grounding and verification approaches

| # | Citation | ID | Status | VL | Input | What is grounded or verified | Relevance to prostate |
|---|---|---|---|---|---|---|---|
| G1 | MS-CXR (released with BioViL; Boecking et al., ECCV 2022) | 10.1007/978-3-031-20059-5_1 | PEER-REVIEWED | ABS | IMG+TXT | Radiologist phrase-to-box annotations (CXR) | No prostate equivalent: phrase to sector or zone mask |
| G2 | MAIRA-2 grounded reporting with RadFact | arXiv:2406.04449 | PREPRINT | FT | IMG→TXT plus boxes | Per-sentence logical and spatial entailment; MIMIC-CXR logical precision 52.9% | The sentence plus location format maps to PI-RADS lesion entries [inference] |
| G3 | MedGrounder (generalised medical phrase grounding) | arXiv:2512.01085 | PREPRINT | ABS | IMG+TXT | Each sentence mapped to **zero, one or many** regions; handles negations and normal-anatomy phrases | Fits prostate reports, which have many negative statements (EPE, SV, NVB) [inference] |
| G4 | Phrase-grounded fact-checking | arXiv:2509.21356 | PEER-REVIEWED (MICCAI 2025) | ABS | IMG+TXT | Real vs perturbed finding–location pairs | The perturbation idea can be reused: swap laterality, zone or sector [inference] |
| G5 | EviGround-CT | arXiv:2610.33038 | PREPRINT | ABS | IMG+TXT, 3D | A sentence keeps laterality and modifiers in the 3D grounding query; reports an "unsupported positive finding rate" | Closest 3D analogue for verifying claims in multi-slice MRI [inference] |
| G6 | Citable-evidence CT reporting (Zheng et al.) | arXiv:2612.08488 | PREPRINT | ABS | IMG→TXT | Each finding linked to a region mask and a **measurement line** | Analogue for lesion size and volume statements |
| G7 | FORA (Er et al.) | arXiv:2611.32823 | PREPRINT | ABS | IMG→TXT | Concept bottleneck with spatial evidence across 28 CT protocols | Shows weakly supervised localisation from reports at scale |
| G8 | AutoRG-Brain / RadGenome-Brain MRI (Lei et al.) | arXiv:2407.16684 | PREPRINT | ABS | IMG→TXT with pixel-level grounding | Brain MRI multi-sequence; segmentation masks plus reports; radiologist workflow study | **Closest MRI analogue** for grounded reporting |
| G9 | Reg2RG (region-guided CT report generation) | arXiv:2411.15539 | PREPRINT | ABS | IMG→TXT | Region-guided referring and grounding | Methods analogue |
| G10 | RadMatch (finding-level, auditable) | arXiv:2609.01470 | PREPRINT | ABS | TXT | Reports that many CT generators "leave more significant errors than an image-blind normal template" | **A normal-template baseline is essential** for prostate, where many reports are PI-RADS 1–2 [inference] |
| G11 | ReXTrust | arXiv:2412.15264 | PEER-REVIEWED (workshop) | ABS | Model internals | Finding-level hallucination risk | Requires white-box model access |
| G12 | Hallucination-of-priors suppression (Banerjee et al. arXiv:2406.06496; Ramesh et al. arXiv:2210.06340; Li et al. arXiv:2602.23676) | as listed | PREPRINT | ABS | IMG→TXT | References to non-existent prior exams | Directly relevant to **PRECISE** surveillance reports, which must compare with baseline and prior scans [inference] |
| G13 | Walter-Rittel et al., *Eur J Radiol* 2025 | 10.1016/j.ejrad.2024.111897 | PEER-REVIEWED | ABS | IMG (zonal segmentation → 24-sector grid) | Automatic sector assignment | **Radiologists named the correct sector in only 55% (109/200) of reads, 71% with the map; the algorithm 80%** (consensus reference). A sector-location "truth" is itself noisy |

### 2E. Structured reporting in prostate MRI

| # | Citation | DOI | Status | VL | Finding |
|---|---|---|---|---|---|
| S1 | Magnetta et al., *AJR* 2018 | 10.2214/AJR.17.18260 | PEER-REVIEWED | ABS | Before vs after structured report (200 vs 100 reports): essential components improved; urologist ratings for consistency (2.7→3.5), completeness (2.8→3.3) and clinical impact (2.8→3.8) rose; perceived need to contact the radiologist fell (3.2→2.1) |
| S2 | Zhong et al., *Korean J Radiol* 2020 | 10.3348/kjr.2019.0820 | PEER-REVIEWED | ABS | 3,015 reports rated by 13 urologists; structured (TNM or PI-RADS) reports preferred; recall-to-radiologist rate 29.1% for free text vs 10.8–18.1% for structured |
| S3 | Caputo et al., *World J Urol* 2021 | 10.1007/s00345-020-03487-3 | PEER-REVIEWED | ABS | Template improved clarity score (7.5 → 10.7) and confidence in counselling patients (6 urologists) |
| S4 | Ponsiglione et al., *Eur J Radiol* 2025 | 10.1016/j.ejrad.2024.111889 | PEER-REVIEWED | ABS | Residents using software-assisted structured reports reported faster and more completely; narrative reports **all lacked image quality and final impression**; concordance with expert on index-lesion location improved for 1 of 3 residents |
| S5 | Costa et al., *J Comput Assist Tomogr* 2023 | 10.1097/RCT.0000000000001377 | PEER-REVIEWED | ABS | Structured report flag for apical lesions vs apical positive margins, with whole-mount histopathology reference |
| S6 | Zhang D et al. 2023 (T5) and Ventimiglia et al. 2026 (T6) | – | PEER-REVIEWED | ABS | Real-world reports often omit a numeric PI-RADS: at Duke, 150 reports had no numeric PI-RADS in the impression; in Sweden only 38% of reports had an identifiable PI-RADS in 2015–16 |
| S7 | Dias et al., ESUR Prostate MRI Working Group QI roadmap, *Eur Radiol* 2026 | 10.1007/s00330-026-12395-w | PEER-REVIEWED | ABS | Wide variation in acquisition, interpretation **and reporting**; three-step QI framework |
| S8 | Hötker et al., *Radiologe* 2021 (German) | 10.1007/s00117-021-00868-6 | PEER-REVIEWED | ABS | Narrative overview of PI-RADS 2.1 and structured reporting |
| S9 | Laschena et al., *Radiol Med* 2024 | 10.1007/s11547-024-01831-w | PEER-REVIEWED | ABS | Proposes pre-prostatectomy items for structured reports (e.g. membranous urethral length) |
| S10 | Messina et al., *BJR Open* 2026 | 10.1093/bjro/tzag021 | PEER-REVIEWED | ABS | Review of PI-RADS, PRECISE, PI-RR, PI-FAB and others |
| S11 | Korean J Radiol 2026, "vibe coding" commentary | 10.3348/kjr.2026.0914 | PEER-REVIEWED | ABS | Structured prostate MRI reporting tool built by a radiologist; cautions about governance |
| S12 | PI-RADS v2/v2.1 required report contents (sector map, size with sequence and image number, per-sequence scores, EPE/SV/NVB, lexicon); PRECISE v2 | Project file `CLINICAL_WORKFLOW_FINDINGS.md` Stage 7, items 7.1–7.6 | – | Project verified | Clinical reference for which statements a report must contain |

No systematic review of structured reporting **specific to prostate MRI** was found. P11 was not screened in depth, so this is a search gap rather than evidence of absence.

### 2F. Existing reviews and overlap with R05

| # | Review | DOI / ID | Type | VL | Overlap | Reason |
|---|---|---|---|---|---|---|
| R1 | Cavallo et al., *Abdom Radiol* 2026, "LLMs and prostate MRI reporting: a stringent testbed…" | 10.1007/s00261-026-05719-3 | Perspective | ABS | **HIGH** | Same organ and task. Lists laterality, sector, size, negation and overconfidence errors. But it is a regulatory and roadmap perspective, not a systematic review; it is text-centred and its abstract does not cover image-grounded verification or evaluation metrics. **R05 must cite it and position against it.** |
| R2 | Sacoransky et al., *Curr Probl Diagn Radiol* 2024, "ChatGPT and assistive AI in structured radiology reporting: SR" | 10.1067/j.cpradiol.2024.07.007 | Systematic review (8 studies, to May 2024) | ABS | MEDIUM | Structured reporting with LLMs; all modalities; pre-dates most prostate studies |
| R3 | Reichenpfader et al., *npj Digit Med* 2024, scoping review of LLM-based IE from radiology reports | 10.1038/s41746-024-01219-0 | Scoping (34 studies, to Aug 2023) | ABS | MEDIUM | Overlaps the TXT extraction part only; now out of date |
| R4 | Lee et al., *JACR* 2026, "Use of LLMs on radiology reports: scoping review" | 10.1016/j.jacr.2025.10.005 | Scoping (69 articles) | ABS | MEDIUM | Text applications: generation, extraction, decision support; not prostate-specific; no image grounding |
| R5 | Patwardhan et al., *JACR* 2026, LLM readability SR | 10.1016/j.jacr.2025.09.004 | Systematic review | ABS | LOW–MEDIUM | Patient simplification only |
| R6 | Sadanandan et al., *JMIR AI* 2026, trustworthiness of medical VLMs, scoping review plus minimum checklist | 10.2196/102330 | Scoping | ABS | MEDIUM | Evaluates whether outputs depend on visual evidence; not prostate; not report-specific |
| R7 | Liang, "Survey of 3D CT report generation" | arXiv:2612.35529 | Survey (142 papers) | ABS | MEDIUM | Volumetric report generation and evaluation; no prostate MRI |
| R8 | Wang X et al., "Survey of DL radiology report generation using multimodal data" | arXiv:2405.12833 | Survey | ABS | MEDIUM | Methods and evaluation, mostly CXR |
| R9 | Nam et al., *Korean J Radiol* 2025, MLLMs in medical imaging | 10.3348/kjr.2025.0599 | Narrative | ABS | LOW–MEDIUM | Broad |
| R10 | Suh et al., *J Korean Soc Radiol* 2026; Chow et al., *Jpn J Radiol* 2026; Bluethgen et al., *Radiology* 2026 (agentic AI) | 10.3348/jksr.2026.0080; 10.1007/s11604-026-02009-2; 10.1148/radiol.253226 | Narrative | ABS | LOW | Broad workflow and agentic reviews |
| R11 | Konzmann et al., *Oncol Rev* 2026 (LLMs in tumour boards SR); Gebbia et al., *Curr Oncol* 2026 (AI in prostate MDT) | 10.3389/or.2026.1757059; 10.3390/curroncol33110698 | SR / narrative | ABS | LOW | Decision support, not reporting |
| R12 | Abdom Radiol 2026, multimodal AI in prostate cancer (mpMRI fusion) | 10.1007/s00261-026-05723-7 | Narrative | ABS | LOW | Fusion models, not reporting |
| R13 | Belue et al., *JACR* 2023, CLAIM adherence of prostate MRI AI | 10.1016/j.jacr.2022.05.022 | Methodological review (53 studies) | ABS | LOW (useful for G) | CLAIM item 15 (rationale for the reference standard) not met in 47% of studies |
| R14 | Chen et al., *Nat Med* 2026, LLM-assisted SR of LLMs in clinical medicine | 10.1038/s41591-026-04229-5 | SR | ABS | LOW | 4,609 studies; only 1,048 used real-world patient data (abstract) |

**Overlap verdict [inference]:**
- No review found combines all three of: (a) TXT prostate report NLP, (b) image-based prostate MRI VLMs, and (c) adaptation of grounded or claim-level report verification from other modalities.
- R1 is the main overlap risk, but it is a perspective without evidence synthesis.
- Every overlap rating is based on the abstract only.

### 2G. Clinical reference standards for verifying report statements

| Statement type in a prostate MRI report | Candidate "truth" source | Evidence found | Caveat |
|---|---|---|---|
| csPCa present in a lesion or patient | Histopathology: targeted and systematic biopsy, or prostatectomy | PI-CAI uses histopathology plus at least 3 years of follow-up (Saha et al., *Lancet Oncol* 2024, 10.1016/S1470-2045(24)00220-1, ABS); T12, T16 and T17 use biopsy; Aksglæde (T8) uses 5-year linkage | Biopsy sampling error and verification bias, since PI-RADS 1–2 cases are often not biopsied **[inference; see R02 project files]** |
| PI-RADS category | Radiologist consensus or re-read, **not pathology** | T12: inter-radiologist κ 0.88; T13: human κ 0.916–0.967; T15: two-reader consensus | A category is a reader judgement. Verifying it against pathology mixes up "the report is wrong" with "the cancer is occult" **[inference]** |
| Lesion location (zone, sector, laterality) | Expert consensus re-read with a sector map; whole-mount prostatectomy registration | Walter-Rittel (G13): radiologists' sector accuracy 55%; S5 used whole-mount reference for apical location | Location truth is noisy even among experts |
| Lesion size or gland volume | Independent re-measurement; segmentation-derived volume | Song et al., *IJROBP* 2025 (10.1016/j.ijrobp.2025.03.024): consensus prostate contours; volume error of AI tools 4.3–31.4%; Molière et al., *DII* 2024 (10.1016/j.diii.2023.08.001): inter-observer variability as reference | Measurement reproducibility limits strict verification |
| Signal characteristics (T2 / DWI / ADC descriptors, lexicon terms) | Only an independent radiologist read; no pathology truth | Glemser et al., *Cancer Imaging* 2025 (10.1186/s40644-025-00916-7): expert lexicon catalogue tested by other readers against biopsy; Kadirli (T13): wrong DWI subscore was the main text-inference error | No automated truth source exists **[inference]** |
| EPE / SV / NVB | Prostatectomy pathology | AJR expert panel 2026 (10.2214/AJR.25.33846): no universally accepted MRI staging framework; EPE scores sit outside PI-RADS (abstract) | Only operated patients have this truth |
| Surveillance change | PRECISE v2 comparison with baseline and prior scans | Project file Stage 7.6 | Hallucinated or omitted comparison is a known failure in other modalities (G12) |

---

## 3. Evaluation method, error types detected, grounding, radiologist validation and prostate adaptability

**Key**
- Error types: P = presence, Loc = location/anatomy, Lat = laterality, Sz = size or measurement, Sev = severity or category, Unc = uncertainty or hedging, Om = omission, Uns = unsupported finding (hallucination), Cmp = comparison with prior.
- Prostate adaptability ratings (H / M / L) are **our judgement [inference]**.

| Method | Error types it targets (per source) | Grounded in the image? | Validated against radiologists? | Prostate MRI adaptability (multi-sequence 3D, PI-RADS lexicon, zone/sector, laterality, size, T2/DWI/ADC signal) |
|---|---|---|---|---|
| BLEU / ROUGE / METEOR | None explicitly (surface overlap) | No | Weak alignment (E5, E9 narrative) | **L**: a laterality flip or a PI-RADS 2→4 change hardly moves the score [inference] |
| BERTScore | Semantic similarity | No | τ 0.49 (ReXVal) | **L** |
| F1-CheXbert | P (+Unc as "uncertain" label) for 14 CXR findings | No | Labeler validated | **M** if rebuilt as a "PI-RADS-field F1" using the TXT extractors in 2A, which reach about 93–99% on stated fields |
| RadGraph F1 / RadCliQ | P, Loc (located_at relations), modifiers | No | τ 0.57 / 0.61 | **M**: needs a new schema for zone, sector, sequence and score |
| RaTEScore | P, Loc (anatomy entities), negation-sensitive | No | Human-preference benchmarks | **M**: entity types would need prostate terms |
| GREEN | (a) Uns, (b) Om, (c) Loc, (d) Sev, (e)/(f) Cmp; insignificant errors scored separately | No | τ 0.63 on CXR; **no non-CXR radiologist validation** | **M–H**: the six categories map onto prostate errors, but there is no separate Lat, Sz, signal descriptor or per-sequence score category [inference] |
| FineRadScore | Line-level corrections with severity | No | Aligns with radiologists (CXR) | **M** |
| CheXprompt | Factuality (GPT-4 judge) | Not verified | "Parity with experts" (CXR) | **M** |
| RadFact | Uns (logical precision), Om (logical recall), Loc via box entailment | TXT+BOX (no pixels) | Not validated as a metric | **H** for structure: the sentence plus region format suits lesion entries with a sector mask; needs 3D masks or sector IDs [inference] |
| RadMatch | Finding match over 10 attributes; Uns and Om counted; significance tier | No | Reaches inter-expert agreement (ReXVal, body CT) | **H**: attribute-level matching can encode zone, sector, laterality, size and score; CT evidence; normal-template baseline [inference] |
| AtomiMed | Disease entities plus attributes (location, morphology, severity) | No | Higher correlation with radiologists (X-ray, CT, MRI, US) | **M–H** (preprint) |
| HeadCT-ONE | Ontology-normalised entities; weighting of chosen entity types | No | Aligns with radiologists on significant errors | **M**: a PI-RADS lexicon could serve as the ontology [inference] |
| CERA-Bench (benchmark, not a metric) | Error category, region, criticality; tests format sensitivity (structured vs prose) | No | 489 adjudicated errors | **H as a design template**: prostate reports are often templated, and CERA-Bench shows metrics change with reference format alone |
| ReXErr / Salam / Sun error injection | Typographical, numerical, findings–impression, omission/insertion, interpretation; negation, **left/right**, interval change, transcription | No | Categories built with radiologists | **H** as a synthetic test set: inject laterality, sector, zone, size, PI-RADS and negation errors into real prostate reports [inference] |
| ReXTrust | Uns (finding-level hallucination risk) | Indirectly (VLM hidden states) | AUROC 0.875 vs labels (CXR) | **L–M**: needs white-box access to a prostate report generator, which does not exist publicly |
| FactCheXcker | Sz (measurement hallucination) | Yes, via measurement modules [inference from abstract] | Not stated | **H** concept for lesion diameter, gland volume and PSAD, checked against segmentation-derived measurements [inference] |
| Phrase-grounded fact-checking (MICCAI 2025) | P plus Loc veracity of finding–location pairs | **Yes** | CCC 0.997 vs GT-based verification (not a reader study) | **H** concept: perturb laterality, zone or sector; needs lesion masks with sector labels (PI-CAI masks exist; sector labels would need derivation) [inference] |
| EviGround-CT | Uns (positive findings lacking 3D evidence); keeps laterality and modifiers | **Yes (3D)** | Existing annotations only | **H**: closest 3D method; masks from PI-CAI/zonal models could act as evidence [inference] |
| MAIRA-2 / MedGrounder / MS-CXR grounding | Loc grounding of phrases (zero, one or many regions) | **Yes** | MS-CXR boxes by radiologists | **M–H**: no prostate phrase-grounding dataset exists [inference] |
| Med-HallMark / ProbMed / CARES / MedHEval | Uns, attribute hallucination, adversarial negation | Yes (VQA) | Benchmarks; MediHall severity weighting | **M**: no prostate items; ProbMed-style negated-attribute probes could be built from PI-RADS fields [inference] |
| DSE filtering; MVC-Bench; calibration in Med-VQA | Unc (abstention, calibration) | Yes (VQA) | Accuracy gain from abstaining | **M**: the only route to "uncertainty" evaluation found; **no study evaluates hedging language in generated radiology reports** (P19: 68 hits, none retained) |

---

## 4. Gaps for prostate MRI (literature-based unless marked)

1. **Location and sector.** No method checks a generated or extracted sector against the image. The truth is itself noisy: experts named the correct sector in 55% of reads (G13). TXT extraction of location is the weakest field (T2: 87.7% at the base). → A sector-level check would need a consensus or segmentation-derived sector reference **[inference]**.
2. **Laterality.** Left/right errors are a named category in CXR error-detection work (Sun 2025) and in the prostate perspective (R1). No prostate study measures them, in TXT or in IMG.
3. **Zone.** Text-only inference collapses in the transition zone (κ 0.077, T13; T17). No image-based study reports zone-specific report errors.
4. **Size and measurement.** Measurement hallucination has a CXR-specific fix (FactCheXcker) and a CT evidence-linking method (G6). The prostate equivalent (lesion diameter, volume, PSAD) is unexplored for generated text. A4-MR volume MAE is the only number found (16.7 cc vs a 21.8 cc constant baseline).
5. **Signal characteristics (T2/DWI/ADC lexicon).** No automated truth source exists. Wrong DWI subscores are the main text-inference error (T13). The CXR-derived metrics (E3–E16) have no per-sequence attribute.
6. **Unsupported findings.** Image-blind baselines can beat CT report generators on significant errors (RadMatch). No prostate study reports an image-blind or normal-template baseline **[inference: needed, especially given the many PI-RADS 1–2 cases]**. MLLMs given prostate images added no measurable value over text (I4).
7. **Omissions and completeness.** Structured reporting improves completeness (S1–S4). Real-world reports often lack a numeric PI-RADS (T5, T6). Completeness checking is recommended (R1) but not validated.
8. **Uncertainty.** Nothing found on evaluating hedging or uncertainty language in radiology reports, generated or human. Calibration work exists only for VQA (E22).
9. **Reference standard.** Category statements need reader-consensus truth, not pathology. Presence statements need histopathology with follow-up. Signal descriptors can only be checked by an independent re-read. **No paper found sets out these separate truths for report verification [inference: candidate contribution]**.
10. **Data.** No public prostate MRI dataset with authentic clinical reports was found. MedRationale reports are research-written and unreleased; EmbeddingProstate and Prost-LM reports are institutional. This matches the project's own observations (`DATASET_REGISTRY.csv`; `ANNOTATION_TEXT_ANALYSIS.md`). **That is our observation, not a published finding.**
11. **Validation of metrics outside CXR.** GREEN has no non-CXR radiologist validation. The best existing metric reaches only τ 0.58 on chest CT (CERA-Bench). No metric has been validated on prostate MRI.

**Caution required by the brief:** nothing above validates the project's chest-X-ray verification framework for prostate MRI. All mappings to prostate in §3 are proposals.

---

## 5. Unverified or inaccessible items

| Item | Problem |
|---|---|
| MedRationale (Ma et al., ICML 2025) | Search summary only. The PMLR and PMC pages were found but not opened, so the numbers were not extracted. |
| Lee et al. VA NLP preprint (medRxiv) | HTTP 429 in earlier project work. Abstract seen through a mirror only. |
| Shi et al. 2025 PMC page | reCAPTCHA wall. Europe PMC full-text XML was used instead (successful). |
| CheXprompt | Whether the judge sees images was not verified. |
| RaTE-Eval | Modality composition not verified. |
| FactCheXcker | Whether its modules use images directly was inferred from the abstract. |
| Wienholt 2026 (DSE) | Abstract truncated; no numbers extracted. |
| GREEN | Non-CXR performance not re-checked beyond the HTML summary. |
| Prost-LM VQA construction | Prost-LM's VQA training set (built from reports with GPT-4) is known from a search summary; CSV notes say the full text was read earlier. |
| Zhang T 2024 (arXiv:2405.08786) | Publication venue not found. Treated as a preprint. |
| PSMA PROMISE V2 study (EJNMMI Res 2026) | First author not recorded. |
| World J Mens Health 2024 | Results not extracted. |
| Structured-reporting systematic reviews (P11) | Not screened in depth. |
| Embase, Scopus, IEEE, ACL Anthology, Google Scholar | Not searched directly. |
| Overlap ratings for all reviews (2F) | Based on abstracts only. |
| BLEU / ROUGE / METEOR / BERTScore primary papers | Not re-opened this session. These are standard metrics, and their alignment figures come from GREEN's table. |
