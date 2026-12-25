# R02 literature inventory (scoping stage, 2026-12-25)

**Status: EXPLORATORY.**
- Everything in this file is **published literature, as reported by its
  authors**.
- Our own measurements are kept separately in
  [OBSERVED_LIMITATIONS.md](OBSERVED_LIMITATIONS.md).

**Where the details are.** The search log (21 PubMed, 4 arXiv and 8 web
searches), extraction tables, verification marks and inaccessible items are in
[evidence/R02_dataset_literature_findings.md](evidence/R02_dataset_literature_findings.md).

**Verification marks:**

| Mark | Meaning |
|---|---|
| FT | Full text read |
| AB | Abstract only |
| META | Metadata only |

All items below are peer-reviewed unless marked "preprint" or "grey literature".

## 1. Anchor review (the 2022 baseline)

**Sunoqrot MRS, Saha A, Hosseinzadeh M, Elschot M, Huisman H.** *Artificial
intelligence for prostate MRI: open datasets, available applications, and grand
challenges.* Eur Radiol Exp 2022;6:35. doi:10.1186/s41747-022-00288-8. **FT.**

| Aspect | What the review did |
|---|---|
| Type and method | Narrative review. The datasets were found through the authors' own work in the field plus internet searches. **No systematic search** |
| Datasets | 17, totalling 3,369 cases "including some overlapping cases" (2003–2021) |
| Other content | 7 challenges; 11 commercial products |
| Licences | Not reported |
| Discussed | Reference-standard quality is "disputable"; inclusion criteria are often ambiguous; overlap noted (NCI-ISBI = Prostate-3T + PROSTATE-DIAGNOSIS) |
| **Not covered** | Radiology report text; negative-case definitions across datasets; repeat exams; licences; patient-level split leakage; foundation-model pretraining overlap |

## 2. Other dataset surveys and catalogues

| Record | Read | Relevance |
|---|---|---|
| Hulsen 2019, *Transl Androl Urol*. doi:10.21037/tau.2019.03.01 | AB | Prostate cancer datasets in general (clinical, genomic, imaging), before PI-CAI |
| **Dishner et al. 2024**, *J Magn Reson Imaging*. doi:10.1002/jmri.29101 | FT (prostate table). *Not re-located by the 2026-12-25 check; re-verify the citation* | Survey of all public MRI datasets. Table 8 lists 13 prostate datasets and "3,787 subjects", **adding PI-CAI and PROSTATEx separately even though PI-CAI contains PROSTATEx** |
| Murugesan et al. 2024, *Sci Data*. doi:10.1038/s41597-024-03977-8 | FT | Removed all PROSTATEx patients from PI-CAI to prevent leakage, leaving 1,172 of 1,500 |
| picai_labels README (DIAGNijmegen; grey literature) | FT | 328 PI-CAI cases come from PROSTATEx: "use this dataset exclusively, and not in addition to the ProstateX dataset" |
| Fassia et al. 2024, *Radiol AI*. doi:10.1148/ryai.230138 | AB | Systematic review of 48 segmentation studies |
| Belue et al. 2023, *J Am Coll Radiol*. doi:10.1016/j.jacr.2022.05.022 | AB | 53 prostate AI studies. CLAIM item 15 (reference-standard rationale) unmet in 47%. Proposes adding "disclosure of public dataset usage" to CLAIM |
| Olawuyi 2025 (*J Imaging*); Sumathi 2026 (*Front AI*) | META only | Dataset tables not verified |
| Jiménez-Sánchez et al. 2024, "Copycats", NeurIPS D&B. arXiv 2402.06353 | AB | Re-hosted copies of medical datasets often have vague licences and duplicates |

**Finding:** within PubMed and arXiv, the anchor is the only prostate-specific
dataset survey found.

## 3. Reference standards and negative definitions

