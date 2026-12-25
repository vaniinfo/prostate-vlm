# R05 evidence matrix (scoping stage, 2026-12-25)

**Status: EXPLORATORY.**
- These tables map published methods onto the draft prostate
  [ERROR_TAXONOMY.md](ERROR_TAXONOMY.md).
- Every "adaptability" rating and every mapping to prostate MRI is **our
  inference**, not a published result.
- Sources: [LITERATURE_INVENTORY.md](LITERATURE_INVENTORY.md) and the
  [evidence file](evidence/R05_reporting_findings.md) §3.

## 1. Which error types each method targets

**Error codes** (see [ERROR_TAXONOMY.md](ERROR_TAXONOMY.md)):

| Code | Error |
|---|---|
| A1 | Existence |
| A2 | Laterality |
| A3 | Zone |
| A4 | Sector or level |
| A5 | Size |
| A6 | Signal |
| A7 | Per-sequence score |
| A8 | Category logic |
| A9 | EPE / SV / NVB |
| A10 | Volume / PSAD |
| A11 | Uncertainty |
| R1 | Unsupported finding |
| R2 | Missing finding |
| R3 | Missing required element |
| R4 | Contradiction |
| R5 | Comparison |

**Cell marks:**

| Mark | Meaning |
|---|---|
| ● | Targeted by the method's design (per its source) |
| ◐ | Only indirectly |
| (blank) | Not targeted |

| Method (status) | Image-grounded? | A1 | A2 | A3/A4 | A5/A10 | A6/A7 | A8 | A11 | R1 | R2 | R3 | R4 | R5 | Radiologist-validated? | Prostate adaptability (our view) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BLEU / ROUGE / BERTScore | No | | | | | | | | | | | | | Weak | Low |
| F1-CheXbert style field F1 (CONF) | No | ● | | | | | | ◐ | ◐ | ◐ | | | | Labeler only | Medium, if rebuilt on PI-RADS fields |
| RadGraph F1 / RadCliQ (PR) | No | ● | ◐ | ◐ | | | | | ◐ | ◐ | | | | τ 0.57–0.61 (chest X-ray) | Medium (needs a prostate schema) |
| **GREEN** (CONF) | No | ● | ◐ | ● | | ◐ | | | ● | ● | | | ● | τ 0.63, chest X-ray only | Medium–high. No separate laterality, size or per-sequence category |
| **RadFact** (PP) | Text + box | ● | ◐ | ● | | | | | ● | ● | | | | Metric not validated | High in structure (sentence + region) |
| **RadMatch** (PP) | No | ● | ● | ● | ● | ◐ | | | ● | ● | | | | Reaches inter-expert agreement (CT) | High (10-attribute matching; image-blind baseline) |
| HeadCT-ONE (PP) | No | ● | ◐ | ● | | | | | ● | ● | | | | Yes (head CT) | Medium (a PI-RADS lexicon could serve as the ontology) |
| CERA-Bench (PP benchmark) | No | ● | ● | ● | | | | | ● | ● | | | | 489 adjudicated errors | High as a design template |
| Error injection (ReXErr; Salam; Sun) | No | ● | ● | | ● | | | | ● | ● | | ● | ● | Categories built with radiologists | High as a synthetic test set |
| FactCheXcker (CONF) | Yes (measurement) | | | | ● | | | | | | | | | Not stated | High concept for size, volume, PSAD |
| **Phrase-grounded fact-checking** (CONF) | **Yes** | ● | ● | ● | | | | | ● | | | | | Ground-truth concordance, not readers | High concept: swap laterality, zone or sector |
| **EviGround-CT** (PP) | **Yes, 3D** | ● | ● | ● | | | | | ● | | | | | Existing annotations | High: closest 3D method |
| AutoRG-Brain (PP) | Yes (pixel) | ● | ● | ● | ◐ | | | | ◐ | ◐ | | | | Workflow study | High: closest MRI analogue |
| ReXTrust (CONF workshop) | Model internals | ● | | | | | | ◐ | ● | | | | | AUROC vs labels | Low–medium (needs white-box access) |
| ProbMed / Med-HallMark (VQA) | Yes | ● | ● | ◐ | | ◐ | | | ● | | | | | Benchmarks | Medium (probes could be built from PI-RADS fields) |
| Semantic-entropy filtering (PR) | Black box | | | | | | | ● | ◐ | | | | | Accuracy gain from abstaining | Medium. **The only uncertainty method found** |
| Rule or LLM completeness checks (Zhang D 2023; Ventimiglia 2026) | No | | | | | | ◐ | | | | ● | ◐ | | Manual review | High for R3, text only |
| PI-RADS rule checker | No | | | | | | ● | | | | | ● | | — | **Not found in the literature.** Proposed: a text-only check of A8 |

## 2. Prostate evidence by input type and error type

| Error type | TXT studies (never see the image) | IMG studies | Gap |
|---|---|---|---|
| A2 Laterality | Named only in the Cavallo perspective | None | **No measurement at all** |
| A3 Zone | Kadirli: transition zone κ 0.08; Zhang S: TZ weakest | None | Not measured for image models |
| A4 Sector | Odisho: location at the base 87.7% | None. Expert sector accuracy only 55% (Walter-Rittel) | Truth itself is noisy |
| A5/A10 Size, volume | Extraction of stated values ≈ 99% | A4-MR volume MAE 16.7 cc (vs 21.8 cc constant) | No size check of generated text |
| A6/A7 Signal, sequence score | Kadirli: wrong DWI subscore most common | None | No automated truth source |
| A8 Category logic | PI-RADS inference studies (indirect) | PICG, ProFound, Park: PI-RADS from pixels (QWK 0.29–0.51) | No rule-consistency checker |
| A11 Uncertainty | None | None | **Nothing found**, for generated or human reports |
| R1 Unsupported finding | "PI-RADS 6" (Lee KL) | Hu 2026: 7.5% unsupported assertions; zero-shot VLMs near chance | No image-blind baseline in prostate work |
| R2/R3 Omission, missing elements | Zhang D; Ventimiglia | None | — |
| R5 Comparison | None | None | PRECISE comparisons untested |

## 3. Main messages (exploratory)

1. **Extracting stated facts from text is mostly solved; inference and
   location are not.** This applies to text-only models.
2. **No image-grounded verification of prostate MRI report statements exists.**
   - The closest published methods are from other organs:
     - EviGround-CT and AutoRG-Brain for 3D and MRI grounding;
     - RadMatch for attribute-level matching;
     - phrase-grounded fact-checking for perturbation tests.
   - All need prostate-specific evidence sources (lesion masks, zone and
     sector maps) and radiologist validation.
3. **Evaluation metrics are not validated outside chest X-ray and CT.**
   - The best metric reaches τ = 0.58 on chest CT.
   - None has been tested on prostate MRI.
4. **Reference standards differ by statement type** (see
   [LITERATURE_INVENTORY.md](LITERATURE_INVENTORY.md) §6).
   - PI-RADS categories can be checked only against reader consensus.
   - Cancer presence is checked against histopathology.
   - Location truth is noisy.
