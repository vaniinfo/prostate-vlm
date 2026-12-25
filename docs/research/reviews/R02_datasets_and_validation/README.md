# R02. Public prostate MRI datasets and validation practice (review)

**Status:** Proposed (not approved). Initialized 2026-12-25 with scoping-stage
work (exploratory). No manuscript has been written and no novelty is claimed. No
datasets were downloaded and no patient-level data were inspected. See the
[research portfolio](../../../RESEARCH_PORTFOLIO.md).

## Research question

Which public prostate MRI datasets exist, how do their reference standards, populations and overlaps differ, and how often are AI results validated on truly independent data?

## Progress so far

- Dataset survey and and the central [DATASET_REGISTRY.md](../../../DATASET_REGISTRY.md).
- Our own external validation as a worked example ([checkpoint 5 report](../../../checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md)).

## Initialization package (2026-12-25, for review)

| File | Content | Source type |
|---|---|---|
| [LITERATURE_INVENTORY.md](LITERATURE_INVENTORY.md) | Anchor review (Sunoqrot 2022), other surveys, reference standards, leakage, generalizability, reports, documentation standards | Published literature |
| [EXISTING_REVIEW_COMPARISON.md](EXISTING_REVIEW_COMPARISON.md) | Changes since 2022; element-by-element comparison | Literature + registry |
| [DATASET_TAXONOMY.md](DATASET_TAXONOMY.md) | Counting rule (collections are not cohorts), purpose and text-availability classes, model exposure | Registry |
| [REFERENCE_STANDARD_COMPARISON.md](REFERENCE_STANDARD_COMPARISON.md) | Positives, negatives, verification across six datasets | Registry + literature |
| [EVALUATION_SUITABILITY_FRAMEWORK.md](EVALUATION_SUITABILITY_FRAMEWORK.md) | Proposed criteria E1–E10 for independent evaluation of conventional AI, foundation models and VLMs | Proposed (ours) |
| [OBSERVED_LIMITATIONS.md](OBSERVED_LIMITATIONS.md) | O1–O13: what **we** measured | Our own observations |
| [RESEARCH_GAPS.md](RESEARCH_GAPS.md) | G1–G11, each labelled literature / observed / absence | Mixed, labelled |
| [PROPOSED_FIGURES.md](PROPOSED_FIGURES.md) | Six proposed original figures | Proposed |
| [MANUSCRIPT_OUTLINE.md](MANUSCRIPT_OUTLINE.md) | Candidate skeleton only | Proposed |
| [evidence/](evidence/) | Search log and full extraction | Literature |

**Registry changes made in this step** (AGENTS.md standing rule; see DECISIONS):
- 6 records added: CHAIMELEON prostate, Cancer-Net PCa-Data (derived from PROSTATEx), I2CVB, TCGA-PRAD MRI, QUBIQ21 prostate, NCIGT-PROSTATE.
- LUND-PROBE is now marked peer-reviewed (*Sci Data* 2025).
- The PI-CAI ⊇ PROSTATEx count of 328 is now supported by two sources.
- The claim that PI-CAI contains PROSTATE-3T is recorded as unresolved.
- The PI-CAI field strength was corrected in DATASET_COMPARABILITY: it includes 1.5 T, not 3 T only.

## Dependencies

Completion of the dataset registry and UCSF feasibility review.

## Approval required

The lead's choice of review topic.