| Record | Read | Key point (author-reported) |
|---|---|---|
| **Turkbey et al. 2025**, PI-RADS Steering Committee AI requirements v1.0, *Radiology*. doi:10.1148/radiol.240140 | FT | A negative needs a negative systematic biopsy, or a follow-up MRI with PI-RADS ≤ 2 at **≥ 2 years**. Exclusions must be reported by PI-RADS category. Lists required data labels: sampling method, scanner, field strength, expert PI-RADS |
| **Saha et al. 2024**, PI-CAI, *Lancet Oncol*. doi:10.1016/S1470-2045(24)00220-1 | FT | Hidden-test negatives: ≥ 3 years of follow-up. **Public training negatives have no follow-up confirmation.** The authors admit differential verification bias; 93.4% of exams come from one vendor |
| **Cuocolo et al. (ESUR working group)**, *Eur Radiol* 2027. doi:10.1007/s00330-026-12836-6 | FT | Verification bias is unavoidable in modern practice. Negatives ideally need ≥ 3 years of follow-up. Calls for transparency about ground truth |
| Penzkofer et al. 2021, ESUR/ESUI position paper, *Eur Radiol*. doi:10.1007/s00330-021-08021-6 | FT | AI is "tuned" to the prevalence in its training data. Current datasets exclude several patient groups |
| Pooch et al. 2026, critical appraisal, *Eur Radiol*. doi:10.1007/s00330-026-12915-8 | AB | Spectrum bias, pathway bias and imperfect reference standards can produce near-perfect apparent accuracy |
| Langkilde et al. 2026, *Eur Radiol*. doi:10.1007/s00330-025-12198-5 | AB | Screening data where negatives were verified by systematic biopsy and ≥ 3 years of follow-up |
| Giganti et al. 2025, *Eur Radiol*. doi:10.1007/s00330-024-11323-0 | AB | Negatives assumed for MRI-negative patients who were not biopsied. **A CE-marked product trained on PROSTATEx** |
| Johnson et al. 2026, *Eur Radiol*. doi:10.1007/s00330-025-11865-x | AB | The same model scored AUC 0.86–0.91 against PI-RADS but **0.78 against histopathology** |

**Three different rules for "negative" exist side by side in the literature:**
1. **MRI-negative without biopsy counts as negative.** Used by PI-CAI public
   training labels, PROSTATEx and Giganti 2025.
2. **MRI-negative counts only with follow-up or a systematic biopsy.** Used by
   the Steering Committee, the ESUR group, the PI-CAI hidden test and
   Langkilde 2026.
3. **Biopsied-only cohorts.** Negatives are men who were biopsied and found
   benign or GG1. Used by UCLA and UCSF.

## 4. Leakage, overlap and pretraining contamination

| Record | Read | Key point |
|---|---|---|
| Yagis et al. 2021, *Sci Rep*. doi:10.1038/s41598-021-01681-w | AB | Splitting brain MRI by slice instead of by patient inflated accuracy by 29–55% |
| Tampu et al. 2022, *Sci Data*. doi:10.1038/s41597-022-01618-6 | AB | Improper splitting inflated results by 5–30% accuracy |
| Kapoor & Narayanan 2023, *Patterns*. doi:10.1016/j.patter.2023.100804 | META | A taxonomy of leakage types across machine-learning science |
| **Uddin et al. 2026**, *J Imaging Inform Med*. doi:10.1007/s10278-026-02489-8 | AB | Audit of public brain-tumour MRI datasets. Duplicates between training and test were found in 3 of 4 datasets with fixed splits. **Closest method precedent for a prostate overlap audit** |
| Huang Y et al. 2026, *Front Med*. doi:10.3389/fmed.2026.1955863 | AB | Near-duplicate contamination measurably inflated brain MRI results |
| Uçar et al. 2026, *J Imaging Inform Med*. doi:10.1007/s10278-026-02430-z | AB | A method to detect leakage when patient identifiers are missing |
| Xu, Wu, Ryu 2026, arXiv 2606.10066 (**preprint**) | FT | The only quantitative pretraining-contamination audit of medical VLM benchmarks found. Not prostate. Membership-inference detectors were unreliable |
| Phuntsho et al. 2026, *Artif Intell Rev*. doi:10.1007/s10462-026-11733-0 | FT (§6.3) | Describes four leakage paths for foundation models. Unresolved overlap should be reported "as provenance uncertainty". Only 24.5% of 705 studies had confirmed independent external validation |

