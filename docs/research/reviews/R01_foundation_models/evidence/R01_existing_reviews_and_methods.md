# R01: Existing reviews and methodology references (research note)

Prepared: 2026-12-25. Literature search support for the planned scoping review *"From cancer detection to clinical understanding: foundation models and vision-language models in prostate MRI"*.

**Status:** working research note. It is not a manuscript and it makes no novelty claim. Every record below was checked against a primary source: a PubMed record (via the PubMed API), a PMC full text, an arXiv abstract page, or a publisher/organisation page. Section 6 lists what could not be checked. When only the abstract was read, the table marks it "abstract only".

Status labels:
- **PEER-REVIEWED**: journal or indexed proceedings.
- **PREPRINT**: arXiv, medRxiv or Research Square.
- **INACCESSIBLE-FULL-TEXT**: the record or abstract was checked, but the full text could not be read in this session. This label is combined with one of the two above.

---

## 1. Search log

All searches were run on 2026-12-25. "Hits" is the total count PubMed or the search engine reported. "Screened" is how many titles and abstracts were actually read. Broad queries were screened only by relevance rank, which is a limitation (see §1.3).

### 1.1 PubMed (PubMed MCP `search_articles`, sorted by relevance)

| # | Query (PubMed syntax) | Date filter | Hits | Screened |
|---|---|---|---|---|
| P1 | `(prostate) AND (MRI) AND (artificial intelligence OR deep learning) AND (review[Publication Type] OR systematic review[Publication Type])` | 2019– | 300 | 40 (IDs only; superseded by P6) |
| P2 | `prostate AND (foundation model OR vision-language OR large language model OR multimodal) AND review[Publication Type]` | 2023– | 652 | 0 (too noisy; superseded by P5/P10/P19) |
| P3 | `(vision-language model OR multimodal large language model) AND (radiology OR medical imaging) AND review[Publication Type]` | 2023– | 276 | 0 (superseded by P11) |
| P4 | `foundation model AND (radiology OR medical imaging OR MRI) AND review[Publication Type]` | 2023– | 2,533 | 0 (superseded by P11/P17) |
| P5 | `prostate[Title] AND (large language model*[Title] OR foundation model*[Title] OR vision-language[Title] OR multimodal[Title] OR ChatGPT[Title] OR generative[Title]) AND (review[Title] OR survey[Title] OR review[Publication Type])` | 2023– | 20 | 20 |
| P6 | `prostate[Title] AND (MRI[Title] OR magnetic resonance[Title]) AND (artificial intelligence[Title] OR deep learning[Title] OR machine learning[Title] OR radiomics[Title]) AND (review[Title] OR meta-analysis[Title])` | 2019– | 48 | 48 |
| P7 | `(large language model*[Title] OR LLM*[Title] OR ChatGPT[Title]) AND (urology[Title] OR urologic*[Title] OR prostate[Title]) AND (review[Title] OR systematic[Title] OR scoping[Title])` | 2023– | 3 | 3 |
| P8 | `prostate AND (large language model OR large language models OR LLM OR ChatGPT OR GPT-4) AND (systematic review OR scoping review OR narrative review OR review)` | 2023– | 108 | 57 |
| P9 | `prostate AND (foundation model OR foundation models OR self-supervised OR vision-language OR vision language) AND (review OR survey)` | 2023– | 466 | 0 (IDs only; superseded by P19) |
| P10 | `(large language model*[Title] OR LLM*[Title] OR generative[Title] OR multimodal[Title] OR foundation model*[Title] OR vision-language[Title]) AND prostate[Title/Abstract] AND (MRI[Title/Abstract] OR PI-RADS[Title/Abstract]) AND (review[Title] OR scoping[Title] OR systematic[Title] OR perspective[Title])` | 2023– | 4 | 4 |
| P11 | `(vision-language[Title] OR vision language[Title] OR multimodal large language[Title] OR foundation model*[Title] OR generalist[Title]) AND (radiology[Title] OR medical imag*[Title] OR MRI[Title] OR magnetic resonance[Title]) AND (review[Title] OR survey[Title] OR scoping[Title] OR systematic[Title])` | 2023– | 17 | 17 |
| P12 | `(report generation[Title] OR visual question answering[Title] OR hallucination*[Title] OR grounding[Title]) AND (radiology[Title/Abstract] OR medical imaging[Title/Abstract]) AND (review[Title] OR survey[Title] OR scoping[Title] OR systematic[Title])` | 2022– | 14 | 14 |
| P13 | `(large language model*[Title] OR LLM*[Title] OR GPT*[Title] OR chatbot*[Title]) AND (radiology[Title] OR imaging[Title]) AND (systematic review[Title] OR scoping review[Title] OR meta-analysis[Title])` | 2023– | 12 | 12 |
| P14 | `(large language model*[Title/Abstract] OR ChatGPT[Title/Abstract] OR generative AI[Title/Abstract]) AND (prostate cancer[Title]) AND (systematic review[Title] OR scoping review[Title] OR review[Title])` | 2023– | 3 | 3 |
| P15 | `(Penzkofer T[Author] OR Turkbey B[Author] OR Harmon SA[Author] OR Twilt JJ[Author] OR Cuocolo R[Author]) AND prostate AND artificial intelligence AND (review[Publication Type] OR position[Title] OR consensus[Title])` | 2019– | 29 | 29 |
| P16 | `(large language model*[Title] OR ChatGPT[Title] OR generative artificial intelligence[Title]) AND (urology[Title] OR urological[Title] OR urologic[Title] OR uro-oncology[Title]) AND (review[Publication Type] OR scoping[Title] OR systematic[Title])` | 2023– | 12 | 12 |
| P17 | `(foundation model*[Title] OR vision-language[Title] OR multimodal large language model*[Title]) AND (Radiology[Journal] OR Radiol Artif Intell[Journal] OR Eur Radiol[Journal] OR Lancet Digit Health[Journal] OR Nature[Journal] OR Med Image Anal[Journal] OR npj Digit Med[Journal]) AND review[Publication Type]` | 2023– | 8 | 8 |
| P18 | `(contamination[Title] OR leakage[Title] OR memorization[Title] OR overlap[Title]) AND (foundation model*[Title/Abstract] OR language model*[Title/Abstract] OR vision-language[Title/Abstract]) AND (imaging[Title/Abstract] OR radiology[Title/Abstract])` | 2023– | 3 | 3 |
| P19 | `(foundation model*[Title] OR vision-language[Title] OR large language model*[Title] OR multimodal large[Title] OR generalist[Title]) AND (prostat*[Title] OR urolog*[Title] OR genitourinary[Title])` | 2023– | 114 | 60 (top by relevance) |
| P20 | Known-item checks: `Hartsock I[Author] AND vision-language`, `CLIP[Title] AND medical imaging[Title] AND survey[Title]`, the Hao 2025 npj Digit Med LLM-oncology SR, methodology citations (citation matcher) | – | – | all |

### 1.2 Web and arXiv (search engine plus page fetch)

| # | Query / target | Result |
|---|---|---|
| W1 | `review foundation models prostate cancer MRI vision-language large language models 2025 2026` | Found the Tordjman 2026 Cell Rep Med SR, Wakili 2026 bibliometric review, Qamar 2026 language-guided segmentation review, and arXiv 2510.16973 (Rajendran). No prostate-specific FM/VLM review. |
| W2 | `arXiv survey "prostate" "foundation model" OR "vision-language" review imaging` (restricted to arxiv.org) | No prostate-specific survey. General surveys found: arXiv 2506.09095 (FM review and outlook) and 2510.16973. |
| W3 | `"large language models" prostate cancer systematic review urology 2025 PI-RADS reports` | No LLM-specific prostate or PI-RADS review found. Primary studies only. Also noted an *IMAGING* 17(2) 2025 SR on AI for Gleason/PI-RADS, which was not verified. |
| W4 | `Jiao "foundation models" medical imaging systematic review PRISMA ...` | Found arXiv 2607.07219 (Vergara-Richart, VFM-in-radiology scoping review) and confirmed that Huang 2025 and Rajendran 2026 exist. |
| W5 | arXiv abstract pages 2607.07219 and 2611.19958 | Fetched and checked. |
| W6 | PROSPERO eligibility; JBI Manual Ch.10; Arksey & O'Malley 2005; PRISMA-ScR page | See §5. |

