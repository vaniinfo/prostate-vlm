# S03 literature evidence (exploratory, 2026-12-25)

**Status:** exploratory summary. It is not a systematic review and makes no
novelty claim.
- It reuses verified records from the R05, R04 and S02 searches.
- Verification levels and statuses are as recorded in those files.

**Status codes:**
- **PR:** peer-reviewed;
- **CONF:** conference;
- **PP:** preprint;
- **P:** not verified in this pass (listed as a lead to check).

**Main sources:**
- [R05 literature inventory](../../reviews/R05_reporting_and_verification/LITERATURE_INVENTORY.md)
  and [evidence matrix](../../reviews/R05_reporting_and_verification/EVIDENCE_MATRIX.md);
- [R04 quantitative findings](../../reviews/R04_quantitative_imaging/evidence/R04_quantitative_findings.md);
- [S02 literature review](../S02_visual_understanding/LITERATURE_REVIEW.md).

**Conceptual inspiration (not evidence).**
- The team's separate, unpublished chest X-ray verification project
  contributes these design principles:
  - claim-level verification;
  - claim-blinded, independent evidence collection;
  - anatomical grounding;
  - assessment by more than one model;
  - confidence and uncertainty;
  - four verdict labels;
  - radiologist evaluation.
- It is not cited as evidence, and none of its results are reproduced here.
- **Its approved documentation has not yet been provided to this repository.**
  When it is, the S03 architecture will be compared with it and the
  differences recorded.

## 1. Verification and factuality methods (other organs)

| Method | Status | Image-grounded? | What it contributes to S03 |
|---|---|---|---|
| RadFact (MAIRA-2) | PP | Text + boxes | Sentence-level entailment with spatial grounding. **The metric is not validated against radiologists.** |
| GREEN | CONF | No | Error-type counts; τ 0.63 with radiologists on chest X-ray only |
| RadMatch | PP | No | Matching on 10 attributes; reaches inter-expert agreement on CT. **An image-blind "normal template" beats many CT generators**, so an image-blind baseline is required. |
| FactCheXcker | CONF (CVPR 2025) | Yes (measurement modules) | Re-measures values instead of trusting the generator. The model for S03 size and volume claims. |
| Phrase-grounded fact-checking | CONF (MICCAI 2025) | Yes | Checks finding–location pairs; trained on synthetic perturbations. The model for laterality and zone perturbation tests. |
| EviGround-CT | PP | Yes, 3D | Sentence-to-volume grounding; "unsupported positive finding rate". The closest 3D analogue. |
| AutoRG-Brain | PR (*IEEE JBHI* 2026) | Yes (pixel) | Segmentation-anchored brain MRI reports. The closest MRI analogue. |
| ReXErr; Salam; Sun (error injection) | PP / PR | No | Error categories built with radiologists; synthetic error sets |
| CERA-Bench | PP | No | 489 adjudicated errors: a template for an evaluation set |
| ReXTrust | CONF workshop | Model internals | Uses the generator's own internals. **This is circular by S03's rules** (§4 below); listed as a contrast. |

**Gap** (R05 evidence matrix §3): no image-grounded verification of prostate
MRI report statements was found.

## 2. Prostate-specific evidence that sets the limits

