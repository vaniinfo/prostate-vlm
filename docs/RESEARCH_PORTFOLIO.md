# Research portfolio

**Status (2026-12-25):** these are **candidate** projects. None of the review
papers or new studies has been approved, except where a row says so. Work
already done is the Phase 0–3 work recorded in the
[experiment registry](EXPERIMENT_REGISTRY.md), [DECISIONS.md](../DECISIONS.md)
and the checkpoint reports. This page does not change that history.

The lead's stated preference is to start with **one focused review and one
clinically guided original study**. The other ideas become separate projects
only if the evidence, novelty and available reference data justify them.

**Lead decision D-24.35 (2026-12-25):** S03–S06 are accepted as **preliminary
research proposals, not approved experimental protocols**. The closest
published work for every project, and our recommendations to combine
overlapping proposals, are in the
[novelty verification matrix](research/NOVELTY_VERIFICATION_MATRIX.md).

Each project has its own folder under [`research/`](research/) with its
question, progress, dependencies and approval requirements. Projects are
mapped to the stages of the
[prostate MRI clinical workflow](PROSTATE_MRI_CLINICAL_WORKFLOW.md).

## Review-paper candidates

| ID | Topic | Workflow stages | Progress | Main dependency | Approval |
|---|---|---|---|---|---|
| [R01](research/reviews/R01_foundation_models/README.md) | Foundation models and VLMs in prostate MRI | 5, 6, 7 | **Initialized 2026-12-25** (exploratory): search strategy, reference inventory, capability taxonomy, evidence matrix, review comparison, novelty assessment (no claim; narrow margin), outline, figures | Formal search (Embase/Scopus/WoS/IEEE); Fujiwara full text; scope option A/B/C; clinical co-author. **Proposed: combine with R05** (matrix) | Not approved |
| [R02](research/reviews/R02_datasets_and_validation/README.md) | Public datasets and validation practice | all (data) | **Initialized 2026-12-25** (exploratory): literature inventory (anchor: Sunoqrot 2022), review comparison, taxonomy, reference standards, suitability framework E1–E10 (proposed), our observed limitations (separate), gaps, outline, figures; registry +6 records | Embase/Scopus/Scholar search; Pooch 2026 full text. **Proposed: combine R02 + R03 + R04 comparator question** (matrix) | Not approved |
| [R03](research/reviews/R03_clinical_reliability/README.md) | Reliability: generalization, calibration, shortcuts | 5, 6, 8 | **Initialized 2026-12-25** (exploratory): 67-study matrix with counts (a)–(g); quality-assessment plan; overlap MEDIUM–HIGH. **Recommendation: no meta-analysis; merge into R02** | Full texts of Rouvière 2023, Gete 2026, Pakpoor 2026 (novelty: cannot judge); lead decision | Not approved |
| [R04](research/reviews/R04_quantitative_imaging/README.md) | Volume, PSA density and segmentation | 3, 4 | **Initialized 2026-12-25** (exploratory): measurement taxonomy, verified evidence, review comparison, gaps, clinical questions. **Recommendation: not standalone** (comparator question → R03/R02; methods → R02) | Shafaie 2026 read in full: broad R04 substantially covered; lead decision | Not approved |
| [R05](research/reviews/R05_reporting_and_verification/README.md) | Structured reporting and verification of AI text | 6, 7 | **Initialized 2026-12-25** (exploratory): literature inventory (TXT vs IMG separate), method × error matrix, review comparison (Cavallo 2026), error taxonomy, candidate verification framework (proposal; not validated), clinical questions, outline | Cavallo 2026 full text; radiologist input. **Proposed: verification part → S03 background; rest combined with R01** | Not approved |

## Original-research candidates

| ID | Study | Workflow stages | Progress | Main dependency | Approval |
|---|---|---|---|---|---|
| [S01](research/studies/S01_cross_institutional_generalization/README.md) | Cross-institutional generalization | 5, 6 | **Done:** PI-CAI → UCLA locked evaluation (AUROC 0.579 vs 0.713 internally). **Protocol draft v0.1 (2026-12-25):** CNN vs DINOv2 vs OpenCLIP/BiomedCLIP/MedSigLIP vs eligible prostate FMs, with gland volume and PSA density; UCSF assessed (unopened) | Protocol approval (G0); HF access; UCSF role; explain CIFM 2026's UCLA result (matrix) | Further work not approved |
| [S02](research/studies/S02_visual_understanding/README.md) | Do models understand anatomy, sequences and findings? | 2, 3, 5 | CLIP benchmark v1 done; MedSigLIP and MedGemma pilot prepared, not run. **Benchmark protocol draft v0.1 (2026-12-25):** 7 task families, controlled image/text conditions, reference tiers, annotation plan | Protocol approval (G0); HF access; radiologists; data-permission review. Proposed: share the radiologist panel with S03 | Not approved to run |
| [S03](research/studies/S03_report_verification/README.md) | Verifying report statements against images | 7 | **Framework proposal draft v0.1 (2026-12-25):** claim taxonomy K1–K7, claim-blinded evidence tiers, anti-circularity rules, radiologist evaluation design | Radiologist consultation (tolerances and severity stay provisional); CXR framework documentation from the team | **Preliminary proposal (D-24.35)**; literature and conceptual work only |
| [S04](research/studies/S04_image_text_learning/README.md) | Image–text representation learning (Track B) | 5, 7 | Feasibility review; Option B provisional (D-24.11). **Proposal draft v0.1 (2026-12-25):** matched arms, leakage and shuffle controls, layered evaluation, partner-data requirements | Clinical collaboration for genuine paired MRI + reports | **Preliminary proposal (D-24.35)**; 40–160 GPU-h training **not authorized**; public-data control preserved; **Phase 4 on hold** |
| [S05](research/studies/S05_failure_modes/README.md) | Failure modes and shortcuts | 4, 5, 6 | **Done within Phase 3:** sequence comparison, volume baseline, threshold correction, score-shift diagnostic. **Proposal draft v0.1 (2026-12-25):** failure taxonomy, case-review protocol, exploratory analyses | Radiologist error review on **PI-CAI development data** (proposed initial cohort) | **Preliminary proposal (D-24.35)**; no UCLA review or re-scoring; UCLA analyses exploratory; UCSF preserved |
| [S06](research/studies/S06_clinical_reader_study/README.md) | Clinical reader study | 6, 7, 8 | **Candidate design draft v0.1 (2026-12-25)** for clinical and methodological review: reader conditions, controlled vs real AI, usability-first staging | S03 and S05 first; clinical partner; ethics approval | **Preliminary proposal (D-24.35)**; exploratory clinical-consultation planning only; usability before a reader study; no recruitment, case selection or image distribution |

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