PMC full texts read through the PubMed MCP full-text tool: Tordjman 2026 (PMC13811339), Alzate-Grisales 2026 (PMC13814363), Cuocolo/ESUR 2027 (PMC13886139) and Rajendran 2026 (PMC13681227). The PMC web pages themselves returned a browser-check page to WebFetch.

### 1.3 Search limitations (be explicit in the protocol)
- Not searched: Embase, Scopus, Web of Science, IEEE Xplore and ACM DL. These need institutional access. A formal review must search them.
- Broad queries (P2, P4, P8, P9, P19) were screened only by relevance rank, not exhaustively.
- arXiv was searched only through a general web engine, not the arXiv API with a date-bounded query.
- Google Scholar was not queried directly.
- One person screened everything. There was no second reviewer.
- This is a **scoping search for existing reviews**, not the review's own search.

---

## 2. Review inventory

The overlap rating compares each review with our planned scope. Our scope is prostate-specific. It covers models from CNN → SSL/FM → CLIP-style → generative VLM → text-only LLM. It separates models that interpret images from models that only read reports. It uses a capability taxonomy (anatomy → localisation → measurement → detection → interpretation → language → evidence verification). It also covers training/test overlap with public prostate datasets.

Abbreviations: FM = foundation model; VLM = vision-language model; LLM = large language model; SR = systematic review; ScR = scoping review; MA = meta-analysis; NR = narrative review; RoB = risk of bias.

### 2.1 Prostate-specific reviews of FMs, multimodal AI or LLMs (2024–2026)

| ID | Citation | DOI | Status | Type / method | Search dates | n incl. | Prostate MRI? | Model classes | Image vs text-only distinguished? | Capability taxonomy? | Overlap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 | Alzate-Grisales JA, … de la Iglesia-Vayá M. *Multimodal AI for Prostate Cancer Diagnosis and Risk Stratification: Scoping Review.* J Med Internet Res 2026 (Nov 27);28:e105912. PMID 43109398 | 10.2196/105912 | PEER-REVIEWED (full text read) | ScR, PRISMA-ScR; 5 DBs (IEEE, Scopus, WoS, PubMed, SpringerLink); 2 reviewers; no registration found in text | Jan 2021–Dec 2025 | 26 | Yes (17/26 use mpMRI) | Mainly CNN fusion with clinical/pathology/PSMA data. One vision-text contrastive model (PCa-CoViT). FMs mentioned only in future directions. | No. Text appears only as a structured-input source (one LLM report-structuring example). | No. Uses a fusion-strategy × task × validation "decision-centred map". | **MEDIUM** |
| E2 | Fujiwara M, Yoshida S, Banerjee I, … Fujii. *Multimodal AI in prostate cancer: integrating mpMRI with clinicopathological, molecular, and functional imaging data.* Abdom Radiol 2026 (Aug 24). PMID 42635792 | 10.1007/s00261-026-05723-7 | PEER-REVIEWED; INACCESSIBLE-FULL-TEXT (abstract only) | NR | not stated in abstract | n/a | Yes | CNN/U-Net, transformers, GANs. The abstract says "FMs and LLMs may facilitate transferable representation learning and conversion of unstructured reports". | Partly: FMs for representation vs LLMs for report-to-structure. | Not in abstract | **MEDIUM** |
| E3 | Cavallo AU, Midolo E, D'Anna G, … Cuocolo R. *Large language models and prostate MRI reporting: a stringent testbed for safe deployment under evolving AI, health-data, and cybersecurity regulation.* Abdom Radiol 2026 (Aug 17). PMID 42606593. Project id `cavallo_review_2026` | 10.1007/s00261-026-05719-3 | PEER-REVIEWED; INACCESSIBLE-FULL-TEXT (abstract only; Springer returned HTTP 503; no PMC copy) | Perspective (PubMed type "Review"); no systematic search | n/a | n/a | Yes (reporting) | Text-only LLMs on report text | Implicitly: it covers only text tasks (extraction, completeness checks, summaries, patient addenda) | No. It proposes a roadmap of bounded, auditable tasks and "no new facts" generation with provenance and human sign-off. | **MEDIUM** (covers our language and evidence-verification layer for text-only LLMs) |
| E4 | Manzoor F, Gupta V, … Neupane. *A Systematic Review of Multimodal DL and ML Fusion Techniques for Prostate Cancer Classification.* medRxiv 2025 (Aug 11). PMID 40832371 | 10.1101/2025.08.07.25333235 | PREPRINT (abstract only) | SR, "PRISMA guidelines" | 2021–2025 | 27 (of 131) | Partly | CNN early fusion | No | No | LOW |
| E5 | Doniyor T, … Kenjaev. *Multimodal AI for prostate cancer imaging: workflow-relevant fusion of mpMRI, PSMA PET, ultrasound, and clinical data…* Abdom Radiol 2026 (Aug 10). PMID 42573772 | 10.1007/s00261-026-05735-3 | PEER-REVIEWED; abstract only | NR | n/a | n/a | Yes | Multimodal fusion (no FM/VLM in abstract) | No | No | LOW |
| E6 | Haque F, Simon BD, Özyörük KB, … Türkbey B. *Generative AI in Prostate Cancer Imaging.* Balkan Med J 2025;42(4). PMID 40619793 | 10.4274/balkanmedj.galenos.2025.2025-4-69 | PEER-REVIEWED; abstract only (PMC12240228 exists, not read) | NR | n/a | n/a | Yes | Generative models (synthesis, quality improvement, detection) | No | No | LOW–MEDIUM |
| E7 | Gebbia V, … Valerio. *AI in the Multidisciplinary Tumor Board for Prostate Cancer: A Narrative Review.* Curr Oncol 2026;33(11):698. PMID 43082461 | 10.3390/curroncol33110698 | PEER-REVIEWED; abstract only | NR with RoB appraisal of 33 decision-support studies (27 high RoB) | n/a | 33 appraised | Partly (PI-CAI as an input) | Rule-based tools and general-purpose LLMs for MDT decisions | Implicit: imaging AI produces inputs, LLMs act on text | No | LOW |
| E8 | Tun HM, Naing L, Malik OA, Rahman. *AI-based tools in the diagnosis and management of prostate cancer: SR and MA.* Prostate Cancer Prostatic Dis 2026 (Sep). PMID 41388186 | 10.1038/s41391-025-01060-w | PEER-REVIEWED; abstract only | SR+MA, PRISMA 2020, QUADAS-AI | Jan 2020–Apr 2025 | 43 | Partly | Mostly DL/ML; "seven narrative studies highlighted the emerging LLM role" | No | No | LOW |
| E9 | Bogaert W, … De Backer. *Bridging Vision and Text: Applications and Challenges of VLMs in Urological Surgery.* Eur Urol Focus 2025. PMID 40382217 | 10.1016/j.euf.2025.04.031 | PEER-REVIEWED; title/record only | Review | n/a | n/a | No (surgical video) | VLMs | n/a | n/a | LOW |
| E10 | Hamm CA, Yuan E, … Ponsiglione. *Shifting from black box decisions to informed decision-making in using AI to analyze prostate MRI.* Abdom Radiol 2026 (Jun). PMID 42364039 | 10.1007/s00261-026-05644-5 | PEER-REVIEWED; abstract only | NR on XAI | n/a | n/a | Yes | Mainly DL detection; XAI methods | No | No | LOW (relevant to the evidence-verification layer) |

