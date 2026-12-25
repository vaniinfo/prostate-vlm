# Research portfolio

**Status (2026-12-25):** these are **candidate** projects. None of the review
papers or new studies has been approved, except where a row says so. Work
already done is the Phase 0–3 work recorded in the
[experiment registry](EXPERIMENT_REGISTRY.md), [DECISIONS.md](../DECISIONS.md)
and the checkpoint reports. This page does not change that history.

The lead's stated preference is to start with **one focused review and one
clinically guided original study**. The other ideas become separate projects
only if the evidence, novelty and available reference data justify them.

Each project has its own folder under [`research/`](research/) with its
question, progress, dependencies and approval requirements. Projects are
mapped to the stages of the
[prostate MRI clinical workflow](PROSTATE_MRI_CLINICAL_WORKFLOW.md).

## Review-paper candidates

| ID | Topic | Workflow stages | Progress | Main dependency | Approval |
|---|---|---|---|---|---|
| [R01](research/reviews/R01_foundation_models/README.md) | Foundation models and VLMs in prostate MRI | 5, 6, 7 | Phase 1 survey: 89 references, 47 model records; training-overlap reviews | Literature update; review type; clinical co-author | Not approved |
| [R02](research/reviews/R02_datasets_and_validation/README.md) | Public datasets and validation practice | all (data) | Dataset survey, [DATASET_REGISTRY.md](DATASET_REGISTRY.md), our external validation | Registry and UCSF review complete | Not approved |
| [R03](research/reviews/R03_clinical_reliability/README.md) | Reliability: generalization, calibration, shortcuts | 5, 6, 8 | Internal evidence only (D-24.18, D-24.24, D-24.26) | Literature search | Not approved |
| [R04](research/reviews/R04_quantitative_imaging/README.md) | Volume, PSA density and segmentation | 3, 4 | Gland-volume analyses; mask-source comparability (D-24.23) | Literature search; clinical input | Not approved |
| [R05](research/reviews/R05_reporting_and_verification/README.md) | Structured reporting and verification of AI text | 6, 7 | Data-availability assessment (few authentic reports in public data) | Literature search | Not approved |

## Original-research candidates

| ID | Study | Workflow stages | Progress | Main dependency | Approval |
|---|---|---|---|---|---|
| [S01](research/studies/S01_cross_institutional_generalization/README.md) | Cross-institutional generalization | 5, 6 | **Done:** PI-CAI → UCLA locked evaluation (AUROC 0.579 vs 0.713 internally). Candidate: UCSF (unopened). | Domain-shift proposal; UCSF role and protocol | Further work not approved |
| [S02](research/studies/S02_visual_understanding/README.md) | Do models understand anatomy, sequences and findings? | 2, 3, 5 | CLIP benchmark v1 done; MedSigLIP and MedGemma pilot prepared, not run | HF access; radiologist-defined questions | Not approved to run |
| [S03](research/studies/S03_report_verification/README.md) | Verifying report statements against images | 7 | Not started | Report data; clinical partner | Not approved |
| [S04](research/studies/S04_image_text_learning/README.md) | Image–text representation learning (Track B) | 5, 7 | Feasibility review; Option B provisional (D-24.11) | Radiologist discussion (D-24.20) | **Phase 4 not authorized** |
| [S05](research/studies/S05_failure_modes/README.md) | Failure modes and shortcuts | 4, 5, 6 | **Done within Phase 3:** sequence comparison, volume baseline, threshold correction, score-shift diagnostic | Radiologist error review | New training not approved |
| [S06](research/studies/S06_clinical_reader_study/README.md) | Clinical reader study | 6, 7, 8 | Not started | Clinical partner; ethics approval | Not approved |

## Rules that apply to every project

- Each new experiment needs its own pre-specified protocol and the lead's
  approval **before** it runs.
- The UCLA cohort is reserved for separately pre-specified evaluations
  (D-24.25). UCSF stays an **unopened candidate** cohort until its role and
  protocol are approved.
- Datasets: roles, licences and overlaps are tracked in
  [DATASET_REGISTRY.md](DATASET_REGISTRY.md). Governance rules are in
  [LICENSING.md](LICENSING.md) and the README's "Datasets and data governance"
  section.
- Limitations that every project must carry are in
  [RESEARCH_LIMITATIONS.md](RESEARCH_LIMITATIONS.md).
- Proposals are labelled as proposals. Nothing here implies that a project
  has been approved or completed.
