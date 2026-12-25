# R01 verified reference inventory (scoping stage, 2026-12-25)

**Status: EXPLORATORY.** This inventory comes from the scoping searches
described in [SEARCH_STRATEGY.md](SEARCH_STRATEGY.md). It is not the final
included-study list.

**How each record was checked.** Every record below was checked against a
primary source: a PubMed/PMC record, the arXiv PDF, the conference
proceedings or the publisher's abstract. Each record is marked with one of:

| Mark | Meaning |
|---|---|
| **FT** | Full text read |
| **FT-arXiv** | The arXiv full text was read because the journal version was not accessible |
| **AB** | Abstract or metadata only |

**Where the details are.** Full field-by-field records (training data, results
with table numbers, licences, limitations) are in:
- [evidence/R01_prostate_specific_findings.md](evidence/R01_prostate_specific_findings.md) §2
- [evidence/R01_general_medical_findings.md](evidence/R01_general_medical_findings.md) §2
- [evidence/R01_existing_reviews_and_methods.md](evidence/R01_existing_reviews_and_methods.md) §2 and §5

**Input type at inference:**

| Code | Meaning |
|---|---|
| IMG | The model reads MRI pixels |
| TXT | The model reads report text only and never sees the MRI |
| IMG+TXT | The model reads both |
| IMG (txt-train) | Text was used only during training; at inference the model reads images only |

Results are as reported by the authors unless stated otherwise.

## 1. Peer-reviewed journal articles

### 1a. Image-reading models (IMG, or IMG+TXT)

| Record | DOI / ID | Verif. | Input | What it adds |
|---|---|---|---|---|
| Saha 2024, PI-CAI, *Lancet Oncol* | 10.1016/S1470-2045(24)00220-1 | AB (FT in project inventory) | IMG | Detection anchor: AI AUROC 0.91; non-inferior to 62 readers |
| Saha 2026, SCARLET-1, *Radiology* | 10.1148/radiol.262081 | AB | IMG | Global external validation, AUC 0.84–0.89 |
| Twilt 2025, *JAMA Netw Open* | 10.1001/jamanetworkopen.2025.15672 | AB (results not extracted) | IMG + readers | AI-assisted reading, 61 readers |
| Wu 2025, ProAI, *Nat Commun* | 10.1038/s41467-025-66593-z | AB | IMG | Prospective deployment, AUC 0.92 |
| Bosma 2025, SCALE, *Comput Biol Med* | 10.1016/j.compbiomed.2025.111321 | AB | IMG (txt-train) | Report text used only to create labels |
| Zhang 2025, PCaSAM, *npj Digit Med* | 10.1038/s41746-025-01756-2 | AB | IMG | General segmentation foundation model adapted to prostate |
| Lee 2026, ProViCNet, *npj Digit Med* | 10.1038/s41746-026-02831-y | AB (npj) / FT-arXiv | IMG | Supervised detector on a DINOv2 backbone. **No language** |
| Lowry 2026, U-Found, *Cancer Imaging* | 10.1186/s40644-026-00988-z | AB | IMG | Self-supervised encoder; prognosis |
| Shao 2025, MRI-PTPCa, *Nat Cancer* | 10.1038/s43018-025-01041-x | AB (full text inaccessible) | IMG | MRI–pathology contrastive model, not MRI–language |
| Yang 2026, Decipher-MR, *npj Digit Med* | 10.1038/s41746-026-02596-4 | FT-arXiv (prostate parts) | IMG (txt-train) | General-MRI VLM with a small prostate task |
| Wang C 2026, Prost-LM, *npj Digit Med* | 10.1038/s41746-026-02670-x | FT | **IMG+TXT** | Takes radiology report text at inference |
| Yuan 2027, KAMP-Net, *Med Image Anal* | 10.1016/j.media.2026.104363 | AB | IMG + guideline prompts | Knowledge-text prompt tuning |
| Wang K 2026, *Acad Radiol* | 10.1016/j.acra.2026.06.029 | AB | IMG | Fine-tuned MedGemma used as a slice classifier |
| Hu 2026, Policy-optimized MedGemma, *npj Digit Med* | 10.1038/s41746-026-03009-2 | FT (key passages) | IMG | Rationale decoder with a factuality reward. **Lesion Dice 0.90 needs appraisal** |
| Wang Y 2026, *Quant Imaging Med Surg* | 10.21037/qims-2026-1778 | FT | IMG+TXT ablation | Images did not improve a frontier model's correctness (OR 0.89, p=0.52) |
| Zou 2026, *J Imaging Inform Med* | 10.1007/s10278-026-02490-1 | AB | IMG | CLIP image features used for risk |
| Grabke 2026, CCELLA, *IEEE TBME* | 10.1109/TBME.2025.3648426 | FT (project inventory) | TXT→IMG | Text-to-image generation, not image interpretation |
| Commercial devices (Pakpoor 2026 scoping review; Sunoqrot 2026; Guenzel 2026; Higaki 2026; Bayraktaroglu 2026) | see evidence file §2A | AB | IMG | Regulatory-grade anchors |

