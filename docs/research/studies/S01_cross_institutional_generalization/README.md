# S01. Cross-institutional generalization of prostate MRI classifiers

**Status:** Partly done; **protocol draft v0.1 written 2026-12-25 and waiting for review** (not approved).
No S01 experiment has been run, no model or dataset downloaded, and the locked CNNs
have not been re-scored. See the
[research portfolio](../../../RESEARCH_PORTFOLIO.md).

## Research question

Do models developed on PI-CAI keep their discrimination, calibration and operating points on independent institutions, and which differences (scanner, protocol, population, reference standard) explain the changes?

## Progress so far

- **Done:** locked PI-CAI → UCLA external evaluation (one look): HBV AUROC 0.579 [0.542, 0.613] vs 0.713 internally ([checkpoint 5](../../../checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md), D-24.26).
- **Candidate:** UCSF ProstateMR as an additional unopened validation cohort ([UCSF_DATASET_FEASIBILITY.md](../../../UCSF_DATASET_FEASIBILITY.md)).

## Protocol package (draft v0.1, 2026-12-25)

| File | Content |
|---|---|
| [RESEARCH_QUESTIONS.md](RESEARCH_QUESTIONS.md) | Q1 (primary: probe vs gland volume) to Q9 (UCSF feasibility) |
| [LITERATURE_COMPARISON.md](LITERATURE_COMPARISON.md) | Our results (motivation) vs published external-validation and FM evidence |
| [PROTOCOL.md](PROTOCOL.md) | Fairness principles, provenance and eligibility, representations, leakage-safe nested probes, selection and locking, metrics, calibration, thresholds, comparators, UCSF assessment, approval gates G0–G7 |
| [EXPERIMENTAL_MATRIX.md](EXPERIMENTAL_MATRIX.md) | Model × adaptation × representation × cohort; looks per cohort |
| [DATASET_REQUIREMENTS.md](DATASET_REQUIREMENTS.md) | Cohorts, fields, handling rules, non-comparabilities |
| [STATISTICAL_PLAN.md](STATISTICAL_PLAN.md) | Shared bootstrap, Holm-adjusted primary family, claim rule, secondary and exploratory analyses, precision |
| [COMPUTE_ESTIMATE.md](COMPUTE_ESTIMATE.md) | About 1–1.5 GPU-h without UCSF; about 2–3 GPU-h and 2–3.5 TB on D: with UCSF |
| [MANUSCRIPT_OUTLINE.md](MANUSCRIPT_OUTLINE.md) | Candidate skeleton only |

**Key design facts:**
- No prostate-specific FM is currently eligible for a clean PI-CAI → UCLA comparison (ProViCNet: provenance; ProFound: licence and PI-CAI pretraining; Triad, PI-CAI-2B, Park: overlap; EmbeddingProstate: no weights).
- UCSF could be a second, cleaner external cohort (not opened).

## Dependencies

A development-only domain-shift study (NEXT_STEPS 14b); approval of a UCSF role and protocol; dataset access.

## Approval required

Lead approval of the next direction, of any UCSF use, and of a new pre-registered protocol before any new external look.
