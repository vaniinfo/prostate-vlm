# R05. Structured reporting and verification of AI-generated findings (review)

**Status:** Proposed (not approved). Initialized 2026-12-25 with scoping-stage
work (exploratory). No manuscript has been written. **No validated prostate MRI
verification framework exists in this repository.** The team's separate chest X-ray
verification project is conceptual inspiration only; it is not part of this
repository and is not cited as evidence. See the
[research portfolio](../../../RESEARCH_PORTFOLIO.md).

## Research question

How are prostate MRI reports structured (PI-RADS v2.1), and how can AI-generated text be checked against image evidence and the report standard?

## Progress so far

- Annotation-text analysis showing that public data mostly lacks authentic reports ([ANNOTATION_TEXT_ANALYSIS.md](../../../ANNOTATION_TEXT_ANALYSIS.md), [PAIRED_DATA_ASSESSMENT.md](../../../PAIRED_DATA_ASSESSMENT.md)).

## Initialization package (2026-12-25, for review)

| File | Content |
|---|---|
| [LITERATURE_INVENTORY.md](LITERATURE_INVENTORY.md) | Text-only (24) and image-based (13) prostate records kept separate; evaluation metrics; grounding; structured reporting; reference standards |
| [EVIDENCE_MATRIX.md](EVIDENCE_MATRIX.md) | Method × error type; prostate evidence by input and error type |
| [EXISTING_REVIEW_COMPARISON.md](EXISTING_REVIEW_COMPARISON.md) | Main overlap: Cavallo 2026 (perspective) |
| [ERROR_TAXONOMY.md](ERROR_TAXONOMY.md) | Draft attribute and report-level error codes (our proposal) |
| [CANDIDATE_VERIFICATION_FRAMEWORK.md](CANDIDATE_VERIFICATION_FRAMEWORK.md) | Proposed pipeline; published analogues; not implemented or validated |
| [CLINICAL_QUESTIONS.md](CLINICAL_QUESTIONS.md) | Questions for radiologists and urologists |
| [MANUSCRIPT_OUTLINE.md](MANUSCRIPT_OUTLINE.md) | Candidate skeleton only |
| [evidence/](evidence/) | Search log and full extraction |

## Dependencies

Full text of Cavallo 2026; Embase/IEEE/ACL searches; the approved framework documentation for S03 (to be provided by the team).

## Approval required

The lead's choice of review topic.