**Prostate foundation models trained on public prostate data** (from the
evidence file and the project registry):
- Triad pretrains on PI-CAI, UCLA and PROSTATEx.
- ProFound pretrains on PI-CAI plus TCIA data.
- VoxForge pretrains on UCLA.
- PI-CAI-2B (SCARLET-1) trains on UCSF and UCLA Medical Center data.

**No prostate-specific contamination audit was found.**

## 5. Generalizability and external validation

| Record | Read | Key point |
|---|---|---|
| Kim et al. 2019, *Korean J Radiol*. doi:10.3348/kjr.2019.0025 | AB | 6% of 516 imaging AI studies were externally validated |
| Yu, Mohajer, Eng 2022, *Radiol AI*. doi:10.1148/ryai.210064 | AB | 81% of 86 algorithms performed worse on external data |
| Molière et al. 2025, *Eur Urol Oncol*. doi:10.1016/j.euo.2024.11.001 | AB | About one third of 25 prostate deep-learning studies were externally validated |
| Chung et al. 2026, *Abdom Radiol*. doi:10.1007/s00261-026-05639-2 | AB | Pooled external AUC 0.83 (7 studies) |
| **Pooch et al. 2026**, *Eur Radiol*. doi:10.1007/s00330-026-12324-x | AB | A PI-CAI-trained nnU-Net scored AUC 0.89 internally, **0.68 on PROMIS** and 0.87 on Prostate158 |
| Alqarni et al. 2025, *Phys Med*. doi:10.1016/j.ejmp.2025.105188 | AB | Vendor and field-strength shift hurt segmentation more than shift between datasets |
| Shea et al. 2026, *Med Phys*. doi:10.1002/mp.70614 | AB | No external tests against fusion biopsy or whole-mount pathology found in 30+ PROSTATEx-era studies |
| Netzer 2023; Cassiman 2026; Giganti 2025 | AB | Vendor, scanner and image-quality effects |

## 6. Radiology reports in public datasets

- **Genuine report text or report forms exist only in:**
  - PROSTATE-DIAGNOSIS (XLS reports);
  - PROMIS (MRI report **forms**, by application).
- **Every prostate image–report model found uses private reports:**
  - Bosma 2023 and SCALE 2025;
  - Prost-LM;
  - EmbeddingProstate;
  - CONTEXT-PCa.
- Public-data VLM work uses structured metadata or templated text (MFM-Geom), or
  research reports that have not been released (MedRationale).

## 7. Dataset documentation standards

These are candidate building blocks for R02's suitability framework:
- **Datasheets for Datasets:** Gebru 2021, doi:10.1145/3458723.
- **Data Cards:** Pushkarna 2022.
- **Healthsheet:** Rostamzadeh 2022.
- **FAIR principles:** Wilkinson 2016, doi:10.1038/sdata.2016.18.
- **METRIC framework:** Schwabe 2024, doi:10.1038/s41746-024-01196-4.
- **Reporting checklists:** CLAIM 2024; TRIPOD+AI; STARD-AI.
- **Repository practices:** TCIA (Clark 2013, Prior 2017); NCI IDC (Fedorov 2021).
- **Hidden stratification:** Oakden-Rayner 2020.
- **Best prostate-specific backbone:** the Steering Committee's required data
  labels (Turkbey 2025).

## 8. Inaccessible or not yet verified

| Item | Problem |
|---|---|
| PI-CAI and CHAIMELEON challenge pages | HTTP 403 |
| PI-CAI editorial (Haider 2025) and two *Eur Urol* comments | Not accessed. They may contain methodological critiques; read them before saying none exist |
| Pooch 2026 critical-appraisal paper | Abstract only |
| Several abstract-level records | Marked AB above |
| Embase, Scopus, Web of Science, IEEE Xplore, Google Scholar | **Not searched** |

The full list is in the evidence file, §8.
