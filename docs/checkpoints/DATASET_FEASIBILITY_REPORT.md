# Checkpoint report: dataset registry, UCSF feasibility, clinical workflow and research portfolio

**Date:** 2026-12-25. **Branch:** `phase-3-checkpoint`.

**Status:** documentation only; **stopped for the lead's review.**
- No dataset was downloaded.
- No experiment was run.
- No locked configuration, cohort or reported result was changed.

**Labels used:**
- **Verified**: checked against a primary source or measured.
- **Exploratory**: an interpretation.
- **Proposed**: needs approval.

## 1. Executive summary

1. **Dataset registry (verified).**
   - [DATASET_REGISTRY.md](../DATASET_REGISTRY.md) is the new
     **authoritative** dataset inventory. Its source of truth is
     [DATASET_REGISTRY.csv](../DATASET_REGISTRY.csv).
   - It has 27 records (20 independent datasets). Derived sets, subsets and
     unreleased cohorts are listed but not counted as independent.
   - Every record separates publisher-reported numbers from our own measured
     numbers.
   - A script renders the Markdown from the CSV, and a test fails if the two
     drift apart.
2. **UCSF ProstateMR (verified from documentation; not opened).**
   - 973 exams / 921 patients from a single site (UCSF).
   - GE 3 T, biparametric, with mixed endorectal-coil use and DWI at b 600 or
     1350.
   - HDF5 files only, about 1.6 TB.
   - Every man had a suspicious MRI and a fusion + systematic biopsy, so
     **MRI-negative men are probably not included**.
   - No radiology reports. No raw PSA.
   - Lesion boxes were drawn **knowing the biopsy result**.
   - Access is request-gated, and the DUA is unread.
   - **Prior use:** the cohort was used before its 2026 release. It is
     **in PI-CAI-2B (SCARLET-1) training**, which also contains UCLA Medical
     Center data.
   - **Recommendation (proposed):** keep UCSF **unopened** as a candidate
     *second external test* for already-locked models. Open it only after a
     role decision and a locked protocol.
3. **Comparability (verified + exploratory).**
   - PI-CAI, UCLA and UCSF differ in:
     - who is included;
     - what "negative" means (PI-CAI includes unbiopsied MRI-negatives; UCLA
       and UCSF negatives were all biopsied, and UCSF negatives were all
       MRI-positive);
     - vendor and b-value;
     - how volume is measured.
   - Their AUROCs must never be pooled or ranked without these caveats.
4. **Clinical workflow (verified sources).**
   - [PROSTATE_MRI_CLINICAL_WORKFLOW.md](../PROSTATE_MRI_CLINICAL_WORKFLOW.md)
     explains the 8 stages for students and radiologists.
   - It is checked against PI-RADS v2/v2.1, EAU 2026, AUA/SUO 2023, and the
     major trials and meta-analyses.
   - It shows where guidelines disagree (positive-MRI threshold, PSAD
     cut-offs, biopsy route).
   - The README is now organised around this workflow.
5. **Figures (verified licences).**
   - Six published figures (Montagne 2021; Scott 2021 ×2; Boellaard 2025 ×3).
   - All are CC BY 4.0, with no pixel changes, our own captions and full
     credits.
   - One original caption error was avoided: Scott Fig. 4 says T2
     "hyperintense".
6. **Research portfolio (proposed).**
   - [RESEARCH_PORTFOLIO.md](../RESEARCH_PORTFOLIO.md) lists 5 review
     candidates and 6 study candidates, each mapped to workflow stages.
     **None is approved.**

## 2. Decisions needed from the lead

| # | Decision | Recommendation |
|---|---|---|
| 1 | Accept the registry as the authoritative inventory, with the standing update rule in [AGENTS.md](../../AGENTS.md) | Accept |
| 2 | UCSF ProstateMR: keep as an unopened candidate, and do not request access yet | Keep unopened. Decide its role after the next direction is chosen. |
| 3 | Whether to apply for PROMIS (needs a research application) | Only with a supervising clinician |
| 4 | Which segmentation dataset (if any) to use for anatomy-stage work | PROMISE12 (open; simplest licence) |
| 5 | Accept the workflow and portfolio structure; choose **one review + one study** to start | The lead's choice (e.g. R02 + S01 or S05) |
| 6 | Image credits: accept the six figures and captions | Review [IMAGE_CREDITS.md](../assets/prostate-mri/IMAGE_CREDITS.md) |

## 3. Detailed report

### 3.1 Registry

**Coverage:** every dataset the request named, plus the following.

| Requested | Added |
|---|---|
| PI-CAI | PI-CAI hidden / PI-CAI-2B cohort |
| UCLA (Prostate-MRI-US-Biopsy) | MedRationale (PI-CAI-derived) |
| UCSF | PROSTATEx-2 |
| PROSTATEx | PROSTATEx_masks |
| Prostate158 | Seg-HiRes |
| PROMIS | Seg-Zones |
| PROMISE12 | PROSTATE-3T |
| PROSTATE-DIAGNOSIS | NCI-ISBI 2013 |
| PROSTATE-MRI (TCIA) | Fused MRI-pathology |
| | QIN-PROSTATE (retired) |
| | QIN-PROSTATE-Repeatability |
| | MSD Task05 |
| | fastMRI Prostate |
| | BIMCV-Prostate |
| | ProCAncer-I |
| | μ-RegPro |
| | CMB-PCA |
| | LUND-PROBE |

