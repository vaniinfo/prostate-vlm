# R01. Foundation models and vision-language models in prostate MRI (review)

**Status:** Proposed (not approved). Initialized 2026-12-25 with scoping-stage
literature work (exploratory). No manuscript has been written and no novelty is claimed. See the
[research portfolio](../../../RESEARCH_PORTFOLIO.md).

## Research question

What foundation models and VLMs exist for prostate MRI, what clinical tasks have they been tested on, how strong is the evidence, and what are the main limitations (training-data disclosure, overlap with public test sets, evaluation design)?

## Progress so far

- Phase 1 literature and model survey: 89 references ([REFERENCES.md](../../../REFERENCES.md)), 47 model records ([MODEL_COMPARISON.md](../../../MODEL_COMPARISON.md), [`evidence/models.csv`](../../../evidence/models.csv)).
- Training-data overlap reviews: [ENCODER_VLM_BENCHMARK_PREPARATION.md](../../../ENCODER_VLM_BENCHMARK_PREPARATION.md) §2 ("insufficient disclosure" vs "confirmed absent"), [PROVICNET_PROVENANCE_EVIDENCE.md](../../../PROVICNET_PROVENANCE_EVIDENCE.md).

## Initialization package (2026-12-25, for review)

| File | Content |
|---|---|
| [SEARCH_STRATEGY.md](SEARCH_STRATEGY.md) | Proposed method (JBI scoping review, PRISMA-ScR, PRISMA-S, OSF), PCC question, eligibility, sources, limitations |
| [REFERENCE_INVENTORY.md](REFERENCE_INVENTORY.md) | Verified records split by status: peer-reviewed, conference, preprint, inaccessible |
| [CAPABILITY_TAXONOMY.md](CAPABILITY_TAXONOMY.md) | Draft coding scheme: input type × capability |
| [EVIDENCE_MATRIX.md](EVIDENCE_MATRIX.md) | First-pass coding, zero-shot evidence, gap map |
| [EXISTING_REVIEW_COMPARISON.md](EXISTING_REVIEW_COMPARISON.md) | Overlap with existing reviews |
| [NOVELTY_ASSESSMENT.md](NOVELTY_ASSESSMENT.md) | What was found; conditions before any claim; options A–C |
| [MANUSCRIPT_OUTLINE.md](MANUSCRIPT_OUTLINE.md) | Candidate skeleton only |
| [PROPOSED_FIGURES.md](PROPOSED_FIGURES.md) | Seven proposed original figures |
| [evidence/](evidence/) | Full search logs and per-record notes from the three literature passes |

**Main exploratory findings:**
- No prostate-specific review of foundation models and VLMs was found. The closest is Tordjman 2026 (MRI in all organs, 3 prostate studies).
- General and medical VLMs were at or near chance on prostate MRI images without task-specific training, in every test found. Performance rose when radiologist text or clinical numbers were added.
- No prostate MRI VQA benchmark, no public paired image–report dataset, and no claim-level verification study were found.

## Dependencies

Literature update (2025–2026); choice of review type (narrative vs systematic/scoping, PRISMA); clinical co-author.

## Approval required

The lead's choice of the first review topic; a radiologist's input on clinical framing.
