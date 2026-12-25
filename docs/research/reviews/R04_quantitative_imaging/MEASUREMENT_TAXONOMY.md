# R04 measurement taxonomy (draft v0.1, for review)

**Status: draft.**
- The guideline facts come from sources already verified for the
  [clinical workflow](../../../PROSTATE_MRI_CLINICAL_WORKFLOW.md) (Stages 1
  and 4). Reference numbers [R#] follow that document.
- Study-level evidence (reproducibility, head-to-head comparisons) is in
  [EVIDENCE.md](EVIDENCE.md).
- **This review proposes no thresholds.** Published cut-offs are listed only
  with their source and context.

## 1. Tiers

| Tier | Definition |
|---|---|
| **T1: established clinical measurement** | Named in PI-RADS and/or major guidelines (EAU, AUA) and used in routine decisions |
| **T2: established, method-dependent** | Routinely reported, but there is no standard measurement method, or values depend on vendor or protocol |
| **T3: experimental imaging biomarker** | Research use. No guideline-endorsed method or threshold. |
| **T4: learned representation** | Features or scores produced by a trained model (CNN or foundation model). Behaviour depends on the training data. |

## 2. Inventory

| Measurement | Tier | Guideline position (verified) | Method variability | Capability code* |
|---|---|---|---|---|
| PSA (serum) | T1 | First screening test (AUA); repeat when newly raised [R11] | Assay; 5-ARI medication; repeat variation | — (clinical) |
| Prostate volume | T1/T2 | PI-RADS: "should always be reported"; ellipsoid AP × T × L × 0.52 with v2.1 planes, or segmentation [R2, R3] | Ellipsoid vs planimetry vs AI. Not standardised; TRUS about 8% smaller than MRI [R10]. The ellipsoid overestimates with an enlarged median lobe [R21]. | QNT |
| PSA density | T1 | Used in the EAU 2026 biopsy matrix (< 0.10 / 0.10–0.15 / 0.15–0.20 / > 0.20) [R10, R22]. **Not part of the PI-RADS score** [R2]. | Inherits the volume-method variability | QNT |
| PI-RADS category | T1 | Standard reporting system [R2, R3] | Inter-reader κ about 0.61–0.65 [R33, R34]; centre-dependent PPV [R29] | INT |
| Lesion size (largest dimension) | T1 | PZ on ADC, TZ on T2W; part of the DWI/T2W 4 vs 5 rule (1.5 cm) [R3, R5] | MRI underestimates histological size [R3]. PRECISE v2 measures on T2W [R23]. | QNT |
| Extraprostatic extension signs (e.g. capsular contact length) | T2 | PI-RADS lexicon [R2, R5] | Cut-offs differ (> 1 cm vs 10–20 mm) [R2, R5] | INT, QNT |
| Quantitative ADC (mean, minimum, normalised) | T3 | Visual assessment is primary. Values vary by vendor and b-value [R2, R10]. | High; depends on b-values, vendor and ROI method | QNT |
| Zonal volumes (TZ volume, TZ-PSAD) | T3 | Not guideline-endorsed (to verify in the literature) | Depends on zonal segmentation | ANA, QNT |
| Radiomics features | T3 | Not guideline-endorsed | Feature-definition and reproducibility issues (IBSI; to cite from the evidence) | QNT |
| Gland / zonal segmentation (AI) | T2 (as a tool) | Allowed for volume by PI-RADS [R2] | Dice is not volume agreement. Errors propagate to PSAD. | ANA |
| CNN / foundation-model risk score | T4 | Not guideline-endorsed. EAU notes performance drops across vendors and protocols [R10]. | Domain shift; calibration | DET |
| Multimodal risk calculator (clinical ± MRI) | T1/T2 | EAU Table 5.4: validated calculators; miscalibration across populations [R10] | Prevalence-dependent calibration | INT |

\*Capability codes from the R01
[capability taxonomy](../R01_foundation_models/CAPABILITY_TAXONOMY.md).

## 3. The comparison ladder R04 asks about

```mermaid
flowchart LR
    A["Clinical only<br/>PSA, age, DRE"] --> B["+ simple MRI measurements<br/>volume, PSAD"]
    B --> C["+ radiologist reading<br/>PI-RADS"]
    C --> D["+ experimental biomarkers<br/>ADC, radiomics"]
    D --> E["+ deep learning<br/>CNN / foundation model"]
```
*Original diagram.*

**Question.** At each step up the ladder, is there **incremental value** on
the **same patients**, on **external data**, with **calibration** and
**clinical utility** (e.g. decision-curve net benefit) reported?

## 4. Our own motivating observation (not literature)

In our locked external evaluation on UCLA (verified, D-24.26):
- **gland volume alone** gave AUROC 0.613;
- our HBV CNN gave 0.579;
- the difference was not significant (Holm p 0.26).

Volume was also measured differently in each dataset (D-24.23). This is one
model on one cohort. It motivates the question; it is not evidence about the
field.