Six further candidates were checked and excluded (registry §4).

**Corrections to the Phase 1 survey:**
- BIMCV-Prostate: access is suspended.
- PROMISE12: now openly available on Zenodo.
- fastMRI's data-sharing agreement forbids linking it with other datasets.
- Prostate158: its access statements conflict.
- PI-CAI contains PROSTATEx: 328 cases by its own labels, 344 by TCIA's
  statement. This count conflicts.

**Locally measured (ours).** On D:, only PI-CAI public and
Prostate-MRI-US-Biopsy are present (`data/raw`, `data/interim`,
`data/processed`; checked 2026-12-25).

### 3.2 UCSF

All facts, status labels and sources are in
[UCSF_DATASET_FEASIBILITY.md](../UCSF_DATASET_FEASIBILITY.md) and the
evidence files.

**Open questions** (need the portal DUA or the data):
- the DUA terms;
- voxel spacing;
- b-value per exam;
- which arrays are normalised;
- whether masks are dilated;
- whether raw PSA exists;
- the PI-RADS version;
- exam-level overlap with SCARLET-1.

**Model overlap:**

| Class | Models |
|---|---|
| CONFIRMED | PI-CAI-2B, Park et al. |
| POSSIBLE | EmbeddingProstate (highest concern), ProFound (low), MedSigLIP/MedGemma/BiomedCLIP/OpenCLIP (figure-level only) |
| NOT INDICATED | ProViCNet, Prost-LM, MRI-CORE, OmniMRI, BiomedParse, MedSAM |
| UNKNOWN | Decipher-MR, SAM-Med3D private data |
| VERIFIED ABSENT | Triad |

**Blinding:** published aggregate outcome tables exist for UCSF but were
deliberately **not** reproduced.

### 3.3 Workflow and figures

- 8 stages × 6 items:
  - what the team does;
  - the information involved;
  - AI applications with an evidence level;
  - our project ideas;
  - our completed work;
  - limitations and open questions.
- Three original Mermaid diagrams:
  - the overview;
  - the PI-RADS combination rules;
  - statement verification.
- **Verification gaps:**
  - The ACR PI-RADS v2.1 PDF was not readable (login redirect). v2.1
    details come from Turkbey 2019 and Scott 2021.
  - The full text of the AUA 2026 amendment was not read.
  - The PI-QUAL v2 category names were not checked.
  - One DOI (GUPS 2019) is given only as a PMID.

### 3.4 Other changes

- README:
  - the workflow is now the main section;
  - the Status table is updated (external evaluation done) and the Phase 0–5
    history kept;
  - new "Datasets and data governance" section.
- `AGENTS.md`: project rules and the standing registry-update rule.
  `CLAUDE.md` imports it.
- Banners point to the registry in:
  - DATASETS.md and DATASET_FEASIBILITY_MATRIX.md (both kept unchanged as
    history);
  - EXTERNAL_DATASET_VERIFICATION.md;
  - LICENSING.md;
  - onboarding Module 9.
- STATUS, HANDOFF, NEXT_STEPS and DECISIONS (D-24.27, D-24.28) updated.

## 4. What was not done (by instruction)

- No new dataset was downloaded. Nothing was downloaded from UCSF, including
  its one-case sample.
- No patient-level UCSF data and no UCSF outcome distributions were viewed.
- The PI-CAI research test and the UCLA analyses were not re-run.
- No experiments or benchmarks were run.
- No locked configurations, cohorts or results were changed.
- No Phase 4 work.
- No merge into `main`.

## 5. Evidence package

| Item | Location |
|---|---|
| UCSF facts (per-claim sources and status) | [evidence/registry_2026-12-25/ucsf_feasibility_findings.md](../evidence/registry_2026-12-25/ucsf_feasibility_findings.md) |
| UCSF model overlap | [evidence/registry_2026-12-25/ucsf_model_overlap_findings.md](../evidence/registry_2026-12-25/ucsf_model_overlap_findings.md) |
| Dataset inventory verification | [evidence/registry_2026-12-25/dataset_inventory_findings.md](../evidence/registry_2026-12-25/dataset_inventory_findings.md) |
| Clinical workflow sources | [evidence/workflow_2026-12-25/CLINICAL_WORKFLOW_FINDINGS.md](../evidence/workflow_2026-12-25/CLINICAL_WORKFLOW_FINDINGS.md) |
| Figure licences | [evidence/workflow_2026-12-25/FIGURE_LICENSE_FINDINGS.md](../evidence/workflow_2026-12-25/FIGURE_LICENSE_FINDINGS.md) |
| Registry sync | `scripts/build_dataset_registry.py --check`; `tests/test_dataset_registry.py` |
| Checks run | pytest, ruff, relative-link check, privacy scan (results in the commit message and HANDOFF) |
