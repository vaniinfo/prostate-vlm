# R01: general vision foundation models and medical image–text / vision-language models, with the MRI and prostate MRI evidence

**Agent scope:** general and medical encoders and VLMs, and what has been shown for MRI and for prostate MRI. Prostate-specific foundation models (ProViCNet, ProFound, EmbeddingProstate as a model, Prost-LM) and review articles are covered by other agents. They appear here only where they report results for *general or medical* models on prostate MRI.

**Date of all searches:** 2026-12-25. **Method:** PubMed (MCP), web search, arXiv abstract and HTML pages, Hugging Face model cards, publisher pages, PMC full text (MCP), and the Crossref API (one record). No weights or datasets were downloaded and no terms were accepted. One PDF was saved: `pdf/omnimedvqa_2402.09181.pdf`. Text is extracted locally with pypdf.

**Conventions**
- **Status** is one of PEER-REVIEWED, PREPRINT, MODEL-CARD-OR-TECH-REPORT, or INACCESSIBLE-FULL-TEXT.
- **Verification level:**
  - **V1**: the full text or a primary page was read for the specific claims.
  - **V2**: abstract or metadata only (PubMed or arXiv abstract).
  - **V3**: a secondary source or search snippet only. Do not cite V3 claims without re-checking.
  - **P**: carried over from the project's `docs/evidence/*.csv`. Not re-checked in this pass.
- **Input:** IMG, TXT or IMG+TXT, plus 2D, 2.5D or 3D.
- **MRI in training:** DOC (documented), ND (not documented) or ABS (documented absent).
- **Capability tags:** ANA, LOC, QNT, DET, INT, LNG, VER.
- **INFERRED** marks my own inference.
- All numbers are as reported by the authors, with the table cited where I saw it.

---

## 1. Search log

| # | Date | Source | Exact query / URL | Hits | Screened → kept |
|---|---|---|---|---|---|
| S1 | 2026-12-25 | PubMed | `(GPT-4V OR GPT-4o OR "vision language model" OR multimodal large language model OR Gemini) AND prostate MRI` | 15 | 15 → 4 (Prost-LM, Wang QIMS, KAMP-Net [S2], text-only LLM studies as contrast) |
| S2 | 2026-12-25 | PubMed | `(multimodal large language model OR GPT-4 vision OR vision-language) AND prostate AND (MRI OR magnetic resonance) AND image` | 9 | 9 → 3 (Wang QIMS, KAMP-Net, Align-then-Refine) |
| S3 | 2026-12-25 | PubMed | `(ChatGPT OR GPT-4 OR Claude OR Gemini OR LLaVA) AND prostate AND (images OR image interpretation) AND (MRI OR PI-RADS)` | 85 | First 25 screened by title. The query is noisy ("Gemini" matches genes, "clip" matches surgical clips) → 1 (Shi 2025, text input, INFERRED). The other 60 were **not screened**. |
| S4 | 2026-12-25 | PubMed | `("segment anything" OR SAM OR MedSAM) AND prostate AND MRI AND segmentation` | 11 | 11 → 8 |
| S5 | 2026-12-25 | PubMed | `(MedGemma OR BiomedCLIP OR MedSigLIP OR DINOv2 OR DINOv3) AND (MRI OR magnetic resonance)` | 37 | 20 metadata records returned and screened → 7. **17 PMIDs were not returned by the tool and were not screened.** |
| S6 | 2026-12-25 | PubMed | `10.1148/radiol.240273 OR 10.1148/radiol.240955 OR 10.1148/radiol.240689` | 3 | 3 → 3 |
| S7 | 2026-12-25 | PubMed | `(GPT-4V OR GPT-4o OR Gemini OR Claude OR "multimodal large language model") AND (MRI images OR "magnetic resonance images") AND diagnostic accuracy` | 201 | Not screened: the query matched noise ("Gemini" gene, "Claude"). Recorded for transparency. |
| S8 | 2026-12-25 | PubMed | `Sellergren A[Author] AND MedGemma` | 1 | 1 → 1 (MedGemma, Nat Med 2026) |
| S9 | 2026-12-25 | PubMed (2024+) | `(vision-language model OR multimodal large language model) AND (MRI) AND (report generation OR visual question answering) AND benchmark` | 13 | 13 → 7 |
| S10 | 2026-12-25 | PubMed | `(text prompt OR text-prompted OR language-guided OR referring) AND segmentation AND (universal OR foundation model) AND MRI AND prostate` | 7 | 7 → 1 (already found) |
| S11 | 2026-12-25 | PubMed | `("vision-language" OR "vision language" OR "multimodal large language model" OR "GPT-4V" OR "GPT-4o" OR MedGemma OR CLIP) AND prostat* AND (MRI OR "magnetic resonance")` | 40 | 40 → 2 new (Wang K Acad Radiol 2026, Zou JIIM 2026) |
| S12 | 2026-12-25 | PubMed | `(MedGemma OR Qwen OR LLaVA OR Lingshu OR "large language model") AND prostate AND (MRI OR mpMRI OR bpMRI) AND (fine-tuned OR images OR slice)` | 18 | 18 → 0 new image-based studies (all others are text-only or off-topic) |
| S13 | 2026-12-25 | PubMed | SAT text-prompt segmentation (author/title query) | 0 | Used the arXiv page instead |
| S14 | 2026-12-25 | PubMed | exact title of Cheng et al. (Research Square) | 0 | Not indexed. Crossref API used instead. |
| W1 | 2026-12-25 | Web | `GPT-4o vision prostate MRI images PI-RADS multimodal large language model evaluation` | 10 | Text-only studies, plus 1 general GPT-4V study |
| W2 | 2026-12-25 | Web | `arXiv vision-language model zero-shot prostate MRI MedGemma Qwen-VL lesion PI-RADS benchmark` | 9 | A4-MR, contamination-controlled VQA, longitudinal MRI, Multi-RADS (text) |
| W3 | 2026-12-25 | Web | `"prostate" MRI images "GPT-4V" OR "GPT-4 Vision" OR "GPT-4o" image input lesion detection study 2025 2026` | 9 | Wang QIMS (image input) |
| W4 | 2026-12-25 | Web | `multimodal large language model prostate MRI image interpretation zero-shot medRxiv OR arXiv 2026` | 9 | No new image studies |
| W5 | 2026-12-25 | Web | `GPT-4V radiology images MRI diagnostic accuracy study ...` | 9 | 3 Radiology papers (verified in S6) |
| W6 | 2026-12-25 | Web | `prostate MRI visual question answering dataset VQA vision-language arXiv` | 9 | RadImageNet-VQA, PSMA PET/CT VLM, OmniMedVQA, PMC-VQA |
| W7 | 2026-12-25 | Web | `OmniMedVQA source datasets list MRI prostate`; `GMAI-MMBench 284 datasets prostate MRI ...`; `SLAKE ... pelvic cavity ...` | 9 / 9 / 10 | Led to primary checks (§4) |
| W8 | 2026-12-25 | Web | `3D MRI report generation vision-language model benchmark brain MRI ... AutoRG-Brain` | 10 | AutoRG-Brain, PerFact, ViBMR, NeuroFusion |
| W9 | 2026-12-25 | Web | `prostate MRI radiology report generation from images vision-language model PI-RADS report generation 2026` | 9 | No image→prostate-report study except A4-MR |
| W10 | 2026-12-25 | Web | `"vision foundation model" OR DINOv2 OR "SAM" benchmark prostate MRI PI-CAI frozen encoder linear probe ... BiomedCLIP MedSigLIP` | 9 | EmbeddingProstate Table 2, MFM-Geom (BiomedCLIP), DINOv2 radiology benchmark |
| W11 | 2026-12-25 | Web | `MedGemma prostate MRI evaluation PI-RADS zero-shot OR fine-tuned` | 10 | 0 (web). PubMed S11 later found Wang K 2026. |
| W12 | 2026-12-25 | Web | `"prostate" "MRI" multimodal LLM "GPT-5" OR "Gemini 2.5" OR "Claude" images lesion localization zone benchmark 2026 arXiv` | 9 | **Cheng et al. Research Square 2026 (9 VLMs on PI-CAI)** |
| W13 | 2026-12-25 | Web | `BiomedParse v2 prostate MRI transition zone lesion text prompt segmentation results` | 10 | No prostate numbers. Found the text-promptable-lesion benchmark (arXiv 2612.26666). |
| X1 | 2026-12-25 | Crossref API | `api.crossref.org/works/10.21203/rs.3.rs-11731416/v1` | 1 | Full abstract and 14 authors of Cheng et al. |