### 2.2 General FM / VLM reviews in radiology, medical imaging or MRI

| ID | Citation | DOI | Status | Type / method | Search dates | n incl. | Prostate content | Image vs text-only | Taxonomy | Overlap |
|---|---|---|---|---|---|---|---|---|---|---|
| G1 | Tordjman M, Dimitrakakis A, Yuce M, … Mei (22 authors). *Unimodal imaging foundation models and vision-language models in MRI: a systematic review of emerging methods and clinical applications.* Cell Rep Med 2026 (Nov). PMID 42994434 | 10.1016/j.xcrm.2026.103134 | PEER-REVIEWED (full text read) | SR, PRISMA 2020; PubMed, Ovid, Embase, WoS; custom RoB tool adapted from QUADAS-2/PROBAST; no registration found in text | to Mar 2026 | 35 (204 identified → 148 screened → 82 full text) | 3 prostate studies: MRI-PTPCa, PCaSAM, U-Found (plus multi-organ Triad). ProViCNet, ProFound, Prost-LM and EmbeddingProstate were not found in the text. | **Yes, by exclusion.** "Articles describing the fine-tuning of general-purpose LLMs were excluded because such models usually operate on text alone … and do not learn representations from the MRI signal itself." | Model-class split (unimodal FM vs VLM) × task (diagnosis, segmentation, outcome prediction, report generation). No capability ladder. | **MEDIUM–HIGH. Closest existing review.** |
| G2 | Rajendran P, Safari M, He W, … Yang. *Foundation models in medical image analysis: a systematic review and quantitative analysis.* Med Image Anal 2027;(Jan) (epub 2026). PMID 42696936; arXiv 2510.16973 | 10.1016/j.media.2026.104293 | PEER-REVIEWED (full text read) | "PRISMA-style" SR + pooled Dice/AUC; PubMed, IEEE, arXiv, Google Scholar | 1 Jan 2022–28 Feb 2026 | 237 (VFM 137, VLFM 100) | MRI-PTPCa and ProstNFound (micro-ultrasound); HistoEncoder (pathology) | Yes, by exclusion: "focused solely on textual or clinical report analysis" was an exclusion criterion | Architectural taxonomy (VFM: SAM-based / generalist; VLFM) | MEDIUM–LOW |
| G3 | Huang SC, Jensen M, Yeung-Levy S, … Chaudhari AS. *A Systematic Review and Implementation Guidelines of Multimodal Foundation Models in Medical Imaging.* Res Sq 2025 (Apr). PMID 40343333 | 10.21203/rs.3.rs-5537908/v1 | PREPRINT (abstract only) | SR | 2012–2024 | 48 (of 1,144) | Not stated | Not stated | "Unified terminology" | LOW–MEDIUM |
| G4 | Sun Y, Wen X, … Jiang. *Visual-language foundation models in medical imaging: SR and MA of diagnostic and analytical applications.* Comput Methods Programs Biomed 2025 (Aug). PMID 40424873 | 10.1016/j.cmpb.2025.108870 | PEER-REVIEWED; INACCESSIBLE-FULL-TEXT (abstract only) | SR+MA, PROSPERO CRD42024575746, QUADAS-AI | inception–31 Dec 2024 | 106 (94 in MA) | Not stated | No | Task split (classification, segmentation, report generation, VQA) | LOW–MEDIUM |
| G5 | Mehmood S, Khan FM, … Khan. *Vision-language foundation models for multimodal medical image understanding and report generation: a narrative review with quantitative synthesis.* Front Med 2026. PMID 43005564 | 10.3389/fmed.2026.1958283 | PEER-REVIEWED; abstract only | NR + "focused audit" of 13 studies | 2020–2025 | >50 | Not stated | Not stated | Proposes a minimum clinical validation and reporting standard | LOW–MEDIUM |
| G6 | Alfattni G. *Advances in Multimodal AI in Radiology: Data Integration, Foundation Models, and Clinical Applications—A Narrative Review.* Healthcare 2026 (Sep). PMID 42881655 | 10.3390/healthcare14193216 | PEER-REVIEWED; abstract only | NR; 9 sources; single reviewer | not stated | 111 (of 1,154) | Not stated | Covers image-report fusion through MLLMs | Progression narrative (fusion → contrastive → VLM → MLLM → FM) | LOW–MEDIUM |
| G7 | Ryu JS, Kang H, Chu Y, Yang. *Vision-language foundation models for medical imaging: a review of current practices and innovations.* Biomed Eng Lett 2025. PMID 40917147 | 10.1007/s13534-025-00484-6 | PEER-REVIEWED; abstract only | "Systematic examination" (method unclear) | 2022–2024 | n/s | n/s | n/s | "Structured taxonomy to categorise existing models" | LOW |
| G8 | Paschali M, Chen Z, Blankemeier L, … Chaudhari AS. *Foundation Models in Radiology: What, How, Why, and Why Not.* Radiology 2025;314(2). PMID 39903075 | 10.1148/radiol.240597 | PEER-REVIEWED; abstract only | NR (educational) | n/a | n/a | n/s | n/s | n/s | LOW |
| G9 | Tavakoli N, … Rahsepar. *Generative AI and Foundation Models in Radiology: Applications, Opportunities, and Potential Challenges.* Radiology 2025 (Nov). PMID 41251552 | 10.1148/radiol.242961 | PEER-REVIEWED; abstract only | NR | n/a | n/a | n/s | n/s | n/s | LOW |
| G10 | Moor M, Banerjee O, … Rajpurkar P. *Foundation models for generalist medical AI.* Nature 2023;616:259–265. PMID 37045921 | 10.1038/s41586-023-05881-4 | PEER-REVIEWED; abstract only | Perspective | n/a | n/a | No | n/a | GMAI concept | LOW (conceptual background) |
| G11 | Uppuluri PC, Yang CW. *The Emergence of Foundation Models in U.S. Radiology: A Narrative Review…* Acad Radiol 2026 (Mar). PMID 41266222 | 10.1016/j.acra.2025.10.063 | PEER-REVIEWED; abstract only | NR | Jan 2022–May 2025 | n/s | n/s | n/s | No | LOW |
| G12 | Vergara-Richart A, … Jiménez-Pastor A. *Vision Foundation Models in Radiology: A Scoping Review of Data, Methodology, Evaluation and Clinical Translation.* arXiv 2607.07219 (Jul 2026) | arXiv:2607.07219 | PREPRINT (abstract page only) | ScR, PRISMA-ScR; image-only FMs | Jan 2017–Mar 2026 | 67 | Not mentioned (brain MRI, thoraco-abdominal CT, CXR dominate) | Image-only by design | No | LOW |
| G13 | Razzaq T, Taj M, Iqbal A. *Multimodal AI in Healthcare: Review of Vision-Language Foundation Models for Real-World Medical Applications.* arXiv 2611.19958 (Nov 2026). The page lists journal ref "2026 Sep;181:105075" and DOI 10.1016/j.jbi.2026.105075 (journal version not checked) | arXiv:2611.19958 | PREPRINT (journal version unverified) | Review; method not described | n/s | n/s | Not mentioned | n/s | "Definitive taxonomy of the medical VLM landscape" (architectural: contrastive → generative MLLM → dense grounding → MoE → RL reasoning) | LOW–MEDIUM |
| G14 | Hartsock I, Rasool G. *Vision-language models for medical report generation and VQA: a review.* Front Artif Intell 2024;7:1430984. PMID 39628839 | 10.3389/frai.2024.1430984 | PEER-REVIEWED; abstract only | NR | n/a | 16 models, 18 datasets | n/s | n/s | No | LOW |
| G15 | Zhao Z, Liu Y, … Shen D. *CLIP in medical imaging: A survey.* Med Image Anal 2025;102:103551. PMID 40127590 | 10.1016/j.media.2025.103551 | PEER-REVIEWED; abstract only | Survey | n/s | n/s | n/s | n/s | CLIP pretraining vs CLIP-driven applications | LOW |
| G16 | Yu Y, Zhang P, Xia C, … Xie. *Foundation Models for Glioma MRI: A Systematic Scoping Review of Clinical Applications and Translational Readiness.* Brain Sci 2026 (Oct). PMID 43088275 | 10.3390/brainsci16111159 | PEER-REVIEWED; abstract only | ScR, PRISMA-ScR, 6 sources | to 26 Jul 2026 | 125 (of 3,688) | No (glioma) | Charted VLM/LLM applications (n=22) separately | Category scheme (promptable seg., reusable representations, VLM/LLM, molecular, governance) | LOW topic overlap, but **the closest design analogue**: an organ-specific FM scoping review |
| G17 | Wakili MA, … Sharif. *VLMs in Medical Imaging for Cancer Diagnosis: A Bibliometric Review.* Bioengineering 2026;13(4):466. PMID 42072260 | 10.3390/bioengineering13040466 | PEER-REVIEWED; abstract only | Bibliometric | 2021–2025 | 408 records | Listed in a table (per the web snippet) | No | Themes | LOW |
| G18 | Qamar S. *Language-Guided Segmentation of Medical Images: A Review of Foundation Models.* Bioengineering 2026;13(7):803. PMID 42510469 | 10.3390/bioengineering13070803 | PEER-REVIEWED; abstract only | Survey | n/s | n/s | Mentions prostate MRI (UniverSeg/SAM PEFT, per web snippet) | n/a | Text-prompt / LLM-embedded / hybrid | LOW (relevant to localisation by text) |
| G19 | Kalinzi J, Islam T, Ahmed K. *Binding Text to Pixels: A Narrative Review of Supervision Granularity in Language-Guided Chest Radiograph Segmentation and Grounding.* J Imaging 2026;12(11):559. PMID 43082949 | 10.3390/jimaging12110559 | PEER-REVIEWED; abstract only | Structured NR | to Sep 2026 | n/s | No (CXR) | Separates train-time binding from inference-time output | **Five-level granularity ladder** for where text binds to the image | LOW topic overlap; **precedent for a "ladder"-style taxonomy and for grounding as verification** |

