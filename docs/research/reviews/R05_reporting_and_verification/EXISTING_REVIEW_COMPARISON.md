# R05 comparison with existing reviews (scoping stage, 2026-12-25)

**Status: EXPLORATORY. This file makes no novelty claim.**
- **Every overlap rating below is based on the abstract only.**
- Full table: [evidence file](evidence/R05_reporting_findings.md) §2F.

| Review | Type | Overlap | Reason |
|---|---|---|---|
| **Cavallo et al. 2026**, *Abdom Radiol*. doi:10.1007/s00261-026-05719-3 | Perspective | **HIGH** | Same organ and task. Names laterality, sector, size, negation and overconfidence errors, and proposes "no new facts", provenance and sign-off. But it is opinion, not evidence synthesis. It centres on text and does not cover image-grounded verification or evaluation metrics. **R05 must cite it and position itself against it** |
| Sacoransky 2024, *Curr Probl Diagn Radiol* | Systematic review (8 studies, to May 2024) | Medium | LLMs in structured reporting, all modalities. Written before most prostate studies |
| Reichenpfader 2024, *npj Digit Med* | Scoping review (34 studies, to Aug 2023) | Medium | LLM information extraction only; now out of date |
| Lee RC 2026, *JACR* | Scoping review (69 articles) | Medium | Text uses of LLMs; not prostate; no image grounding |
| Sadanandan 2026, *JMIR AI* | Scoping review plus checklist | Medium | Whether medical VLM outputs depend on visual evidence; not prostate; not about reports |
| Liang 2026 (arXiv 2612.35529) | Survey of 142 papers | Medium | 3D CT report generation and evaluation; no prostate MRI |
| Wang X 2024 (arXiv 2405.12833) | Survey | Medium | Report generation, mostly chest X-ray |
| Patwardhan 2026; Nam 2025; Suh 2026; Chow 2026; Bluethgen 2026; Konzmann 2026; Gebbia 2026; Fujiwara 2026; Belue 2023; Chen 2026 | Various | Low to low–medium | Readability, broad multimodal LLMs, agentic AI, tumour boards, fusion models, reporting quality |
| Martín-Noguerol 2026 (hallucinations in radiology LLMs; from R01's search) | Narrative | Low–medium | Hallucination in general |

## Element-by-element comparison

| R05 element | Covered by an existing review? |
|---|---|
| Text-only LLM work on prostate MRI reports (extraction, PI-RADS) | **No dedicated review.** General radiology-LLM scoping reviews cover the method class |
| Image-based prostate MRI VLMs for reports | No |
| Report-evaluation metrics and their transfer to prostate MRI | No. General surveys are dominated by chest X-ray |
| Grounding and claim-level verification adapted to prostate MRI | No (Cavallo: concept only, text only) |
| Different reference standards for different statement types | Not found |
| Uncertainty or hedging language in reports | Not found anywhere |

**Assessment.**
- Within the databases searched, no review combines all three of:
  - text-only prostate report NLP;
  - image-based prostate VLMs;
  - adaptation of grounded or claim-level verification from other modalities.
- The main risk is Cavallo 2026, which shares the organ and the error
  vocabulary.
- Before any claim:
  - read Cavallo 2026 in full;
  - search Embase, Scopus, IEEE and the ACL Anthology.
