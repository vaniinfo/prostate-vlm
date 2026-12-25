# S01 candidate manuscript outline (not a manuscript)

**Status: PROPOSED.**
- A skeleton only. No results exist for the new arms.
- The existing CNN results are referenced as already reported.

**Working title:** Cross-Institutional Generalization of Conventional and
Pretrained Models for Clinically Significant Prostate Cancer Detection on
MRI: A Pre-Registered Comparison with Gland Volume and PSA Density.

**Reporting guideline:** TRIPOD+AI, plus CLAIM 2024 items for imaging.

## 1. Introduction
- Internal results overstate performance at other institutions; see the
  [literature comparison](LITERATURE_COMPARISON.md).
- Foundation models promise robustness, but they are rarely compared with
  simple measurements on external data.
- Objective: Q1–Q8 ([RESEARCH_QUESTIONS.md](RESEARCH_QUESTIONS.md)).

## 2. Methods
1. Data: PI-CAI development and research test; UCLA; UCSF, if approved.
2. Provenance classes and eligibility of each encoder for each cohort.
3. Models and adaptation levels: the CNN, zero-shot, and leakage-safe nested
   linear probes.
4. Input representations and the sequence-coverage rule.
5. Model selection and locking.
6. Metrics, calibration and threshold procedures.
7. Comparators: gland volume and PSA density.
8. Statistics: shared bootstrap, Holm-adjusted primary family, claim rule,
   precision limits.
9. Pre-registration and the number of looks.

## 3. Results
1. Cohort characteristics and non-comparabilities.
2. Eligibility outcome per model. Which prostate FMs could not be evaluated,
   and why.
3. **Primary:** each probe vs gland volume, per external cohort.
4. Model classes side by side: internal → external.
5. Zero-shot.
6. Calibration and operating points.
7. Representation and gland-size analyses (exploratory).

## 4. Discussion
- What the results mean for claims of "generalization".
- Shortcut risk: gland size.
- Provenance disclosure as a barrier to independent evaluation.
- Limitations:
  - spectrum differences;
  - volume methods differ;
  - UCLA is not naive for the team;
  - precision.

## 5. Figures (proposed, original)

| Figure | Content |
|---|---|
| F1 | Study flow with looks per cohort |
| F2 | Eligibility matrix (model × cohort, coloured by provenance class) |
| F3 | Forest plot: Δ AUROC vs gland volume, per model and cohort |
| F4 | Internal → external slope chart, per model |
| F5 | Reliability diagrams |
| F6 | Sensitivity and specificity at the locked thresholds, internal vs external |

## 6. Supplement
- Full protocol and locks.
- Representation results.
- Subgroups.
- TRIPOD+AI checklist.