### 2.3 Reports, hallucination, VQA and LLMs in radiology (language layer)

| ID | Citation | DOI | Status | Type | n incl. | Prostate? | Overlap |
|---|---|---|---|---|---|---|---|
| L1 | Huang JL, Zhu JQ, Ni XG. *Effectiveness, Safety, and Workflow Burden of LLM-Based Medical Report Generation: SR.* J Med Internet Res 2026;28:e97007. PMID 42715525 | 10.2196/97007 | PEER-REVIEWED; abstract only | SR with RoB and GRADE-informed certainty; to 15 May 2026 | 101 | Not stated (MRI is a subgroup) | LOW–MEDIUM |
| L2 | Lee RC, … Duong. *Use of LLMs on Radiology Reports: A Scoping Review.* J Am Coll Radiol 2026 (Mar). PMID 41196263 | 10.1016/j.jacr.2025.10.005 | PEER-REVIEWED; abstract only | ScR; PubMed+Embase | 69 | n/s | LOW–MEDIUM (text-only) |
| L3 | Al Zaabi A, … Lutfi. *Trends and Trajectories in the Rise of LLMs in Radiology: Scoping Review.* JMIR Med Inform 2025;13:e78041. PMID 41364806 | 10.2196/78041 | PEER-REVIEWED; abstract only | ScR, Arksey & O'Malley + PRISMA-ScR; "No formal risk-of-bias assessment" | 67 | n/s | LOW (useful methods precedent) |
| L4 | Reichenpfader D, Müller H, Denecke K. *A scoping review of LLM-based approaches for information extraction from radiology reports.* npj Digit Med 2024;7. PMID 39182008 (protocol: BMJ Open 2023, PMID 38070902) | 10.1038/s41746-024-01219-0 | PEER-REVIEWED; abstract only | ScR, PRISMA-ScR, **published protocol** | 34 | n/s | LOW (methods precedent) |
| L5 | Alabed S, … Langlotz. *LLMs for simplifying radiology reports: SR and MA.* Lancet Digit Health 2026 (Feb). PMID 41698858 | 10.1016/j.landig.2025.100960 | PEER-REVIEWED; abstract only | SR+MA | n/s | n/s | LOW |
| L6 | Ito R, … Naganawa. *AI and LLMs for radiology reports in non-English settings: a scoping review … CLEAR-equity framework.* Radiol Med 2026 (Dec). PMID 43190894 | 10.1007/s11547-026-02330-w | PEER-REVIEWED; abstract only | ScR, PRISMA-ScR | 151 | n/s | LOW |
| L7 | Izhar A, Idris N, Japar N. *Medical radiology report generation: a SR of current DL methods.* Artif Intell Med 2025;168:103220. PMID 40700862 | 10.1016/j.artmed.2025.103220 | PEER-REVIEWED; abstract only | SR, PRISMA | 78 | n/s (CXR-dominated) | LOW |
| L8 | Tran C, … Umair M. *Recent advances in AI for radiology report generation: a brief review.* BJR AI 2026;3(1). PMID 42063603 | 10.1093/bjrai/ubag003 | PEER-REVIEWED; abstract only | Focused review | 14 (CXR) | No | LOW |
| L9 | Wang X, … Chen X. *A survey of DL-based radiology report generation using multimodal inputs.* Med Image Anal 2025;103:103627. PMID 40382855 | 10.1016/j.media.2025.103627 | PEER-REVIEWED; abstract only | Survey | n/s | n/s | LOW |
| L10 | Martín-Noguerol T, López-Úbeda P, Luna A. *Hallucinations in generative LLMs for radiology: a comprehensive review.* Curr Probl Diagn Radiol 2027;56(1):24–29 (epub Oct 2026). PMID 42977577 | 10.1067/j.cpradiol.2026.10.014 | PEER-REVIEWED; abstract only | NR | n/a | n/s | LOW (verification layer) |
| L11 | Noshin MB, … Rahman M. *Medical VQA with multimodal: a systematic mini review (2023–2026).* Front Digit Health 2026;8:1848710. PMID 42369445 | 10.3389/fdgth.2026.1848710 | PEER-REVIEWED; abstract only | "PRISMA" mini review | 27 | n/s | LOW |
| L12 | Hao Y, … Kalantari S. *LLM integrations in cancer decision-making: SR and MA.* npj Digit Med 2025;8:450. PMID 40676129 | 10.1038/s41746-025-01824-7 | PEER-REVIEWED; abstract only | SR+MA | 56 (15 cancer types) | Possibly some; not stated | LOW |
| L13 | Urology LLM narrative/systematic reviews: Solano 2024 J Endourol (PMID 38874270, SR, 78 records); Qin 2024 BJUI Compass (PMID 39323919, NR); Tzelves 2024 Arch Esp Urol (PMID 39238293, NR); Talyshinskii 2023 Front Surg (PMID 37744723); Nedbal 2024 Curr Opin Urol (PMID 37962176); Khawaja 2025 Curr Opin Urol (PMID 40104869); Rinderknecht 2026 Urologie (PMID 41946949) | see PMIDs | PEER-REVIEWED; abstract only | NR/SR | – | Not MRI-specific; patient information, admin, education | LOW |

