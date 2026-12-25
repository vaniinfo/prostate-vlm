# R03 methodological quality assessment plan (proposed)

**Status: PROPOSED.** This plan applies only if the lead decides to keep R03,
either as a standalone review or as a chapter of R02 (see
[GO_NO_GO.md](GO_NO_GO.md)). Every tool citation below was checked on PubMed
or the publisher's page (evidence file §7).

## 1. Review type this plan assumes

A **meta-research (reporting-audit) scoping review**, reported with
PRISMA-ScR (Tricco 2018, doi:10.7326/M18-0850). It asks **how** reliability
is reported. It does **not** ask how accurate AI is: pooled accuracy reviews
already exist (Chung 2026, Yan 2025, Gete 2026).

## 2. Tools

| Purpose | Tool | Citation | Use |
|---|---|---|---|
| Risk of bias for model and score studies (calibration, thresholds, utility are prediction-model ideas) | **PROBAST+AI** (primary) | Moons et al. *BMJ* 2025;388:e082505. doi:10.1136/bmj-2024-082505 | Each included study's external evaluation |
| Risk of bias for diagnostic accuracy | QUADAS-2 | Whiting et al. *Ann Intern Med* 2011. doi:10.7326/0003-4819-155-8-201110180-00009 | Patient selection, reference standard, flow and timing (verification bias) |
| Comparative accuracy (AI vs PI-RADS vs PSA density on the same patients) | QUADAS-C | Yang et al. *Ann Intern Med* 2021. doi:10.7326/M21-2234 | Studies with comparator arms |
| AI-specific extension of QUADAS | QUADAS-AI | Only a 2021 letter and a 2024 protocol were found (doi:10.1038/s41591-021-01517-0; doi:10.2196/58202) | **Do not use until a final version is confirmed** |
| Reporting-completeness audit | TRIPOD+AI and CLAIM 2024 items | doi:10.1136/bmj-2023-078378; doi:10.1148/ryai.240300 | A purpose-built extraction form (below) |
| Early live evaluation | DECIDE-AI | doi:10.1136/bmj-2022-070904 | Prospective and deployment studies only |
| Diagnostic-accuracy reporting | STARD-AI | doi:10.1038/s41591-025-03953-8 | Background reference |
| Calibration concepts | Van Calster et al. 2019 | doi:10.1186/s12916-019-1466-7 | Defining what counts as calibration |

## 3. Extraction items (draft)

1. **Internal and external results with the same metric** (a).
   - Record what "internal" means: cross-validation, held-out test set,
     hidden challenge test, or apparent performance.
2. **Calibration** (b).
   - Record the measure, whether it was checked *before* any recalibration,
     and whether recalibration was done on the external data.
   - Record separately whether "calibration" actually means resetting the
     threshold.
3. **Threshold.** Was it set before external testing? On which cohort, and
   targeting what? What were the internal and external sensitivity and
   specificity at that threshold? (c)
4. **Comparators on the same patients** (d1, d2).
   - Radiologist PI-RADS.
   - PSA density, volume, clinical model or risk calculator.
   - The test used to compare them.
5. **Subgroups** (e): site, vendor, field strength, zone, PI-RADS, reader
   experience, age, race or ethnicity.
6. **Reader study** (f); **prospective or deployment** design (g); any
   post-market monitoring.
7. **Reference standard** for positives and negatives, and how negatives
   were verified. This links to the R02 framework (E4).
8. **Dataset reuse.** Is the "external" set a public collection (for example
   PROSTATEx), and could it overlap the training data? This links to R02
   (E1–E3).
9. **Clinical utility:** decision-curve analysis or net benefit; pathway
   endpoints as recommended by ESUR.

## 4. Process

- Two independent reviewers code all included studies. Agreement is
  recorded, as Cohen's κ per item.
- Supplementary appendices are read. The scoping pass did not read them.
- The highest-priority full texts to obtain first:
  - Rouvière 2023;
  - Gete 2026;
  - Pakpoor 2026;
  - Carere 2026.
- Results are descriptive (counts and proportions with 95% CIs). There is
  **no pooled ΔAUC and no pooled calibration** (see [GO_NO_GO.md](GO_NO_GO.md)).