| Topic | Evidence | Status | Consequence for S03 |
|---|---|---|---|
| Location truth is noisy | Radiologists named the correct sector in 55% of reads (71% with a sector map; algorithm 80%). Walter-Rittel 2025, *Eur J Radiol* | PR | Sector claims get a tolerance (neighbouring sectors) or "uncertain". Side and zone are the primary location claims. |
| PI-RADS agreement between readers | κ about 0.61–0.65 ([R04 measurement taxonomy](../../reviews/R04_quantitative_imaging/MEASUREMENT_TAXONOMY.md)) | PR | A category claim can be judged only against reader consensus. Not automatically "refuted" in v1. |
| Gland volume reproducibility | Ellipsoid inter-reader ICC 0.985–0.990. The ellipsoid overestimates when the TZ or median lobe is enlarged (e.g. 55.4 vs 51.0 mL; Colvin 2021). AI segmentation ≈ manual (Lee 2020). | PR | Volume can be verified with a tolerance band set by radiologists. The method behind the claim (ellipsoid or segmentation) must be stated. |
| Lesion size reproducibility | Inter-reader ICC 0.84 for ADC size; agreement with histology only fair (Diaz de Leon 2018) | PR | Size is verified against the image (not pathology), with a wide tolerance |
| ADC reproducibility | Whole-prostate wCV 0.033; focal lesion wCV 0.074–0.148 (ACRIN 6701; Boss 2022) | PR | Region ADC is usable as evidence for "low ADC" claims, but not with sharp cut-offs |
| AI zonal segmentation | Dice TZ 0.87, PZ 0.74, about the same as between radiologists (Kuanar 2024, in R04) | PR | Zone assignment from AI masks is usable but imperfect, especially at PZ/TZ borders |
| Generated prostate rationales | 7.5% unsupported statements in a 40-rationale audit (Hu, *npj Digit Med* 2026) | PR | The only prostate statement-level audit found |
| Zero-shot VLMs on prostate MRI | Near chance for image-only decisions (Wang QIMS 2026; A4-MR; Cheng 2026) | PR / PP | VLMs cannot be a decisive evidence source in v1 |

## 3. Evidence about error mechanisms named in the S03 request

| Mechanism | Evidence | Status |
|---|---|---|
| Mismatched sequences | Size must be measured on ADC (PZ) or T2W (TZ) under PI-RADS v2.1 ([clinical workflow](../../../PROSTATE_MRI_CLINICAL_WORKFLOW.md)). No study of AI-generated sequence mislabels was found. | Guideline; gap |
| Spatial misalignment | DWI distortion and T2W–DWI misregistration are known quality problems (PI-QUAL; R04). No study of their effect on verification was found. | Gap; S05 reviews this |
| Missed lesions (omission) | AI csPCa detectors miss and over-call lesions. Omission is a report-level error (R2) and needs whole-exam evidence, not claim-level checking. | — |
| Unsupported measurements | FactCheXcker (chest X-ray); A4-MR: zero-shot VLM volume error 35–1,233 cc vs 11.1 cc for a non-LLM ellipsoid | CONF; PP |
| Overconfident statements | No published category for uncertainty language in prostate reports (R05 error taxonomy, v0.2). Medical VLMs follow misleading text and rarely flag conflicts (Buckley 2026 *Nat Commun*; EchoBench; Eldagla 2026). | Gap; PR / PP |
| Lesion "seen" after removal | VLMs reported erased lesions in 41–62% of edited images (Gurram 2026, PP). Evidence from the generator's own vision is not independent. | PP |

## 4. Why self-verification is excluded (circularity)

**General findings:**
- Medical VLMs follow text over the image and seldom flag conflicts (S02
  literature review §3b).
- Image effects in medical VQA are small (S02 literature review §3a).

**Leads for the general LLM literature**, cited from memory and to be
verified before use:
- Language models often cannot correct their own reasoning without external
  feedback (Huang J et al., ICLR 2024, arXiv 2310.01798) (P).
- LLM judges prefer their own generations (Panickssery et al., arXiv
  2404.13076) (P).

**Consequence:**
- The generator, its weights, its internal states and its confidence are
  never used as evidence.
- Section 5 of [PROPOSED_ARCHITECTURE.md](PROPOSED_ARCHITECTURE.md) sets the
  independence rules.

## 5. Not verified

- Full texts of RadFact, EviGround-CT, phrase-grounded fact-checking and
  FactCheXcker were not re-read for S03. Their descriptions come from R05.
- The two LLM self-correction and self-preference leads (§4) are unverified.
- Read the full texts before any manuscript.