### 2.4 AI/DL for prostate MRI (detection, segmentation, PI-RADS): the "detection" layer

All of these are PEER-REVIEWED. Only the abstract or PubMed record was read unless marked otherwise. All are pre-FM in scope: CNN/radiomics/ML. None covers VLMs or report-only LLMs. Each rates LOW–MEDIUM overall because each covers just one rung of our taxonomy (detection, or segmentation/anatomy).

| ID | Citation | DOI | Type / method | Search dates | n | Note |
|---|---|---|---|---|---|---|
| D1 | Sushentsev N, … Rundo L. Insights Imaging 2022;13:59. PMID 35347462 | 10.1186/s13244-022-01199-3 | SR; CLAIM/RQS/QUADAS-2 | (per project record) | 28 (17 fully assessed) | DL vs traditional ML for csPCa |
| D2 | Twilt JJ, van Leeuwen KG, Huisman HJ, … de Rooij M. Diagnostics 2021;11(6):959. PMID 34073627 | 10.3390/diagnostics11060959 | NR | – | – | Classification/detection algorithms |
| D3 | Syer T, … Punwani S. Cancers 2021;13(13):3318. PMID 34282762 | 10.3390/cancers13133318 | SR | – | – | AI vs radiologists |
| D4 | Cuocolo R, … Imbriaco M. Eur Radiol 2020;30(12). PMID 32607629 | 10.1007/s00330-020-07027-w | MA | – | – | ML for csPCa |
| D5 | Castillo T JM, Arif M, Niessen WJ, … Veenland JF. Cancers 2020;12(6):1606. PMID 32560558 | 10.3390/cancers12061606 | SR | – | – | ML applications for significant PCa |
| D6 | Roest C, Fransen SJ, Kwee TC, Yakar D. Life 2022;12(10):1490. PMID 36294928 | 10.3390/life12101490 | SR | – | – | DL vs radiologists |
| D7 | Rouvière O, … Souchon R. Diagn Interv Imaging 2023. PMID 36517398 | 10.1016/j.diii.2022.11.005 | SR | – | – | Accuracy on independent cohorts |
| D8 | Molière S, … Renard-Penna R. Eur Urol Oncol 2025;8(4):1182–1202. PMID 39547898 | 10.1016/j.euo.2024.11.001 | SR; QUADAS-2 + CLAIM | Jan 2020–Sep 2023 | 25 | Only one-third externally validated |
| D9 | Gete KY, Ayele AA. Abdom Radiol 2026 (Dec). PMID 42240646 | 10.1007/s00261-026-05594-y | SR + HSROC MA, PRISMA-DTA, QUADAS-2; STARD-AI/CLAIM/DECIDE-AI items | 2010–Jun 2025 | 36 (9,411 pts) | Pooled sens 0.91, spec 0.55 |
| D10 | Wu H, … Dong Q. Eur Radiol 2026 (Dec 5). PMID 43142433 | 10.1007/s00330-026-13138-7 | MA; QUADAS-2/QUADAS-C/METRICS | to 30 Jun 2026 | 26 | MRI reader workflows + ultrasound |
| D11 | Chung C, … Abdom Radiol 2026 (Jun). PMID 42364040 (project id `chung2026_meta`) | 10.1007/s00261-026-05639-2 | SR+MA | – | 7 meta-analysed | External AUC 0.83 |
| D12 | Fassia MK, … Radiol Artif Intell 2024;6(4):e230138. PMID 38568094 | 10.1148/ryai.230138 | SR | – | 48 | Segmentation (anatomy layer) |
| D13 | Singh D, Salazar Gutiérrez JP, Rouvière O, … Eur J Radiol 2026 (Sep). PMID 42142521 | 10.1016/j.ejrad.2026.112930 | **Rapid scoping review**, PRISMA-ScR + Cochrane rapid review methods | no time limit | 2 (of 284) | Screening setting; **methods precedent for "rapid scoping"** |
| D14 | Cuocolo R, Ponsiglione A, Agrotis G, … ESUR Prostate MRI WG. Eur Radiol 2027 (Jan; epub 2026). PMID 42760428 | 10.1007/s00330-026-12836-6 | Special report / consensus statements (full text read); no systematic search | – | – | Commercial AI devices, post-market surveillance, human–AI interaction. **No FM/VLM/LLM content** beyond one sentence: "Self-supervised and weakly supervised learning reduce dependence on large, annotated datasets". |
| D15 | Penzkofer T, Padhani AR, Turkbey B, … Barentsz J. ESUR/ESUI position paper. Eur Radiol 2021;31(12). PMID 33991226 | 10.1007/s00330-021-08021-6 | Consensus statement | – | – | AI development requirements |
| D16 | Turkbey B, Huisman H, Fedorov A, … Haider MA. *Requirements for AI Development and Reporting for MRI PCa Detection in Biopsy-Naive Men: PI-RADS Steering Committee v1.0.* Radiology 2025. PMID 40232134 | 10.1148/radiol.240140 | Guidance | – | – | Requires transparency on training/test data; encourages open datasets. **Relevant to the charting of data overlap.** |
| D17 | Belue MJ, Turkbey B. *Tasks for AI in prostate MRI.* Eur Radiol Exp 2022;6:33. PMID 35908102 | 10.1186/s41747-022-00287-9 | NR | – | – | **A workflow task listing; partial precedent for our capability taxonomy (pre-FM). Full text not read.** |
| D18 | Belue MJ, Harmon SA, … Turkbey B. *Low rate of adherence to CLAIM among published prostate MRI AI algorithms.* J Am Coll Radiol 2023. PMID 35922018 | 10.1016/j.jacr.2022.05.022 | Review/audit | – | – | Reporting-quality precedent |
| D19 | Others screened (LOW): Bolocan 2025 J Imaging (PMID 41150011); Valizadeh 2025 JMRI (PMID 40613800); Stevenson/Turkbey 2025 Expert Rev Med Devices (PMID 40056148); Alis 2025 Diagnostics (PMID 40506914); Michaely 2022 (PMID 35453847); Zhao 2026 PCPD (PMID 40721879); Yan 2025 Acad Radiol (PMID 40058989); Chen 2025 Biomedicines (PMID 41595557); Kumar 2025 (PMID 40400999); He 2023 (PMID 37546423); Chaddad 2023 (PMID 37568655); Koopmans 2026 Abdom Radiol (PMID 42570088); Turkbey & Haider 2022 BJR (PMID 34860562) and AJR (PMID 34877870); Cuocolo 2019 Eur Radiol Exp (PMID 31392526); Harmon 2019 (PMID 31063138); plus about 15 radiomics/EPE/BCR SR-MAs found in P6 | see PMIDs | – | – | – | Detection, radiomics or staging scope only |

---

## 3. Notes on the HIGH and MEDIUM overlap reviews

### G1. Tordjman et al., Cell Rep Med 2026 (closest; MEDIUM–HIGH)
- **What it is:** a PRISMA 2020 systematic review of image FMs and VLMs in **MRI across all organs**. It searched four databases up to March 2026: 204 records → 35 included studies. Brain dominates (18/35). There are 3 prostate studies: MRI-PTPCa (MRI–pathology FM for Gleason grading), PCaSAM (SAM adaptation for segmentation and PI-RADS) and U-Found.
- **Overlap with us:**
  - Same model classes for the image side (SSL FM, contrastive VLM, generative VLM, report generation).
  - It explicitly separates image-ingesting models from text-only LLMs, and excludes the latter.
  - Its custom RoB tool has a domain "D3: appropriate evaluation and **leakage control**" plus "U2: pretraining transparency". This partly anticipates our training/test overlap theme.
  - It discusses clinical-fidelity metrics for report generation (RadGraph, RaTEScore, LLM-as-judge) and recommends "structured expert reader evaluation using explicit error taxonomies".
