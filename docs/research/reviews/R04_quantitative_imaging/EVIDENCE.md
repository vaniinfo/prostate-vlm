# R04 verified evidence summary (2026-12-25)

**Scope of the search.**
- PubMed only: 25 logged queries, about 230 records screened, about 75
  retained. Preprint servers, Embase and Scopus were **not** searched.
- Most rows were verified at **abstract level**; one review was read in part.
- All included primary studies are peer-reviewed journal articles.

**Spot checks.** The coordinating agent re-checked four central records
against PubMed: Shafaie 2026, Roest 2024, Cassiman 2026 and Krauss 2024. All
matched.

**Full notes.** The search log, every PMID/DOI, the reproducibility
inventory, the risk-calculator table and the unverified list are in
[evidence/R04_quantitative_findings.md](evidence/R04_quantitative_findings.md).

**Labels:**
- Numbers are **author-reported**.
- Cut-offs derived within individual studies are marked **study-derived**.
  None is endorsed here.
- Our own PI-CAI → UCLA result is **not** part of this evidence.

## 1. Measurement reproducibility (established vs experimental)

| Measure | Tier* | Headline reproducibility evidence |
|---|---|---|
| Gland volume (ellipsoid, segmentation) | T1/T2 | Inter-reader ICC about 0.9–0.99. AI segmentation ≈ manual. The ellipsoid overestimates when the TZ or median lobe is enlarged. **The method changes PSA density and its AUC** (e.g. Han 2026: PSAD from the mask, AUC 0.762, vs from the formula, 0.719). |
| PSA density | T1 | Adding PSAD < 0.15 to a negative MRI raised NPV from 84.4% to 90.4% (Pagniez 2020 meta-analysis) |
| Lesion size | T1 | Inter-reader ICC 0.84 for ADC size, but only fair agreement with histology |
| Quantitative ADC | T3 | Whole-gland test–retest wCV 0.033 (ACRIN 6701). Cross-vendor phantom bias −8.3% to +8.1% (Møller 2023). |
| Radiomics | T3 | About 20% of features stable on test–retest (Zhang 2025). IBSI, RQS and METRICS standards exist. Reporting quality is low (mean METRICS 52%; external testing 15%). |
| TZ-PSAD (AI zonal) | T3 | Small, statistically significant gains: AUC 0.76 vs 0.74 on external PI-CAI (Kuanar 2024) |

\*Tiers from [MEASUREMENT_TAXONOMY.md](MEASUREMENT_TAXONOMY.md).

## 2. Head-to-head: AI or radiomics vs simple measures vs combined (core question)

**Studies where AI or radiomics did not clearly add value over strong
simple baselines:**

| Study | Setting | Result (author-reported) |
|---|---|---|
| Krauss 2024, Acta Radiol ([doi](https://doi.org/10.1177/02841851231216555)) | Prospective, multisite and multivendor; 350 patients / 456 lesions | Clinical + PI-RADS AUC 0.82 vs + radiomics 0.82 (PZ, p = 0.366); 0.80 vs 0.82 (TZ, p = 0.171) |
| Cassiman 2026, Diagn Interv Imaging ([doi](https://doi.org/10.1016/j.diii.2026.11.006)) | Unselected multi-scanner external cohort; 206 patients | A commercial DL tool was not different from PI-RADS v2.1. No combined PI-RADS/AI/PSAD strategy beat PI-RADS alone. |
| Du 2026, Int Urol Nephrol | Internal + external | Combined vs clinical model not significantly different (Holm p 0.123 / 0.392) |
| Bonekamp 2018, Radiology | Single centre | Radiomics AUC 0.88 vs mean ADC 0.84 (p = 0.176) |
| Roest 2025, Radiol Imaging Cancer | Progression; DL + clinical | C-index 0.68 internally, **0.56 externally** |

**Studies reporting added value:**

| Study | Setting | Result (author-reported) |
|---|---|---|
| Roest 2024, Invest Radiol ([doi](https://doi.org/10.1097/RLI.0000000000001102)) | 2 institutions; external n = 529 | Clinical 0.67; DL alone 0.70; **DL + clinical 0.77**; radiologist PI-RADS 0.75 (not different) |
| Hiremath 2021, Lancet Digit Health | 5 sites; **all patients had cancer** | DL + PI-RADS + clinical 0.81 vs 0.74–0.76 |
| Schrader 2024, Eur Radiol | Single centre, held-out test | Adding DL to a risk calculator spared 49% vs 37% of biopsies at NPV 94%. Calibration and DCA reported. |
| Deniffel 2020, Eur Radiol | Small test set | Calibrated CNN gave net benefit over PI-RADS/PSAD strategies. **The uncalibrated CNN caused net harm.** |

**Descriptive pattern (not a synthesis):**
- Where the baseline is strong (PSAD + PI-RADS) **and** testing is external
  or multisite, the added value is small or non-significant.
- Very high AUCs come mostly from single-centre, internally validated
  radiomics studies, often with non-csPCa endpoints.
- Only about 5–8 studies identified so far are same-patient, three-arm,
  externally validated, with a formal test of the difference.

## 3. Non-AI comparators already set a high bar

Externally validated MRI-based risk calculators reach about **0.78–0.90
AUROC** (e.g. Patel 2024; Taborek 2026). **Calibration**, not
discrimination, is their main weakness across populations. A systematic
review (Denijs 2024) found 96 risk calculators, 45 of them externally
validated. Few AI studies use these calculators as comparators.

## 4. What remains unverified

The following need full-text reading before anything is synthesised:
- the arm AUCs missing from abstracts (Schrader, Zheng, Chen);
- the full text of Shafaie 2026;
- the Yilmaz 2025 primary paper;
- the Kinnaird and Stanford calculator development papers.

The preprint and Embase/Scopus searches have not been run.