### 1b. Report-only language models (TXT): these never see the MRI

All entries below are verified at abstract level (AB).

- **Firoozeh 2026**, *Radiol Imaging Cancer*. doi 10.1148/rycan.250119.
- **Kadirli 2026**, *Eur J Radiol*. doi 10.1016/j.ejrad.2026.112838.
- **Lee KL 2025**, *Br J Radiol*. doi 10.1093/bjr/tqae236.
- **Akdal Dolek 2026**, *BMC Urol*. doi 10.1186/s12894-025-02038-5.
- **Wen 2026**, *Front Oncol*. doi 10.3389/fonc.2026.1743096.
- **Zhang S 2026**, *Acad Radiol*. doi 10.1016/j.acra.2025.12.020.
- **Niu 2026**, *Abdom Radiol*. doi 10.1007/s00261-026-05492-3.
- **Qiu 2026**, *Zhonghua Wai Ke Za Zhi*. doi 10.3760/cma.j.cn112139-20250814-00402.
- **Shi 2025**, *Mil Med Res*. doi 10.1186/s40779-025-00621-3. The title says "based on mpMRI", but the model received **report text only**.
- **Di Palma 2025**, *Tomography*. doi 10.3390/tomography11060069.
- **Odisho 2026**, *JCO CCI*. doi 10.1200/CCI-24-00334.
- **Dykstra 2026**, *JCO CCI*. doi 10.1200/CCI-25-00314.
- **Aksglæde 2026**, *BJU Int*. doi 10.1111/bju.70558.

### 1c. Benchmarks and general-MRI context (peer-reviewed)

Full details are in the general-medical evidence file, §2C and §4.
- **SLAKE** (ISBI 2021): contains **no** prostate MRI.
- **OmniMedVQA** (CVPR 2024): PI-CAI is used for sequence-recognition questions only.
- **CARES** (NeurIPS 2024 D&B).
- **MedGemma / MedSigLIP**, *Nat Med* 2026;32:3695, doi 10.1038/s41591-026-04626-w.
  - This is now peer-reviewed.
  - Our `docs/evidence/models.csv` still lists it as a preprint. **A correction is pending.**

## 2. Peer-reviewed conference papers

| Record | ID | Verif. | Input | What it adds |
|---|---|---|---|---|
| Ma 2025, "Why is there a tumor?", ICML 2025 (PMLR 267) | ma25k | FT | IMG (rationales retrieved from a concept pool) | Strongest prostate phrase-to-region grounding; OpenAI o1 scored below random on images |
| Zhang T 2024, PICG, MICCAI 2024 | arXiv:2405.08786 | FT-arXiv | IMG (LLM used at training time only) | PI-RADS accuracy below 40% |
| Sun 2026, Align-then-Refine, IEEE EMBC 2026 | 10.1109/EMBC60369.2026.11836744 | FT-arXiv | IMG + one fixed prompt | "Text-guided" here means one constant prompt |
| Olmos 2026, MFM-Geom, ISBI 2026 (acceptance not independently confirmed) | arXiv:2602.00214 | FT-arXiv | IMG + templated text | The "reports" are templates built from tabular data |
| GMAI-MMBench (NeurIPS 2024 D&B per search results) | arXiv:2408.03361 | FT-arXiv | Benchmark | About 160 prostate items, all derived from segmentation datasets (our sum) |

## 3. Preprints (not peer-reviewed)