- **Gaps relative to us:**
  1. Not prostate-specific. It covers 3 prostate studies and none of ProViCNet, ProFound, Prost-LM or EmbeddingProstate. This may partly be due to its exclusion of preprints with fewer than 5 citations and its search ending in March 2026.
  2. Text-only LLMs are excluded, so it cannot compare them with image-reading models.
  3. No capability ladder. Its organising axes are model class and task.
  4. No dataset-level audit of public-benchmark reuse.
  5. Its RoB tool is custom and its search string is narrow (keywords "vision-language model" or "foundation model" AND "MRI" only).
- **Implication:** our review must cite it and position itself as the **prostate-specific, capability-organised, image-vs-text** complement. If our evidence base ends up being mostly the same handful of prostate image FMs, a reviewer could reasonably say Tordjman already covers the image side.

### E1. Alzate-Grisales et al., JMIR 2026 (MEDIUM)
- **What it is:** a prostate-specific PRISMA-ScR scoping review (5 databases, January 2021 – December 2025, 26 studies) of **multimodal fusion**, defined as at least 2 data sources (imaging + clinical/pathology/molecular/PSMA).
- **Overlap with us:** prostate focus, scoping-review design, and charting of validation and reproducibility (7/26 externally validated; 7/26 with public code).
- **Gaps relative to us:**
  - "Multimodal" here means data fusion, not FMs or VLMs. There is one vision-text contrastive model (PCa-CoViT) and one LLM report-structuring example.
  - It excludes unimodal MRI-only AI, so image-only prostate FMs are out of scope.
  - It has no image-vs-text distinction and no capability taxonomy.
- **Implication:** this is the strongest prostate-specific ScR precedent. It shows that journals will accept a prostate ScR on a model-class theme. The construct overlap, however, is partial.

### E2. Fujiwara et al., Abdom Radiol 2026 (MEDIUM; abstract only)
- A narrative review of mpMRI-centred multimodal AI.
- The abstract explicitly mentions FMs (transferable representations) and LLMs (report-to-structure conversion). It also lists "leakage-resistant validation" and "transparent disclosure of input availability and model provenance" among translation requirements.
- It is narrative and organised around fusion and applications. A full-text check is needed to see whether it catalogues prostate FMs or VLMs.

### E3. Cavallo et al., Abdom Radiol 2026 (MEDIUM; abstract only; project id `cavallo_review_2026`)
- A perspective that uses prostate MRI reporting as a "stringent testbed" for **text-only LLMs**.
- It lists failure modes: hallucinated measurements, flipped negations, wrong laterality.
- It proposes bounded, auditable tasks with **"no new facts" generation, provenance, human sign-off**.
- This covers the *language* and *evidence-verification* rungs of our taxonomy for text-only systems. It does not cover image-interpreting models or a literature map.
- Our review should adopt its safety vocabulary and cite it. It is not a competing evidence synthesis.

---

## 4. Differentiation analysis

Each element of the planned scope is rated against everything found:

| Planned scope element | Status | Evidence |
|---|---|---|
| **Prostate-specific focus on FMs and VLMs (image-interpreting)** | **NOT COVERED** as a dedicated review. Partly covered inside organ-general reviews. | G1 (3 prostate studies), G2 (MRI-PTPCa only), E1 (fusion, not FMs), E2 (narrative, mentions FMs). No prostate FM/VLM review was found on PubMed (P5, P10, P19) or arXiv/web (W1–W3). |
| **Separating image-interpreting models from report-only language models** | **PARTLY COVERED.** G1 and G2 draw the line *by exclusion*: they drop text-only LLMs. E3 covers only the text side. No review **charts both sides together** for prostate, or audits whether "multimodal" prostate models actually depend on the image when the report text already contains the answer (for example, PI-RADS stated in the report). | G1 exclusion quote; G2 exclusion criterion (iv); E3 abstract. Liu et al. 2026 (Res Sq, PMID 42818963, PREPRINT, primary study, not a review) shows blank-image ablations barely changed accuracy for top VLMs on oncology VQA. This supports the importance of the distinction, but outside prostate. |
| **Capability taxonomy (anatomy → localisation → measurement → detection → interpretation → language → evidence verification)** | **NOT FOUND in this form.** Partial precedents: Belue & Turkbey 2022 (D17), a pre-FM list of AI tasks across the prostate MRI workflow; Kalinzi 2026 (G19), a five-level "granularity ladder" for text-to-pixel binding in CXR; the ESUR 2027 human-AI interaction paradigms (D14); architectural taxonomies (G2, G7, G13). | Our ladder must be explicitly differentiated from D17 (read its full text first) and credited to G19 as a related idea. |
| **Training-data overlap or contamination with public test sets (PI-CAI, Prostate-MRI-US-Biopsy, Prostate158)** | **PARTLY COVERED as a principle. NOT COVERED as a prostate dataset-level audit.** G1 includes a "leakage control" RoB domain. E2 calls for "leakage-resistant validation". D16 (PI-RADS Steering Committee) requires training/test data transparency. Liu 2026 builds a contamination-controlled benchmark (not prostate). No review was found that charts, per prostate FM/VLM, which public prostate datasets were used for pretraining or fine-tuning versus evaluation. | P18 search (3 hits, none a review), G1 full text, D16 abstract. |
| **Evidence verification (grounding, provenance, faithfulness)** | **PARTLY COVERED**: for text LLMs in prostate reporting (E3, perspective), for CXR grounding (G19), and for hallucination in general radiology (L10). Not covered for prostate image-VLMs. | as cited |
| **Detection / segmentation layer (CNN era)** | **WELL COVERED** (D1–D13). Our review should *summarise and cite* this layer, not re-review it. | many SR/MAs, including 2026 HSROC MA (D9) and Eur Radiol MA (D10) |
| **LLMs on prostate MRI report text (PI-RADS assignment, extraction)** | **NOT COVERED by a dedicated review.** Only primary studies exist: Lee BJR 2025; Akdal Dolek 2026; Wen 2026; Kadirli 2026; Firoozeh 2026; Zhang Acad Radiol 2026 (PMID 41521112); Di Palma 2025; Qiu 2026. General radiology-LLM ScRs exist (L2–L4). | P7, P8, P14, W3 |

**Honest assessment**
- **A differentiated review appears feasible.** We found no review that is prostate-specific, covers both image-interpreting FMs/VLMs and report-only LLMs, and organises them by a capability ladder with a data-overlap audit.
- **The margin is narrower than it looks, and it is closing fast.** The two most relevant reviews (G1 Tordjman, Cell Rep Med, Nov 2026; E1 Alzate-Grisales, JMIR, Nov 2026) appeared in the last two months. Three more prostate multimodal/LLM reviews appeared in *Abdominal Radiology* in August 2026 (E2, E3, E5).
- **The image-interpreting prostate FM/VLM evidence base is small.** Likely about 10–25 studies including preprints: ProViCNet, ProFound, MRI-PTPCa, PCaSAM, U-Found, Prost-LM, EmbeddingProstate, Zhang 2025 npj generalist segmentation, Facuse/de Almeida SSL, continual-pretraining ViT, and others. Much of the novelty would therefore rest on **framing**: the taxonomy, the input-provenance distinction and the overlap audit. Peer reviewers may see framing as a weaker contribution than new synthesis.
- **Including the report-only LLM studies as an explicit comparison arm substantially strengthens differentiation and the evidence base.** That literature is sizable and has not been reviewed for prostate.
- Before claiming novelty: run the full search (Embase/Scopus/WoS/IEEE/arXiv API), re-check for new reviews at protocol registration and again before submission, and read D17 and E2 in full.

