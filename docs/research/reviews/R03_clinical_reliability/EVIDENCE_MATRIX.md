# R03 evidence matrix: summary (scoping stage, 2026-12-25)

**Status: EXPLORATORY.**
- These are provisional scoping counts from one reviewer. They are **not**
  publishable results.
- The full 67-row matrix, with study IDs, codes and DOIs, is in
  [evidence/R03_reliability_findings.md](evidence/R03_reliability_findings.md)
  §4–§5.

**Scope note.** Our own PI-CAI/UCLA results (Checkpoint 5: AUROC 0.71
internal → 0.58 external) are what motivated this topic. They are **not** used
as evidence here. Every count below comes from published studies.

## 1. Sample

**Search.**
- PubMed only (searches S1–S18, plus 3 web searches).
- About 250 unique titles screened, about 100 abstracts reviewed.

**Included: 67 peer-reviewed original studies.** Each one:
- applied AI to prostate MRI images;
- detected or classified csPCa or cancer grade;
- used a histopathology or follow-up reference standard;
- reported results on at least one cohort independent of model development.
  Independence follows Rouvière 2023: different institution, vendor, field
  strength, population, or a strict temporal split.

**How the studies were coded:**
- 32 from the full text (keyword screening plus targeted reading;
  supplementary appendices not read);
- 35 from the abstract only. Anything the abstract did not state is coded
  "unclear", not "no".

**Model types:** 49 are academic models. 18 are commercial or externally
developed tools.

## 2. Counts for the requested items

| Item | Yes / 67 | % | Among the 49 academic models | Note |
|---|---|---|---|---|
| (a) Internal **and** external results with the same metric | 25 | 37% | 25/49 (51%); 13 unclear | Commercial tools cannot report this: the internal results belong to the vendor |
| (b) Any probability-calibration measure (curve, slope/intercept, Brier, HL, ECE) | 5 | **7%** | 4/49 | Several papers use "calibration" to mean resetting the threshold. That confusion of terms is itself a finding |
| (c) Threshold fixed before external testing and transferred, with sens/spec | 17 | 25% | **8/49 (16%)** | 9 of the 17 are vendor output categories |
| (d1) Radiologist PI-RADS/Likert comparator, same cohort | 45 | 67% | 28/49 | The usual comparator |
| (d2) Simple clinical comparator (PSAD, volume, clinical model, risk calculator), same cohort | 9 | **13%** | 8/49 | Links to R04 |
| (e) Any subgroup or stratified analysis | 17 | 25% | 12/49 | Mostly by site, vendor or reader. Demographic subgroups in only 2 studies |
| (f) Formal reader comparison | 21 | 31% | 9/49 | — |
| (g) Prospective AI evaluation | 1 (+4 partly) | 1.5% | 0 (+4 partly) | Only Lee 2025 was truly prospective |

## 3. Illustrative within-study internal → external results (not pooled)

These are author-reported AUROCs from the evidence file §5.

| Study | Internal | External |
|---|---|---|
| Cai 2024 | 0.89 | 0.86 (PROSTATEx) |
| Hamm 2023 | 0.89 | 0.87 |
| Karagoz 2023 | 0.889 | 0.886 |
| **Pooch 2026** | 0.89 | **0.68 (PROMIS)**; 0.87 (Prostate158) |
| Jin 2023 | 0.709 | 0.692 |
| Liu 2026 | 0.903 | 0.881 |
| Chen 2026 | 0.890 | 0.828 / 0.852 |

**What these show:**
- The drop ranges from about 0 to about 0.21 AUC.
- The size of the drop depends on the external cohort. For example, PROMIS
  has template biopsy and 1.5 T scans.

**Threshold transfer:**
- **Giganti 2025:** a pre-set threshold gave sensitivity/specificity of
  96%/68% internally and 95%/67% externally.
- **Netzer 2023:** the threshold meant to give 90% sensitivity actually gave
  74–97%, depending on which cohort it was set on.
- **Song 2026:** the only multi-site external calibration study found. It
  showed marked miscalibration across sites.

**Clinical comparators:**
- **Roest 2024:** external AUC 0.67 for the clinical-only model vs 0.77 for
  the multimodal model.
- **Cassiman 2026:** "no combined biopsy strategy outperformed PI-RADS v2.1
  alone".

## 4. The three requested anchor items

| Item | Citation | Read | Key content |
|---|---|---|---|
| 2023 systematic review | Rouvière O et al. *Diagn Interv Imaging* 2023;104(5):221–234. doi:10.1016/j.diii.2022.11.005 | **Abstract only** (paywalled) | 35 independent-cohort studies (2018 – Sept 2022). 23 of 35 had no predefined thresholds. Radiomics on radiologist-drawn regions "tended to provide more robust results" than deep-learning detection. Assisted reading improved results in 2 of 6 studies |
| Carere et al. | Carere SG et al. *Can Assoc Radiol J* 2026;77(2):338–347. doi:10.1177/08465371251367620 | **Abstract only** | nnU-Net tested at a Toronto hospital, PI-CAI score: trained on local data 66; pooled data 65; PI-CAI data **58** (P < .002). 22% of the local data matched the external model |
| 2026 ESUR working-group report | Cuocolo R et al. *Eur Radiol* 2027;37(1):16–28. doi:10.1007/s00330-026-12836-6 | **Full text** | See the list below |

**ESUR report, main points:**
- Current evidence is rated level 2b.
- Thresholds set in advance need stability testing across cohorts and
  prevalences.
- Testing is needed at 1.5 T and 3 T and across vendors.
- Subgroup equity audits.
- Monitoring of deployed tools for drift.
- Decision-curve analysis (DCA) with pathway endpoints.
- Standalone use is discouraged.

## 5. Preprints (not counted)

These were checked at abstract level only:
- ProViCNet (arXiv 2502.00366);
- Shu 2026 (arXiv 2606.29977);
- Ma S 2026 (arXiv 2608.16233);
- PI-CAI-2B protocol (arXiv 2508.03762).

Threshold and calibration numbers for these were seen only in search
summaries. **They must not be cited.**