| Record | ID | Verif. | Input | What it adds |
|---|---|---|---|---|
| ProFound (Wang Y 2026) | arXiv:2603.03961 | FT | IMG | Self-supervised MAE model with 11 tasks, including volume (QNT). PI-RADS agreement QWK 0.285 |
| EmbeddingProstate (Liu Z 2026) | arXiv:2611.35785 | FT (HTML extraction; re-check numbers against the PDF) | IMG (txt-train); retrieval | The only prostate image→report retrieval model, R@10 about 0.40. Released medical CLIPs are near chance |
| A4-MR (Dsouza 2026) | arXiv:2610.13056 | FT (prostate parts) | IMG→TXT (structured) | Zero-shot VLMs at or below chance on the PI-RADS ≥4 field. **The prostate dataset size conflicts (about 1,000 vs 300)** |
| Khoramfar 2026 | arXiv:2611.36166 | FT (prostate parts) | IMG | Open VLMs reach 46.6–57.2% balanced accuracy on PI-CAI |
| LSDT (Li L 2026) | arXiv:2607.22703 | FT (baseline parts) | IMG | Frontier multimodal LLMs reach 0.30–0.38 accuracy on a 4-class task |
| Park 2026 | arXiv:2611.04155 | FT (first pages) | IMG | PI-RADS predicted from pixels, QWK 0.511 |
| Khan 2025 | arXiv:2505.17971 | FT-arXiv (abstract) | IMG | Anatomy-guided explainability; in-silico reader trial |
| Triad | arXiv:2502.14064 | FT-arXiv (prostate parts) | IMG | General-MRI foundation model; the prostate test is segmentation only |
| OmniMRI | arXiv:2508.17524 | FT-arXiv (prostate parts) | IMG+TXT | Prostate results are qualitative only |
| Cheng 2026 (Research Square) | — | **Abstract and search snippet only** | IMG | 9 VLMs on PI-CAI, mean AUROC 0.57–0.68. **Do not cite numbers until the full text is read** |
| RadImageNet-VQA | arXiv:2512.17396 | FT-arXiv | Benchmark | 3 prostate benchmark items |
| Lee VA NLP 2026 (medRxiv; project record) | — | Not re-checked | TXT | — |

## 4. Inaccessible full texts and records not fully verified

These must be read in full before they are charted:
- **MRI-PTPCa** (*Nat Cancer* 2025): full text inaccessible.
- **SCARLET-1** (*Radiology* 2026): the abstract was truncated.
- **KAMP-Net** (*MedIA* 2027): abstract only.
- **Wang K** (*Acad Radiol* 2026): abstract only.
- **PCaSAM, ProAI, U-Found, Twilt:** PMC versions exist but were not read.
- **ProViCNet:** the npj version was not read (HTTP 503); the arXiv version was used instead.
- **Decipher-MR:** the npj version was not read.
- **Triad:** journal status not re-verified.
- **PICG:** MICCAI listing seen only in search results.
- **Cheng 2026 (Research Square):** per-model numbers come from a search snippet.
- **Hu 2026:** no data or code statement found; the segmentation result needs appraisal.
- **Belue & Turkbey 2022**, "Tasks for AI in prostate MRI" (PMC9339059).
  - **Full text read (2026-12-25).** A CNN-era narrative review of AI tasks; it scores sampled papers with CLAIM. Nothing on language, grounding or verification. A precursor for the lower rungs of our capability ladder only.
- **Reviews rated medium overlap but read as abstract only:** Fujiwara 2026 and Cavallo 2026 (see [EXISTING_REVIEW_COMPARISON.md](EXISTING_REVIEW_COMPARISON.md)).
- **Seen only by title or snippet** (not charted):
  - Z-SSMNet; Jain 2026; Liu X 2026; KOAL; TRACE-PCa;
  - causal-adversarial probing; decoupled contrastive learning; Yuan 2025 (WJMH); Wang MK 2026 (J Urol).

The full list, with the reason for each item, is in
[evidence/R01_prostate_specific_findings.md](evidence/R01_prostate_specific_findings.md)
§4 and
[evidence/R01_general_medical_findings.md](evidence/R01_general_medical_findings.md)
§5.

## 5. Excluded as adjacent (not prostate MRI)

These are kept for discussion only:
- **PSMA PET/CT VLM** (arXiv 2609.15603);
- **Pouromidi 2026**, *J Nucl Med* (PSMA PET/CT);
- **prostate pathology report-generation VLMs** (arXiv 2608.23143, 2607.19624);
- **ProstNFound** (micro-ultrasound).

## 6. Counts at this scoping stage (approximate; not a PRISMA flow)

| Group | Approximate count |
|---|---|
| Image-reading prostate foundation model, VLM or multimodal LLM records (peer-reviewed + conference + preprint) | ~25 |
| Report-only (TXT) prostate LLM records | ≥14 |
| Benchmarks with any prostate MRI content | 4 (all with very few prostate items, or derived from segmentation datasets) |

These counts will change after the formal search and dual screening.

## Added after the full-text check (2026-12-25)

- **MRMS 2026 narrative review**, *Magn Reson Med Sci*, doi:10.2463/mrms.rev.2025-0209 (PMC13539121). FT. A non-systematic review of AI in prostate MRI; it does not mention foundation models, language models or VLMs. Low overlap.
- **Tordjman 2026**, *Cell Rep Med* (FT): its PRISMA review includes only 3 prostate studies and excludes arXiv preprints with fewer than 5 citations. R01's prostate depth and 2026 preprints remain the differentiators.
- Fujiwara 2026 and Cavallo 2026 are still **abstract only** (publisher blocked). Novelty statements that depend on them stay qualified.

See the central [novelty verification matrix](../../NOVELTY_VERIFICATION_MATRIX.md).