---

## 5. Methodology references (verified) and what we must follow

### 5.1 Core scoping-review methodology

| Ref | Citation | Identifier | Verification |
|---|---|---|---|
| M1 | Arksey H, O'Malley L. Scoping studies: towards a methodological framework. *Int J Soc Res Methodol* 2005;8(1):19–32. | doi:10.1080/1364557032000119616 | **Full text read** (White Rose eprint 1618). Five stages: (1) identifying the research question; (2) identifying relevant studies; (3) study selection; (4) charting the data; (5) collating, summarising and reporting the results. Plus an "optional" consultation exercise. On quality: "quality assessment does not form part of the scoping study remit"; scoping studies "do not … appraise the quality of evidence in the primary research reports in any formal sense". |
| M2 | Levac D, Colquhoun H, O'Brien KK. Scoping studies: advancing the methodology. *Implement Sci* 2010;5:69. PMID 20854677 | doi:10.1186/1748-5908-5-69 | Abstract verified. Recommends: linking purpose and question; balancing feasibility with breadth; iterative **team** selection and extraction; numerical summary plus qualitative thematic analysis; consultation as a **required** knowledge-translation component. |
| M3 | Peters MDJ, Marnie C, Tricco AC, … Khalil H. Updated methodological guidance for the conduct of scoping reviews. *JBI Evid Synth* 2020;18(10):2119–2126. PMID 33038124 | doi:10.11124/JBIES-20-00167 | Abstract verified (JBI 2014 guidance, updated 2017 and 2020; aligned with PRISMA-ScR). |
| M4 | Peters MDJ, Godfrey C, McInerney P, … Munn Z. Best practice guidance and reporting items for the development of scoping review protocols. *JBI Evid Synth* 2022;20(4):953–968. PMID 35102103 | doi:10.11124/JBIES-21-00242 | Abstract verified (protocol checklist). |
| M5 | Pollock D, Peters MDJ, Khalil H, … Munn Z. Recommendations for the extraction, analysis, and presentation of results in scoping reviews. *JBI Evid Synth* 2023;21(3):520–532. PMID 36081365 | doi:10.11124/JBIES-22-00123 | Abstract verified (extraction, basic qualitative content analysis, presentation). |
| M6 | JBI Manual for Evidence Synthesis, Chapter 10: Scoping reviews. Aromataris E, Lockwood C, Porritt K, Pilla B, Jordan Z (eds). JBI; 2024. | doi:10.46658/JBIMES-24-09 | **Partly verified.** The JBI Confluence page lists the current chapter as *Pollock D, Peters MDJ, Tricco AC, Munn Z, Jia RM, Alexander L, Pieper D, Evans C, Godfrey CM, Brandão de Moraes E, Saran A, Campbell F, Khalil H. Scoping reviews (2026)*. The previous version was Peters, Godfrey, McInerney, Munn, Tricco, Khalil (2020). The page has a section "10.2.8 Critical appraisal or risk-of-bias assessment", but its **body text could not be read** (dynamic page). Cite the version actually consulted, with access date. |
| M7 | Munn Z, Peters MDJ, Stern C, Tufanaru C, McArthur A, Aromataris E. Systematic review or scoping review? *BMC Med Res Methodol* 2018;18:143. PMID 30453902 | doi:10.1186/s12874-018-0611-x | Abstract verified. Scoping reviews fit when the purpose is "to identify knowledge gaps, scope a body of literature, clarify concepts or to investigate research conduct". They can also be precursors to SRs. |
| M8 | Tricco AC, Lillie E, Zarin W, … Straus SE. PRISMA Extension for Scoping Reviews (PRISMA-ScR): Checklist and Explanation. *Ann Intern Med* 2018;169(7):467–473. PMID 30178033 | doi:10.7326/M18-0850 | Abstract verified: "20 essential reporting items and 2 optional items". Item titles verified on prisma-statement.org/scoping (see §5.2). |
| M9 | Rethlefsen ML, Kirtley S, Waffenschmidt S, … PRISMA-S Group. PRISMA-S: an extension to the PRISMA Statement for Reporting Literature Searches in Systematic Reviews. *Syst Rev* 2021;10:39. PMID 33499930 | doi:10.1186/s13643-020-01542-z | Abstract verified: 16 reporting items, and it applies to "systematic reviews and related review types". |

### 5.2 PRISMA-ScR items we must report
Item titles were verified on prisma-statement.org/scoping:
1. Title
2. Structured summary
3. Rationale
4. Objectives
5. **Protocol and registration**
6. Eligibility criteria
7. Information sources
8. Search
9. Selection of sources of evidence
10. Data charting process
11. Data items
12. **Critical appraisal of individual sources of evidence**
13. Synthesis of results
14. Selection of sources of evidence (results)
15. Characteristics of sources of evidence
16. **Critical appraisal within sources of evidence**
17. Results of individual sources of evidence
18. Synthesis of results
19. Summary of evidence
20. Limitations
21. Conclusions
22. Funding

The web page did not mark which 2 items are optional. In the published checklist they are understood to be items **12 and 16** (critical appraisal). **Confirm against the Tricco 2018 checklist PDF before citing.**

### 5.3 Key requirements for R01 (from M1–M9)
- **Question framed with PCC (Population, Concept, Context)**, per JBI M3/M6. For example:
  - P = prostate MRI examinations or models developed for them.
  - C = foundation, vision-language and language models, and their capabilities.
  - Context = any clinical or research setting, 2019–2026, peer-reviewed plus preprints, labelled separately.
  - The PCC mnemonic itself comes from JBI guidance. The body text of the current chapter was not accessible, so confirm the wording.
- **A priori protocol**, using the M4 checklist and registered **before screening**.
- **Search reported with PRISMA-S.** Full strings for every database, dates, limits, peer review of the search (PRESS) if possible, and deduplication method.
- **Two independent reviewers** for at least a calibration sample, as recommended by Levac M2. Record agreement.
- **Charting form piloted and iteratively refined** (Arksey stage 4; Pollock M5). Charted items should include:
  - input provenance (image pixels / radiologist text / both / text containing the label);
  - capability rung;
  - datasets used for pretraining, fine-tuning and testing, with overlap status;
  - weights and code availability;
  - external validation.
- **Synthesis**: numerical summary plus basic qualitative content analysis (M5). **No pooled effect sizes.**
- **No mandatory risk-of-bias assessment.**
  - Arksey & O'Malley state that quality assessment is not part of the remit (M1).
  - PRISMA-ScR treats critical appraisal as reportable but optional (M8; confirm item numbers).
  - The current JBI chapter has a dedicated section on critical appraisal / RoB, but its text was not read. Its position must be confirmed before citing.
  - Recommended: chart **reporting completeness** (CLAIM 2024 / TRIPOD+AI / TRIPOD-LLM items) as a descriptive variable, and state explicitly that this is not a risk-of-bias judgement.
- **Optional consultation stage** (Arksey) or required consultation (Levac): use the project's radiologist co-author input.

### 5.4 Registration options
- **PROSPERO does not accept scoping reviews.** A search-engine excerpt of the official eligibility page (crd.york.ac.uk/PROSPERO/help/eligibility) reads: "Scoping reviews are not currently accepted but may be in future." Direct fetch of the page returned no text (JavaScript-rendered), so **open the page manually and screenshot it for the evidence package.**
- **OSF Registries** (free, any design) is the standard alternative. Other options: Figshare; INPLASY (fee-based; secondary sources say it accepts scoping reviews, not verified); or publishing the protocol (for example in *JBI Evidence Synthesis* or *BMJ Open*; Reichenpfader L4 is a precedent).

### 5.5 Reporting and appraisal standards for charting included studies