**Primary pages opened (V1/V2):**
- Model cards: HF MedSigLIP-448, MedGemma-1.5-4b-it, MedGemma-2-e4b-it, BiomedCLIP.
- arXiv abstract or HTML pages: 2604.05081, 2512.17396 (v2 HTML), 2408.03361 (v7 HTML, both halves), 2405.20421 (v5 HTML), 2406.06007 (HTML), 2102.09542 (HTML), 2611.35785 (HTML, first 100k characters), 2610.13056 (HTML, first 100k characters), 2312.02366 (v4 HTML), 2602.00214 (HTML), 2608.13309, 2608.17926, 2609.15603, 2612.26666, 2312.17183.
- Publisher page: QIMS HTML (qims-2026-1778).
- PMC full text via MCP: PMC13793145 (Policy-optimized MedGemma).
- OmniMedVQA PDF (arXiv 2402.09181) read locally.
- **Failed:** nature.com (503), pmc.ncbi.nlm.nih.gov PMC12232764 (reCAPTCHA), CVF supplement (403), Nature Sci Data VQA-RAD (503).

---

## 2. Master table

### 2A. Studies that put **prostate MRI images** into a general or medical foundation model or VLM (highest priority)

| id | Citation | DOI / URL | Status | Verif. | Input | Model(s) & adaptation | Prostate MRI data | Tags | Key results (author-reported) | Limitations / notes | Relevance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| wang_qims_2026 | Wang Y, et al. LLM-assisted risk stratification of PI-RADS 3–4 prostate lesions under constrained bpMRI input. *Quant Imaging Med Surg* 2026;16(12):944 | 10.21203/qims-2026-1778 (PMID 43146190) | PEER-REVIEWED | V1 (publisher HTML) | IMG+TXT; **2D JPG**, 9 radiologist-selected slices per lesion (index ±1 slice × T2W/DWI/ADC) | "ChatGPT-5.2 Thinking", web interface. Zero-shot, 3 sessions, majority vote. Prompts in Chinese. | 158 patients (46 csPCa), single centre, PI-RADS 3–4 only | DET, INT, LNG | **Image only (I): AUC 0.568 (0.475–0.660)**, the lowest of 6 conditions; binary accuracy 0.297 (Table 2, Table 5). I+H 0.574; I+D 0.705; D 0.738; D+H 0.659; **I+H+D 0.817**. Mixed model: image OR 0.89 (p=0.52); radiologist description OR 3.64; history OR 1.53 (Table 3). Readers: restricted input 0.769; full bpMRI 0.841 (Table 4). | No detection, DICOM or 3D reading; windowing not standardised; no external validation; one model version. The signal comes from the radiologist's **text description**, not the image. | **Direct evidence that a frontier general VLM adds little from prostate MRI images.** |
| cheng_rs_2026 | Cheng Z, Zhang H, Yi W, …, Alexander DC, Zhou Y. Exploring multimodal integration in vision-language models for clinically significant prostate cancer detection. Research Square, posted 2026-12-08 | 10.21203/rs.3.rs-11731416/v1 | PREPRINT (not peer-reviewed; no journal stated) | V2 (Crossref abstract); model list and per-model numbers V3 | IMG+TXT (3 bpMRI sequences + PSA + prostate volume). 2D/3D handling not verified. | 9 VLMs, e.g. "GPT-5.6-Sol" (abstract). A search snippet also names Gemini-3.5-Flash, Qwen3.6-35B-A3B and Lingshu-32B (V3). Zero-shot (INFERRED from design). | **PI-CAI, 1,439 cases** | DET, INT, VER (calibration, conflict) | 28 input combinations. Mean AUROC of the top-4 models: **0.570** (single sequence) → **0.618** (all sequences) → **0.682** (+ clinical measures) (abstract). When clinical and image signals conflict, the models lean on the clinical measures. Poorer discrimination goes with poorer calibration. V3 snippet only: Gemini-3.5-Flash best, mean AUROC 0.695; with all inputs 0.768 (0.741–0.793) vs Lingshu-32B 0.567. | Full text not read. Image format, prompt and slice selection unknown. | **Largest test so far of general/medical VLMs on prostate MRI images. Weak image-only signal.** |
| a4mr_2026 (Table 8 baselines) | A4-MR: Abnormality Aware Anatomical Alignment for MR. arXiv 2610.13056 (Oct 2026) | arxiv.org/abs/2610.13056 | PREPRINT | V1 (HTML Table 8) | IMG→TXT (report generation). MedGemma marked "(3D)". How Qwen received images is **not stated**. | Zero-shot Qwen2.5-VL-3B and -32B, MedGemma-1.5-4B. Decipher-MR and A4-MR with a trained projection. | Proprietary "Dataset B" (~1,000 prostate studies per HTML; the project CSV/snippet said 300, **discrepancy**). Test set of 60 balanced studies. | DET, QNT, LNG | PI-RADS ≥4 balanced accuracy: Qwen-3B 50.0; Qwen-32B 48.8; MedGemma-1.5 43.8; Decipher-MR 56.7±3.1; A4-MR 60.0±5.7; **constant answer 50.0**. Volume answered/60: 52 / 1 / 22. Volume MAE (cc): 1233 / 43.0 / 35.2 vs 16.7 for A4-MR, and **11.1 for a box-ellipsoid with no LLM** (Table 8). Authors: an image prefix "carries organ size but little lesion information". | n=60, proprietary data, high refusal rate in zero-shot models. | Zero-shot generalist VLMs at or below chance on prostate MRI. QNT is better done without an LLM. |
| embeddingprostate_baselines | EmbeddingProstate, arXiv 2611.35785 (Nov 2026): baseline rows only | arxiv.org/abs/2611.35785 | PREPRINT | V1 (HTML; Table 1c and Table 2 read via WebFetch extraction) | IMG (3D) ↔ TXT (report) retrieval; IMG linear probe | **Released (zero-shot) BiomedCLIP, MedSigLIP, RadCLIP, UniMed-CLIP**, and the same models fine-tuned on the source pairs. DINOv2 as a frozen or fine-tuned encoder. | Site B, Site A-7k (institutional reports). PI-CAI, Site C, PROMIS (csPCa). | LNG (retrieval), DET | Image→report R@10, released checkpoints: **0.016–0.043**; R@1 ≤0.003 (≈ chance). Fine-tuned: BiomedCLIP 0.378/0.381, UniMed-CLIP 0.350/0.399, MedSigLIP 0.254/0.264, RadCLIP 0.249/0.307 (Table 1c). DINOv2 csPCa AUROC, linear probe / fine-tune: PI-CAI 0.692 / 0.652±0.029; Site C 0.742 / 0.711±0.117; PROMIS 0.660 / 0.667±0.069 (Table 2). MedSigLIP and BiomedCLIP are **not** in the csPCa probe table. | Retrieval uses 2D medical CLIPs on a 3D task (adaptation details not extracted). Pretraining overlap is flagged for some rows. | **Only direct test of medical CLIP models (incl. MedSigLIP, BiomedCLIP) on prostate MRI–report retrieval. They fail zero-shot and are modest after fine-tuning.** |
| wang_k_acadrad_2026 | Wang K, et al. Integrating 3D volumetric segmentation and LLM-based classification for csPCa detection on mpMRI: multi-institutional external validation. *Acad Radiol* 2026;33(10):4444–4464 | 10.1016/j.acra.2026.06.029 (PMID 42425805) | PEER-REVIEWED | V2 (abstract) | IMG; **2D slice-wise** (MedGemma) + 3D V-Net | **MedGemma-4B-IT fine-tuned (LoRA per keywords)** for slice-level csPCa classification, combined with V-Net metrics | 5,050 patients (3,896 development; 1,154 external) | DET | External: Combined Model 1 AUROC **0.900 (0.882–0.918)**; Model 2 0.885. Both beat all individual V-Net/LLM metrics by ΔAUROC 0.060–0.145 (abstract). The standalone MedGemma AUROC is **not in the abstract**. | Full text not read. MedGemma is used as a **classifier**, not a language generator. One author affiliation is a company. | Fine-tuned medical VLM as a prostate MRI image classifier. |
| hu_npjdm_2026 | Hu J, et al. Policy optimized MedGemma for multimodal prostate cancer care. *npj Digit Med* 2026 (Aug 5) | 10.1038/s41746-026-03009-2 (PMID 43073293; PMC13793145) | PEER-REVIEWED | V1 (PMC full text via MCP) | IMG (MRI, US, WSI) + TXT rationale; MRI preprocessing per volume (crop, resample). Token dimensionality not established. | MedGemma 4B backbone with MedSigLIP-derived features, task heads. RL-DAPO tunes a structured "clinical rationale" decoder. | **PI-CAI lesion segmentation, N=220 evaluable cases**; μ-RegPro (MRI+US, 108); Prostate Fused-MRI-Pathology (28) | LOC, DET, LNG, VER | PI-CAI lesion **DSC 0.901 [0.884–0.918]** MRI-only (Table 1); 0.930 multi-sequence (Table 2). MRI+US gland DSC 0.899 vs 0.872 MRI-only (p=0.012, Table 3). **Rationale audit (Table 9):** 40 rationales, 2 raters; factual correctness 4.3/5; unsupported-assertion rate **7.5% (12/160 statements)**; cited-region masking Δconfidence −0.18 vs random −0.04. | **Caution (INFERRED):** a PI-CAI *lesion* DSC of 0.90 is far above typical published values (e.g. EmbeddingProstate lesion Dice 0.467 on PI-CAI; Prostate158 PCa DSC 0.45). "Evaluable cases", the case subset and the Dice unit need checking before citing. Comparator rows are taken from other papers ("contextual"). Data/code availability statement not found in the PMC text. | Only peer-reviewed study that couples a medical VLM with **evidence verification** (rationale grounding audit) on prostate data. Needs critical appraisal. |
| olmos_isbi_2026 (MFM-Geom) | Olmos JA, Manzanera A, Martínez F. A geometric multimodal foundation model integrating bp-MRI and clinical reports in prostate cancer classification. ISBI 2026 (arXiv 2602.00214) | arxiv.org/abs/2602.00214 | PEER-REVIEWED (ISBI 2026 per arXiv journal-ref; proceedings not opened) | V1 (HTML) | IMG (3D via weight inflation) + TXT (**templated "report" built from PI-CAI clinical variables**, not radiologist free text) | **BiomedCLIP ViT-B/16 + PubMedBERT, fine-tuned** (BCE + InfoNCE), SPD/Riemannian head | PI-CAI (5-fold CV); Prostate158 external (imaging only) | DET | 10% of training data: AUC-PR 90.67±1.17. External, imaging-only UFM-Geom: AUC-PR 90.61 vs 86.52 for the class-token baseline. | Text includes PSA, PSAD and volume, so part of the signal is clinical (INFERRED). | BiomedCLIP adapted to prostate bpMRI. |
| zou_jiim_2026 | Zou F, et al. Clinical context-dependent value of bpMRI-derived imaging representations for prostate cancer risk stratification. *J Imaging Inform Med* 2026 | 10.1007/s10278-026-02490-1 (PMID 42989018) | PEER-REVIEWED | V2 | IMG (features from T2W/DWI/ADC) | "CLIP" features (variant not stated in abstract), ViT, radiomics | 536 PCa patients, 2 campuses | DET/INT (risk) | Independent test: combined clinical+imaging 0.921; radiomics best imaging-only 0.844. **PSA grey zone: CLIP AUC 0.785** vs clinical 0.381 (abstract). | Full text not read. CLIP variant and adaptation unknown. | CLIP-family encoder used on prostate MRI. |
| yuan_media_2027 (KAMP-Net) | Yuan Y, et al. KAMP-Net: knowledge-aligned multi-modal prompt-tuning network for prostate cancer diagnosis from bpMRI. *Med Image Anal* 2027 (Feb) | 10.1016/j.media.2026.104363 (PMID 42976526) | PEER-REVIEWED | V2 | IMG+TXT (PI-RADS-criteria prompts) | CLIP-style VLM, prompt-tuned; zone-aware routing | 2 public + 1 private + 1 external private cohort | DET, LOC, INT | "Competitive" patient-level diagnosis and lesion localisation; reduces false positives in PI-RADS 3 cases (abstract, no numbers). | Numbers not extracted. | Prostate-specific use of a CLIP-type model (overlaps with the other agent's scope). |
| sun_embc_2026 | Sun C, et al. Align then refine: text-guided 3D prostate lesion segmentation. IEEE EMBC 2026 | 10.1109/EMBC60369.2026.11836744 (PMID 43232904) | PEER-REVIEWED | V2 | IMG+TXT, 3D bpMRI | Multi-encoder U-Net with a text–image alignment loss | PI-CAI | LOC | Claims state-of-the-art on PI-CAI (abstract, no numbers). | Numbers not extracted. | Language-guided lesion localisation on prostate MRI. |

**SAM-family models applied to prostate MRI.** All are IMG only, so they cover segmentation (ANA/LOC) and do not involve language.

| id | Citation | DOI | Status | Verif. | Key prostate MRI result (author-reported, abstract) | Notes |
|---|---|---|---|---|---|---|
| chen_media_2024_masam | Chen C, et al. MA-SAM: modality-agnostic SAM adaptation for 3D medical image segmentation. *Med Image Anal* 2024;98:103310 | 10.1016/j.media.2024.103310 | PEER-REVIEWED | V2 | Without prompts, beats nnU-Net by **+2.6% Dice on MRI prostate segmentation** | SAM fine-tuned with 3D adapters (ANA) |
| chen_pmb_2026 | Chen J, et al. RL-guided SAM for MRI prostate and dominant intraprostatic lesion auto-segmentation. *Phys Med Biol* 2026;71(3) | 10.1088/1361-6560/ae4287 | PEER-REVIEWED | V2 | PI-CAI 1,476 + TCIA 803 patients. Prostate DSC 0.896±0.070; **DIL DSC 0.592±0.192**, detection rate 89% | Fine-tuned SAM with RL box localiser (ANA, LOC) |
| liu_plosone_2026 | Liu X, et al. Slice-based YOLO-SAM hybrid prompting. *PLoS One* 2026;21(11):e0360939 | 10.1371/journal.pone.0360939 | PEER-REVIEWED | V2 | Prostate158, 2D: Dice CG 89.2%, PZ 76.8%, **lesion 65.3%** | 2D slice protocol; authors caution against cross-protocol comparisons |
| vu_isbi_2026 | Vu V, et al. SC-SAM: specialist-generalist… ISBI 2026 | 10.1109/ISBI61048.2026.11515917 | PEER-REVIEWED | V2 | State-of-the-art (SOTA) claimed on a prostate MRI semi-supervised benchmark; beats MedSAM (no numbers) | — |
| ba_sensors_2026 | Ba Q, et al. MedFineSAM. *Sensors* 2026;26(9) | 10.3390/s26092879 | PEER-REVIEWED | V2 | Domain generalisation on a prostate MRI benchmark (no numbers) | — |
| zhang_jbhi_2025 | Zhang G, et al. IPLC+: SAM-guided pseudo-label correction for SFDA. *IEEE JBHI* 2025;29(12):9060–72 | 10.1109/JBHI.2025.3613497 | PEER-REVIEWED | V2 | Multi-site prostate segmentation; beats 10 SFDA methods (no numbers) | — |
| kou_bioeng_2024 | Kou W, et al. Interactive cascaded network… *Bioengineering* 2024;11(8) | 10.3390/bioengineering11080796 | PEER-REVIEWED | V2 | Prostate lesion segmentation. SAM + rejection network; about half the images annotated manually ≈ full manual accuracy | Interactive (box) prompts |
| men_medphys_2026 | Men K, et al. SAM-ART for MRI-guided adaptive radiotherapy. *Med Phys* 2026;53(2):e70257 | 10.1002/mp.70257 | PEER-REVIEWED | V2 | 38 prostate + 10 rectal patients, daily MRI. DSC 0.934±0.023 for ROIs | Organ-at-risk/target contouring, not lesions |

### 2B. General and medical foundation models: facts relevant to MRI and prostate MRI

| id | Model / citation | URL / DOI | Status | Verif. | Input | MRI in training | Prostate MRI in train/eval | Tags (native) | MRI / prostate evidence | Licence / access | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medgemma_natmed_2026 | Sellergren A, et al. An open vision-language model for diverse medical applications (MedGemma + MedSigLIP). *Nat Med* 2026;32(10):3695–3704 | 10.1038/s41591-026-04626-w (PMID 42839104; PMC13668717); preprint arXiv 2507.05201 | **PEER-REVIEWED** (corrects `models.csv`, which says "preprint") | V2 (PubMed abstract) | IMG+TXT, 2D | MedGemma 1 card: MRI not mentioned (project record P) | None (pathology only) | LNG, INT, DET | Abstract: +2.6–10% medical VQA, +15.5–18.1% CXR classification vs Gemma 3. No MRI claim in the abstract. | HAI-DEF terms, gated (P) | Update the citation in the project files |
| medgemma15 | MedGemma 1.5 4B-it (card) and MedGemma 1.5 Technical Report, arXiv 2604.05081 (v1 6 Apr 2026, v2 1 May 2026) | huggingface.co/google/medgemma-1.5-4b-it | MODEL-CARD-OR-TECH-REPORT / PREPRINT | V1 (card + arXiv abstract) | IMG+TXT; 3D via "long-context 3D volume slicing" | **DOC**: "MRI Dataset 1", axial multi-parametric MRI of head, abdomen and knee | **None** for MRI (prostate only in pathology) | DET (classification), LNG | MRI Dataset 1, 10-condition macro-accuracy: Gemma 3 4B 51.1; MedGemma 1 4B 51.3; **MedGemma 1.5 4B 64.7**; MedGemma 1 27B 57.4 (card). The card says multimodal ability is "primarily evaluated on single-image tasks". | HAI-DEF terms; **gated** (accept conditions) | Released 2026-01-13 |
| medgemma2 | MedGemma 2 E4B / 26B-A4B (card), released 2026-12-03 | huggingface.co/google/medgemma-2-e4b-it | MODEL-CARD | V1 (card) | IMG+TXT; volumetric input recommended at 70–140 tokens per slice | **DOC** (same head/abdomen/knee MRI set) | None for MRI | LNG, LOC (CXR region detection) | **No MRI or CT evaluation on the card** ("Evaluations ... on CT, MRI ... not included") | HAI-DEF + Prohibited Use Policy; gated | The card cites the Nat Med paper |
| medsiglip | MedSigLIP-448 (card); paper as above | huggingface.co/google/medsiglip-448 | MODEL-CARD (paper peer-reviewed) | V1 (card) | IMG (448×448, 2D) ↔ TXT | **DOC**: "slices of CT and MRI volumes" across body parts (regions not itemised) | Not documented for MRI (prostate only in pathology data) | LNG (retrieval / zero-shot), DET (probe) | Card evaluations cover CXR, derm, ophthalmology and pathology. **No MRI evaluation.** On prostate MRI–report retrieval (third party): released R@10 0.034/0.016; fine-tuned 0.254/0.264 (EmbeddingProstate Table 1c). | HAI-DEF; gated | 2D only |
| biomedclip | BiomedCLIP; Zhang S, et al. *NEJM AI* 2024/2025;2(1):AIoa2400640 | 10.1056/AIoa2400640; HF card | PEER-REVIEWED | V1 (card) | IMG (224, ViT-B/16) ↔ TXT (PubMedBERT, context 256) | **ND** (PMC-15M figure–caption pairs; no modality breakdown on card; "brain MRI" only as an example label) | ND | LNG, DET (zero-shot) | Third-party prostate MRI uses: retrieval, released R@10 0.031/0.022; fine-tuned 0.378/0.381 (EmbeddingProstate). MFM-Geom fine-tuned on PI-CAI. Brain MRI headache classification (Rafsani, *Sci Rep* 2025, 10.1038/s41598-025-18507-8: 89.96% migraine vs HC, V2). Basis of MedCLIP-SAMv2 (brain tumour MRI among 4 tasks; *MedIA* 2025, 10.1016/j.media.2025.103749, V2). | MIT; card restricts use to research, deployed use out of scope | — |
| dinov2 (MRI uses) | DINOv2 used as an encoder on MRI | — | — | V2 / V1 | IMG 2D (slice-wise) | ABS (natural images) | Prostate: EmbeddingProstate Table 2 (above) | DET, ANA | Medical Slice Transformer (DINOv2): breast MRI AUC 0.94 vs 0.91 (3D ResNet), knee MRI 0.85 vs 0.69 (Müller-Franzes, *Sci Rep* 2025, 10.1038/s41598-025-09041-8). Breast MRI triage: AUC 0.77 internal/external (Nguyen, *Eur Radiol* 2026, 10.1007/s00330-026-12782-3). DINOv2 radiology benchmark (Baharoon, arXiv 2312.02366, PREPRINT, V1 HTML): MRI sets are MSD Hippocampus, MSD Heart, Brain Tumor. **No prostate.** | Apache-2.0 (P) | DINOv3 MRI evidence: only cardiac T1 motion correction found (PMID 42641972, V2 title only) |
| sam_medsam | SAM / MedSAM / MedSAM2 / SAM-Med3D | see `models.csv` | P | P | IMG (+ point/box prompt) | MedSAM, MedSAM2: DOC (P) | Prostate in training: **not re-verified** (the project notes the itemised lists were not checked) | ANA, LOC | Prostate MRI applications are in the SAM table in §2A | P | — |
| biomedparse | BiomedParse v1 (*Nat Methods* 2025) / v2 | 10.1038/s41592-024-02499-w | PEER-REVIEWED (v1) | P | IMG+TXT (text-prompted segmentation) | DOC | **DOC (v2 targets include prostate transition zone and prostate lesion on MRI)** (P) | LOC, ANA | No published prostate-lesion numbers found (W13). The third-party benchmark arXiv 2612.26666 (brain/breast MRI, abdominal CT) shows that 7 text-promptable models segment the *named* non-largest lesion in ≤12% of prompts (V2). | Research use (P) | Grounding is unverified for prostate |
| sat_2023 | Zhao Z, et al. Large-vocabulary segmentation for medical images with text prompts (SAT). arXiv 2312.17183 v5 (Jul 2025) | arxiv.org/abs/2312.17183 | PREPRINT (no journal-ref on arXiv) | V2 | IMG+TXT 3D | Not stated in abstract | **Not verified** (72 datasets, 497 classes; prostate not named in abstract) | LOC, ANA | SAT-Pro ≈ 72 nnU-Nets; +7.1% Dice over MedSAM (abstract) | not checked | Check the dataset list |
| others (P) | PMC-CLIP, UniMed-CLIP, MedImageInsight, RadCLIP, CT-CLIP, Merlin, M3D-CLIP/LaMed, RadFM, LLaVA-Med, Med-Flamingo, HuatuoGPT-Vision, Lingshu, Hulu-Med, MRI-CORE, Triad, BrainIAC, Decipher-MR, OmniMRI, MR3D-VL | `docs/evidence/models.csv` | as in `models.csv` | P | — | as in `models.csv` (CT-CLIP and Merlin: ABS; BrainIAC: brain only; OmniMRI: prostate ≈7% of data per project registry) | **Prostate MRI evaluation found only for:** UniMed-CLIP and RadCLIP (EmbeddingProstate retrieval), Triad (EmbeddingProstate Table 2, overlap flagged), Decipher-MR (A4-MR Table 8), Lingshu-32B (Cheng et al., V3) | — | Lingshu-7B/32B, HuatuoGPT-Vision, LLaVA-Med and MedGemma-4B were evaluated on RadImageNet-VQA (aggregate only; §4) | — | Not re-verified here |

### 2C. General and medical VLMs evaluated on **MRI images**, not prostate (context for transfer)

| id | Citation | DOI | Status | Verif. | Design | Key MRI result | Tags |
|---|---|---|---|---|---|---|---|
| strotzer_radiology_2024 | Strotzer QD, et al. Toward foundation models in radiology? GPT-4V… *Radiology* 2024;313(2):e240955 | 10.1148/radiol.240955 | PEER-REVIEWED | V2 | 515 single images (CT, MRI, radiographs), GPT-4V API | Modality 100% and region 99.2% correct. Brain tumour MRI free-text diagnosis 90% (45/50). **False-positive rates 86.5% (free text) and 67.7% (binary)**. "Failed to detect, classify, or rule out abnormalities". | ANA, DET, VER |
| suh_radiology_2024 | Suh PS, et al. Radiologists vs GPT-4V and Gemini Pro Vision on Diagnosis Please. *Radiology* 2024;312(1):e240273 | 10.1148/radiol.240273 | PEER-REVIEWED | V2 (+V3 for MRI breakdown) | 190 cases (23 genitourinary), images + history captured from PDF | Overall GPT-4V 49% at T=1 vs radiologists 61%. MRI subset 44–50% (V3 snippet). Prostate-specific cases **not reported**. | INT |
| schramm_radiology_2025 | Schramm S, et al. Multimodal prompt elements… GPT-4V in challenging brain MRI cases. *Radiology* 2025;314(1):e240689 | 10.1148/radiol.240689 | PEER-REVIEWED | V2 | 60 brain MRI cases, 7 prompt groups | **Image alone 2.2%; annotated image alone 1.1%**; image+annotation+history+description 69%. Description OR 68.03. | INT, VER |
| dse_eurradiol_2026 | Hallucination filtering in radiology VLMs using discrete semantic entropy. *Eur Radiol* 2026;36(7):6107–18 | 10.1007/s00330-026-12384-z | PEER-REVIEWED | V2 | VQA-Med 2019 + 206 cases (60 MRI), GPT-4o/4.1 | Baseline accuracy 51.7% / 54.8%. After filtering DSE >0.3, GPT-4o 76.3% on the 334/706 retained questions. | VER |
| artefact_npjdm_2025 | Understanding the robustness of VLMs to medical image artefacts. *npj Digit Med* 2025;8:727 | 10.1038/s41746-025-02108-w | PEER-REVIEWED | V2 | Brain MRI, OCT, CXR | MRI accuracy 0.645, falling 3.34% with weak artefacts; strong artefacts detected at low rates (0.115–0.194 across modalities) | VER |
| contamination_rs_2026 | An automated, contamination-controlled VQA benchmark for VLMs on 3D oncology imaging. Research Square 2026 | 10.21203/rs.3.rs-10747614/v1 (PMC13622859) | PREPRINT | V2 | Liver CT/MRI, lung CT, brain MRI; 2,509 cases, 33,870 questions; 5 VLMs zero-shot | Accuracy 0.28–0.81, not reliable across cohorts. **Replacing the image with a blank changed accuracy little for the top models.** Public vs private brain gap +0.17–0.19. | VER, LNG |
| auntminnie_jiim_2026 | How robust are radiology teaching-case benchmarks for MLLMs? *J Imaging Inform Med* 2026 | 10.1007/s10278-026-02304-4 | PEER-REVIEWED | V2 | 18 MLLMs, 260 questions | Mean image contribution only 6.2 and 4.0 percentage points (text-only solvability) | VER |
| longitudinal_miccai_2026 | Al Ghallabi W, et al. How good are foundation models in longitudinal MRI disease progression reasoning? arXiv 2608.13309 (MICCAI 2026 early accept) | arxiv.org/abs/2608.13309 | PEER-REVIEWED (per arXiv comment) | V2 | 3,920 QA pairs, 890 patients, brain cohorts (INFERRED), 16 VLMs | "Systematic failure on change direction recognition and **volumetric quantification**" | QNT, INT |
| perfact_2026 | Sun J, et al. PerFact: perception-derived fact prompting for 3D brain MRI report generation. arXiv 2608.17926 | arxiv.org/abs/2608.17926 | PREPRINT | V2 | 3D multi-sequence brain MRI | Zero-shot medical/radiology VLMs transfer poorly; upstream segmentation "facts" drive report quality; backbone choice matters little | LNG, QNT |
| autorg_brain_jbhi_2026 | Lei J, et al. Interpretable brain MRI report generation anchored by lesion topography (AutoRG-Brain; RadGenome-Brain MRI). *IEEE JBHI* 2026;30(7):5935–50 | 10.1109/JBHI.2025.3646647 | PEER-REVIEWED | V2 | Grounded report generation | Improves junior radiologists' detection and reports (no numbers in abstract) | LOC, LNG |
| textlesion_2026 | Hamm B, et al. Do text-promptable models find the lesion they are told to? arXiv 2612.26666 | arxiv.org/abs/2612.26666 | PREPRINT | V2 | Brain MRI, breast MRI, abdominal CT; 4,389 patients | 7 text-promptable models found the named non-largest lesion in ≤12% of prompts. VoxTell 5% (brain), 8% (breast). LesionLink 57% / 86%. | LOC, VER |
| radimagenet_vqa | RadImageNet-VQA, arXiv 2512.17396 v2 | see §4 | PREPRINT | V1 | — | VLMs weak at fine-grained pathology; text-only near chance | LNG |

### 2D. Prostate MRI **report-text-only** studies (contrast class: the model never sees the image)

These are TXT only, so the capability shown is LNG/INT over the radiologist's words, not image reading. Most are already in `literature.csv`:
- firoozeh_2026
- lee_bjr_2025 (V2 this pass)
- akdal_dolek_2026 (V2)
- wen_frontiers_2026 (V2)
- zhang_acadrad_2026
- kadirli_2026
- qiu_pcd_qwen3_2026 (V2; inputs are clinical data + MRI **reports**)
- niu_isup_2026 (V2)
- dipalma_tomography_2025
- lee_va_nlp_2026

One addition:
- **shi_mmr_2025**: Shi MJ, et al. Performance of GPT-4 for automated prostate biopsy decision-making based on mpMRI. *Mil Med Res* 2025. 10.1186/s40779-025-00621-3. PEER-REVIEWED, V2. 2,299 patients, 3 centres; 20.8% of PI-RADS 3–4 patients could avoid biopsy. Input modality: **INFERRED TXT** (PI-RADS + reports; a search summary said "PI-RADS scores and descriptive MRI reports", V3; PMC page blocked by CAPTCHA).
- Prost-LM (other agent) is IMG+TXT, but the free-text clinical report is an **input**.

---

## 3. Evidence that general or medical VLMs can interpret prostate MRI images

**Bottom line: no study shows a general or medical VLM reading prostate MRI images reliably in a zero-shot setting.** Every zero-shot test found is at or near chance for image-only decisions. Useful performance appears only (a) after task-specific fine-tuning, used as a classifier or segmenter rather than as a language reader, or (b) when radiologist text or clinical variables are supplied.

**Zero-shot generalist or medical VLMs given prostate MRI images:**

1. **Wang Y, QIMS 2026** (peer-reviewed, V1). ChatGPT-5.2 Thinking received 9 radiologist-selected 2D JPG bpMRI slices per PI-RADS 3–4 lesion (n=158).
   - **Image only: AUC 0.568 (0.475–0.660)**; image + history 0.574.
   - The radiologist's structured description drove performance: D alone 0.738; I+H+D 0.817.
   - Images were not associated with correctness (OR 0.89, p=0.52).
2. **Cheng et al., Research Square 2026** (preprint, V2). 9 VLMs on 1,439 PI-CAI cases.
   - Mean AUROC of the top 4: 0.570 (single sequence) → 0.618 (all three sequences) → 0.682 (+ PSA and volume).
   - When images and clinical measures conflict, the models lean on the clinical measures.
3. **A4-MR Table 8** (preprint, V1). Zero-shot PI-RADS ≥4 from 60 prostate studies.
   - Balanced accuracy: Qwen2.5-VL-3B 50.0, Qwen2.5-VL-32B 48.8, MedGemma-1.5-4B (3D) 43.8, against a constant-answer baseline of 50.0.
   - Prostate volume was rarely answered (1–52 of 60), with MAE of 35–1,233 cc versus 11.1 cc for a non-LLM ellipsoid.
4. **EmbeddingProstate Table 1c** (preprint, V1). Released BiomedCLIP, MedSigLIP, RadCLIP and UniMed-CLIP give prostate image→report retrieval R@10 of 0.016–0.043 (≈ chance).

**Fine-tuned or adapted use on prostate MRI images:**
- **Image classification or encoding:**
  - MedGemma-4B-IT fine-tuned slice-wise, combined with a V-Net: external AUROC 0.900. Standalone MedGemma AUROC not in the abstract (Wang K, Acad Radiol 2026, V2).
  - BiomedCLIP fine-tuned with templated clinical text: MFM-Geom, ISBI 2026.
  - CLIP features: AUC 0.785 in the PSA grey zone (Zou, JIIM 2026, V2).
  - DINOv2 linear probe csPCa AUROC 0.66–0.74 (EmbeddingProstate Table 2).
- **Medical CLIP retrieval after fine-tuning:** R@10 up to ≈0.40, still below the prostate-specific EmbeddingProstate.
- **Segmentation (SAM family):** multiple peer-reviewed papers. Prostate gland Dice ≈0.89–0.93; lesion Dice ≈0.59–0.65 in the abstracts read.
- **Generation and verification:** "Policy optimized MedGemma" (npj Digit Med 2026, V1) reports PI-CAI lesion DSC 0.90–0.93 and a rationale audit with a 7.5% unsupported-assertion rate. **The segmentation numbers are implausibly high relative to the field (INFERRED) and need appraisal before use.**

**What has not been found:**
- Any study of Claude, Gemini or GPT-class models on **3D/DICOM** prostate MRI.
- Any zero-shot **lesion localisation, zonal anatomy or PI-RADS sub-score** evaluation from prostate images by a VLM.
- Any prostate MRI VQA dataset.
- Any MedSigLIP or MedGemma evaluation by Google on prostate MRI.

**MRI context outside prostate:** GPT-4V-class models identify modality and region well. They over-call abnormalities (Strotzer 2024) and get images-alone brain MRI diagnosis right only 1–2% of the time (Schramm 2025). Benchmarks can often be solved without the image (contamination-controlled benchmark; AuntMinnie audit).

---

## 4. Benchmarks containing MRI, and whether they contain prostate MRI

| Benchmark | Task family | MRI? | Prostate MRI? | Evidence / verification |
|---|---|---|---|---|
| **VQA-RAD** (Lau 2018, *Sci Data*) | VQA | Yes (MedPix; head, chest, abdomen) **(P / unverified this pass; Nature page 503)** | Not documented | Re-check |
| **SLAKE** (ISBI 2021, arXiv 2102.09542; CC BY-NC-SA 4.0) | VQA + masks/boxes | 181 MRIs of 642 images (V1) | **No.** "Pelvic cavity" images are 41 **CTs**; prostate never mentioned (V1 HTML). | Sources: MSD, ChestX-ray8, CHAOS |
| **PMC-VQA** (arXiv 2305.10415) | VQA | Incidental (PMC figures) | Not checked | Not verified |
| **OmniMedVQA** (CVPR 2024, arXiv 2402.09181) | VQA (modality, anatomy, disease…) | Yes. RadImageNet (CT/MRI) is a large part. | **Yes, minimally.** PI-CAI is one of 17 sources in the self-built "3D Modality" subset, used for **fine-grained modality/sequence recognition** questions (V1, PDF supplement text). Item count not extracted. | Tests sequence recognition only, not lesion reading |
| **GMAI-MMBench** (arXiv 2408.03361 v7; NeurIPS 2024 D&B per search, proceedings URL not opened) | VQA from 284 datasets | Yes | **Yes, small.** PI-CAI (T2W/MRI, 3D, Seg): 32 + 28; PROMISE 2009: 8; PROMISE 2012: 8; PROSTATEx-Seg-HiRes: 6; QIN-PROSTATE-Repeatability (T2W/DCE/ADC): 80 (V1, dataset table). Derived from **segmentation** datasets. | Results are reported only by task, department and granularity; no prostate breakdown (V1) |
| **RadImageNet-VQA** (arXiv 2512.17396 v2) | VQA (abnormality, anatomy, pathology) | Yes (CT/MRI, 8 regions) | **Yes, tiny.** "Prostate Lesion": 835 training samples (0.11%), **3 benchmark samples (0.30%)**, under the abdomen region (Table 5, Table 3; V1) | 12 models evaluated (incl. GPT-5, Gemini 2.5 Pro, MedGemma-4B, Lingshu, HuatuoGPT-Vision, LLaVA-Med); per-pathology results only in Fig. 11 (not readable) |
| **ProbMed** (arXiv 2405.20421; Findings ACL 2025 per project) | Hallucination probing (VER) | Yes (MedICaT + ChestX-ray14; 6,303 images, 57,132 QA) | **No.** Organs: abdomen, brain, chest, spine; prostate not mentioned (V1) | — |
| **CARES** (NeurIPS 2024 D&B) | Trustworthiness (VER) | Yes, via OmniMedVQA/RadImageNet rows (Table 8) (V1) | Not mentioned (V1). It may inherit OmniMedVQA's PI-CAI items (INFERRED, unverified). | — |
| **Med-HallMark, MedHEval** | Hallucination (VER) | Not checked this pass (P) | Not checked | — |
| **Contamination-controlled 3D oncology VQA** (Res Sq 2026) | VQA, VER (blank-image control) | Liver MRI, brain MRI | **No** | V2 |
| **Time-aware multi-view MRI benchmark** (MICCAI 2026) | Longitudinal VQA, QNT | Yes (brain cohorts, INFERRED) | No | V2 |
| **RadGenome-Brain MRI** (AutoRG-Brain) | Grounded report generation | Yes (brain) | No | V2 |
| **MR-RATE** (project record) | MRI report/retrieval | Brain (P) | No (P) | P |
| **Text-promptable named-lesion benchmark** (arXiv 2612.26666) | Referring segmentation (LOC, VER) | Brain, breast MRI | No | V2 |
| **A4-MR prostate report test** (proprietary, 60 studies) | Report generation (PI-RADS ≥4, volume) | Prostate | **Yes, but not public** | V1 |
| **PSMA PET/CT VLM** (arXiv 2609.15603) | Report generation, VQA, segmentation | No (PET/CT) | Prostate cancer, but **not MRI** | V2. Data and code release not stated. |

**Conclusion:**
- No public benchmark tests **prostate MRI** VQA, grounding, report generation or hallucination in any meaningful volume.
- The existing prostate items are a few segmentation-derived or sequence-recognition questions (GMAI-MMBench ≈162 items, INFERRED sum; OmniMedVQA PI-CAI modality items; RadImageNet-VQA 3 items).

---

## 5. Unverified or inaccessible records

| Record | Problem |
|---|---|
| Cheng et al. (Res Sq 2026) | Full text not read. The model list beyond "GPT-5.6-Sol" and the per-model AUROCs (0.695, 0.768, Lingshu 0.567) come from a **search snippet (V3)**. |
| Wang K, Acad Radiol 2026 | Abstract only. Standalone MedGemma AUROC and LoRA details unknown. |
| Policy-optimized MedGemma (npj DM 2026) | nature.com 503. PMC text read, but no data/code availability statement was found in it. PI-CAI lesion DSC 0.90 needs appraisal. |
| Shi MJ, Mil Med Res 2025 | PMC page blocked by reCAPTCHA. Input modality INFERRED as text. |
| Suh 2024 MRI subset numbers | V3 snippet. Prostate cases not identified. |
| OmniMedVQA | CVF supplement 403. PI-CAI item counts in Tables 8–9 not extracted from the arXiv PDF text. |
| GMAI-MMBench venue | NeurIPS 2024 D&B proceedings URL seen only in search results. |
| VQA-RAD | Nature Sci Data page 503. Composition from memory or project only. |
| PMC-VQA, Med-HallMark, MedHEval | Prostate content not checked. |
| SAT (arXiv 2312.17183) | Dataset list (prostate?) not checked. No journal-ref on arXiv. |
| A4-MR Dataset B size | HTML says ~1,000 prostate studies. The project record/snippet says 300. Resolve against the PDF. |
| EmbeddingProstate tables | Read via WebFetch extraction of the arXiv HTML (first 100k characters). Re-check the numbers against the PDF before citing. |
| Research Square (both) | Not peer-reviewed. |
| "Diagnostic accuracy … bilingual radiology questions" (PMC13754182) | Seen in search only (includes MRI and lesion localisation). Not verified. |
| DINOv3 on MRI | Only a cardiac T1 motion-correction paper (title only). |
| 17 PMIDs from S5 and 60 records from S3 | Not screened (tool limit or noisy query). Screening is incomplete. |

---

## 6. Gaps by capability tag (prostate MRI, general and medical models)

- **ANA (anatomy).**
  - Gland and zone segmentation by SAM-family models is well covered (Dice ≈0.89–0.93; Prostate158 CG 0.89, PZ 0.77).
  - General VLMs identify modality and region on generic MRI (Strotzer).
  - **No study tests a VLM's verbal understanding of prostate zonal anatomy** (e.g. "which zone is this lesion in?"). Benchmark coverage is limited to sequence recognition (OmniMedVQA) and segmentation-derived questions (GMAI-MMBench).
- **LOC (localisation / grounding).**
  - Text-guided prostate lesion segmentation exists (Align-then-Refine; KAMP-Net; BiomedParse v2 has prostate lesion targets, but no published numbers found).
  - Generic evidence shows text-promptable models fail to find the *named* lesion (≤12%; brain/breast MRI).
  - **No phrase-grounding or referring-expression evaluation on prostate MRI.**
- **QNT (quantitative).**
  - The only VLM test is A4-MR prostate volume. Zero-shot VLMs mostly refuse or hallucinate (MAE 35–1,233 cc). A non-LLM ellipsoid is best (11.1 cc).
  - The longitudinal MRI benchmark shows systematic failure on volumetric quantification (brain).
  - **Gap:** lesion size, ADC values and PSA density computed from images by VLMs are untested.
- **DET (detection / classification).**
  - Zero-shot VLMs: AUC 0.57–0.62 image-only (Wang QIMS; Cheng). Chance level on PI-RADS ≥4 (A4-MR).
  - Fine-tuned use as a classifier works (MedGemma slice classifier in an ensemble; BiomedCLIP/CLIP/DINOv2 encoders, AUROC ≈0.66–0.79 standalone where reported).
  - **Gap:** no head-to-head of MedSigLIP or MedGemma encoders against prostate-specific encoders on public PI-CAI splits with patient-level external validation.
- **INT (interpretation / clinical reasoning).**
  - Performance depends on text inputs: radiologist description OR 3.64 vs image OR 0.89 (Wang QIMS); clinical measures dominate in conflicts (Cheng); for brain MRI, description OR 68 (Schramm).
  - **Gap:** no evaluation of PI-RADS sub-score reasoning (T2W/DWI/DCE rules) from images.
- **LNG (VQA, reports, retrieval).**
  - Prostate image→report retrieval: medical CLIPs at chance zero-shot, R@10 ≤0.40 after fine-tuning (EmbeddingProstate).
  - Report generation: only A4-MR (weak, proprietary data).
  - **No public prostate MRI VQA or report-generation benchmark.**
- **VER (evidence verification).**
  - The only prostate instance is the rationale audit in Policy-optimized MedGemma (7.5% unsupported assertions; masking cited regions changes output more than masking random regions). Its rationales are an "auxiliary output".
  - Generic VER evidence is strong and negative:
    - Blank-image controls barely change accuracy.
    - Text-only solvability.
    - Over-calling of abnormalities.
    - Low artefact detection.
    - DSE filtering helps only by abstaining.
  - **Gap:** no statement–image support or hallucination benchmark for prostate MRI, and no blank-image or text-only control in any prostate VLM study except Wang QIMS's prompt ablation (INFERRED: the D-only arm acts as a partial control).

**Corrections and additions for the project files (do not apply without lead review):**
1. MedGemma/MedSigLIP paper is now **peer-reviewed**: *Nat Med* 32(10):3695–3704 (2026), DOI 10.1038/s41591-026-04626-w, PMID 42839104.
2. Add Cheng et al. 2026 (Res Sq), Wang K 2026 (Acad Radiol), Hu J 2026 (npj DM), Olmos ISBI 2026, Zou JIIM 2026, plus the three Radiology GPT-4V papers.
3. Expand the `wang_qims_2026` record with the image-only AUC of 0.568 and the model "ChatGPT-5.2 Thinking".
4. Add the EmbeddingProstate Table 1c zero-shot retrieval baselines for BiomedCLIP and MedSigLIP.
5. Resolve the A4-MR Dataset B size (≈1,000 vs 300).