| Standard | Citation | Status (verified) |
|---|---|---|
| CLAIM 2024 Update | Tejani AS, Klontzas ME, Gatti AA, … Radiol Artif Intell 2024;6(4):e240300. PMID 38809149. doi:10.1148/ryai.240300 | Published (record verified) |
| TRIPOD+AI | Collins GS, Moons KGM, Dhiman P, … BMJ 2024;385:e078378. PMID 38626948. doi:10.1136/bmj-2023-078378 | Published; 27-item checklist; supersedes TRIPOD 2015 |
| TRIPOD-LLM | Gallifant J, … Bitterman DS. Nat Med 2025;31(1):60–69. PMID 39779929. doi:10.1038/s41591-024-03425-5 | Published; 19 main items / 50 subitems; "living" guideline. **Relevant to the text-only LLM arm.** |
| STARD-AI | Sounderajah V, Guni A, Liu X, … Ashrafian H. Nat Med 2025;31(10):3283–3289. PMID 40954311. doi:10.1038/s41591-025-03953-8 (Author Correction 2026, PMID 42443516) | Published; 18 new/modified items added to STARD 2015 |
| QUADAS-AI | Sounderajah V, et al. Nat Med 2021;27(10):1663–1665 (letter announcing the tool), PMID 34635854, doi:10.1038/s41591-021-01517-0. Protocol: Guni A, Sounderajah V, Whiting P, Bossuyt P, Darzi A, Ashrafian H. JMIR Res Protoc 2024;13:e58202, PMID 39293047, doi:10.2196/58202 | **Still in development as far as could be found.** The 2024 protocol aimed to finalise "by the end of 2024 … by the beginning of 2025". A PubMed title search for "QUADAS-AI" on 2026-12-25 found no published final tool. Some reviews (G4, E8) report "using QUADAS-AI" anyway. Treat its status as unconfirmed. |
| PROBAST+AI | Moons KGM, Damen JAA, Kaul T, … van Smeden M. BMJ 2025;388:e082505. PMID 40127903. doi:10.1136/bmj-2024-082505 | Published; separate development (16 signalling questions) and evaluation (18) parts |
| FUTURE-AI | Lekadir K, Frangi AF, Porras AR, … BMJ 2025;388:e081554. PMID 39909534. doi:10.1136/bmj-2024-081554 | Published; 6 principles (fairness, universality, traceability, usability, robustness, explainability) and 30 best practices. A deployment and trustworthiness guideline, not an appraisal tool. |
| PI-RADS Steering Committee AI requirements v1.0 | Turkbey B, Huisman H, Fedorov A, … Haider MA. Radiology 2025. PMID 40232134. doi:10.1148/radiol.240140 | Published. Prostate-specific data and metric requirements. Useful charting fields (training/test data transparency, true-negative definition with at least 2-year follow-up). |

Not verified in this session: METRICS (radiomics quality score, used by D10 and the Cavallo 2025 EuSoMII audit, PMID 39739041), DECIDE-AI, CLAIM 2020.

### 5.6 Scoping vs systematic vs rapid review: recommendation
**A scoping review (JBI methodology, PRISMA-ScR reporting, OSF-registered protocol) is the appropriate design.**
- Munn et al. (M7) list the purposes of a scoping review as identifying knowledge gaps, scoping a body of literature, clarifying concepts and investigating research conduct. Those match R01 exactly: concept clarification through the capability taxonomy and the image-vs-text distinction, gap mapping, and research-conduct questions such as data overlap and weight availability.
- A **systematic review** suits a narrow question answered by pooling comparable outcomes, and it needs formal risk-of-bias assessment. Our included studies use heterogeneous tasks (segmentation, detection AUROC, report-generation metrics, VQA accuracy, retrieval). G1 Tordjman, G5 and L1 all found that this heterogeneity prevented meta-analysis.
- A validated RoB tool for FM/VLM studies is also missing. QUADAS-AI is unfinished, and G1 had to build a custom tool.
- A **rapid review** (Cochrane Rapid Reviews Methods Group: Garritty C et al., *J Clin Epidemiol* 2021;130:13–22, PMID 33068715, doi:10.1016/j.jclinepi.2020.10.007; updated recommendations Garritty C et al., *BMJ* 2024;384:e076335, PMID 38320771, doi:10.1136/bmj-2023-076335) exists to deliver timely evidence for a decision-maker, using sanctioned shortcuts such as single screening and limited databases. We have no urgent decision-maker, and shortcuts would weaken a novelty-dependent review.
- One legitimate option is a **rapid scoping review** (precedent: Singh et al. 2026, D13, which combined PRISMA-ScR with Cochrane rapid methods). Consider it only if the team cannot staff dual screening, and report every shortcut explicitly.
- A systematic review with meta-analysis could become a follow-on, for example on detection AUROC of prostate FMs on PI-CAI-style external tests, once the scoping review shows enough comparable studies (M7: scoping reviews as "precursors").

---

## 6. Unverified or inaccessible items

| Item | Problem | Action needed |
|---|---|---|
| E3 Cavallo 2026 (Abdom Radiol) | Abstract only. Springer returned HTTP 503; no PMC copy. | Get the full text through a library. Check whether it reviews any image-VLMs. |
| E2 Fujiwara 2026; E5 Doniyor 2026; D9 Gete 2026; D10 Wu 2026; D8 Molière 2025; G4 Sun 2025; L1, L2, L5, L7, L9, L10; G8, G9 | Abstract only (paywalled; not read) | Read full texts for any review rated MEDIUM or above (especially E2). |
| D17 Belue & Turkbey 2022, *Tasks for AI in prostate MRI* | Full text not read (open access; PMC9339059) | **Must read** before claiming the capability taxonomy is new. |
| G3 Huang/Chaudhari 2025 (Res Sq); G12 Vergara-Richart 2026 (arXiv); G13 Razzaq 2026 (arXiv; JBI journal version not verified) | Preprints; abstract pages only | Check for peer-reviewed versions; read G13's taxonomy. |
| E6 Haque/Türkbey 2025; D19 Bolocan, Valizadeh, Stevenson (open-access PMC available) | Not read beyond abstract | Low priority. |
| Jiao L et al., *Foundation Model for Medical Imaging: A Comprehensive Review*, IEEE Trans Artif Intell 2025; Veldhuizen et al. (VFM review); Azad et al. 2023 (survey) | Seen only as citations inside G2; **not verified** | Verify before citing. |
| *IMAGING* 17(2) 2025, "AI in prostate cancer diagnosis: a SR of advances in Gleason grade and PI-RADS classification" (doi 10.1556/1647.2025.00325 per web snippet) | Web snippet only; not verified | Verify. Possibly MEDIUM–LOW. |
| JBI Manual Ch.10 (2024 manual; chapter version 2026) | Body text of §10.2.8 (critical appraisal) and the PCC definition not readable | Read and quote the current JBI position on critical appraisal. |
| PRISMA-ScR optional items (12 and 16) | Not explicitly confirmed from the checklist PDF | Confirm on the Tricco 2018 checklist. |
| PROSPERO exclusion of scoping reviews | Confirmed only through a search-engine excerpt of the official page plus secondary guides | Manual check and screenshot. |
| QUADAS-AI final publication | None found as of 2026-12-25 (PubMed title search) | Re-check at protocol stage. |
| Databases not searched: Embase, Scopus, WoS, IEEE Xplore, ACM DL, Google Scholar, arXiv API | No access in this session | Required for the formal search. |

*Source attribution: bibliographic records and abstracts came from PubMed (NCBI). Full texts came from PubMed Central (PMC13811339, PMC13814363, PMC13886139, PMC13681227) and the White Rose Research Online eprint for Arksey & O'Malley. arXiv records came from arxiv.org abstract pages. DOIs are given for every record above.*
