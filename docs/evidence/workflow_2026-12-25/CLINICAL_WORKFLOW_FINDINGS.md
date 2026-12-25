# Prostate MRI Clinical Workflow — Verified Clinical Facts (research notes)

Prepared: 2026-12-25 (all sources accessed 2026-12-25 unless stated).
Purpose: source-checked facts for `docs/PROSTATE_MRI_CLINICAL_WORKFLOW.md`. These are not clinical advice.

## Labels

- **VERIFIED**: the statement was checked against the primary source text or abstract during this session. The reference number is given as [n].
- **NEEDS-CARE**: one of the following applies.
  - The statement varies by guideline, region or version.
  - The evidence is weaker or based on consensus.
  - The source could not be read in full during this session. In that case the reason is stated.
- **Evidence levels for AI**: one of PROSPECTIVE, RETROSPECTIVE (single- or multi-centre), CHALLENGE/BENCHMARK, REVIEW, or CONSENSUS.

## Important status notes (read first)

1. **PI-RADS v2.1 (2019) is still the current version.** No PI-RADS v2.2 or v3.0 has been released. [3, 4, 30] (VERIFIED)
   - The PI-RADS Steering Committee has concluded that "a major version transition is not yet appropriate". [30]
   - In 2025 the AJR published a Point/Counterpoint debate on updating PI-RADS. [31]
   - A "PI-RADS pathway 2026" position statement is described as *upcoming*. It is expected to add a risk-based approach that combines MRI, PSA density and clinical history. It is **not** a new scoring version. Do not describe it as published PI-RADS v3. (NEEDS-CARE)
2. **The ACR PI-RADS v2.1 PDF could not be fetched.** The ACR URL redirected to a CMS login page.
   - The v2.1 details below were checked against two sources instead:
     - the open-access PI-RADS v2 publication (Weinreb 2016, full text) [2];
     - the open-access v2.1 review by Scott et al. 2021 (SAJR, full text) [5], which reproduces the v2.1 tables from Turkbey 2019 [3] and the ACR document [4].
   - The Turkbey 2019 abstract was verified [3]. Its full text is paywalled.
   - Statements that rely only on [5] are marked as such.
3. **Error found in Scott et al. 2021, Table 6** (one of the figure-source papers for this project) [5]:
   - Table 6 lists "T2 score 3 + DWI ≤4 → overall 4".
   - Its own text, and PI-RADS v2.1, say **T2W 3 + DWI ≤4 → PI-RADS 3**. T2W 3 + DWI 5 → PI-RADS 4.
   - If this table is reused, correct it and note the correction.
4. **The guideline editions used are newer than those named in the brief.** Use these:
   - **EAU-EANM-ESTRO-ESUR-ISUP-SIOG Guidelines, 2026 edition** (presented at EAU Congress London 2026) [10]. The text was read directly from uroweb.org.
   - **AUA/SUO Early Detection guideline, 2023** (Parts I and II) [11, 12], plus the **2026 amendment** [13].
     - The amendment's abstract says it revised the evidence strength for MRI in biopsy-naive men and for biopsy technique, and revised the ASAP recommendations.
     - The exact new wording could not be read because the text is paywalled. The 2023 wording is quoted below and marked NEEDS-CARE where the amendment may have changed it.

---

## Stage 1 — Clinical risk assessment

### What the clinical team does

A primary-care doctor or urologist takes several steps before any MRI.

- They discuss screening using shared decision-making (SDM).
- They measure PSA and repeat it if it is newly raised.
- They may examine the prostate by digital rectal examination (DRE).
- They consider age, ancestry, family history, germline mutations and life expectancy.
- They may use a risk calculator or a secondary biomarker.
- They decide whether the man needs MRI and/or biopsy.

### Information involved

PSA (total, free %), PSA history, DRE, age, Black ancestry, family history, BRCA2 and other germline variants, prior biopsy, prostate volume and PSA density (PSAD), biomarkers (4Kscore, PHI, Stockholm3, urine tests), medications (for example 5-alpha-reductase inhibitors), and life expectancy.

### Verified statements

| # | Statement | Label | Source |
|---|---|---|---|
| 1.1 | AUA: PSA should be the **first screening test** (Strong; Grade A). A newly raised PSA should be **repeated** before biomarkers, imaging or biopsy (Expert Opinion). On retesting, 25–40% of raised PSAs return to normal. | VERIFIED | [11] |
| 1.2 | AUA: clinicians *may* offer a baseline PSA at 45–50 y (Conditional). They *should* offer screening from 40–45 y to people at higher risk: Black ancestry, germline mutations, strong family history (Strong). They *should* offer regular screening every 2–4 y at 50–69 y (Strong; Grade A). | VERIFIED | [11] |
| 1.3 | EAU 2026: offer early PSA testing to well-informed men at higher risk. This means men from 50 y; from 45 y with a family history of PCa before age 60; from 45 y if of African descent; and from 40 y if they carry BRCA2 (Strong). Use risk-adapted follow-up (PSA >1 ng/mL at 40 y or >2 ng/mL at 60 y → 2-year interval). | VERIFIED | [10] |
| 1.4 | No single "abnormal" PSA cut-off is agreed. 4 ng/mL comes from early studies and 3 ng/mL from ERSPC. Age-specific thresholds often quoted are 2.5 / 3.5 / 4.5 / 6.5 ng/mL for men in their 40s / 50s / 60s / 70s. | VERIFIED (AUA text); NEEDS-CARE (regional variation) | [11] |
| 1.5 | AUA: DRE *may* be used alongside PSA (Conditional; Grade C). DRE should not be used alone for screening. | VERIFIED | [11] |
| 1.6 | AUA: validated risk calculators *may* inform SDM (Conditional; Grade B). Examples: PCPT v2, ERSPC (which can include the MRI PI-RADS score), PBCG, Chun. | VERIFIED | [11] |
| 1.7 | EAU 2026: in asymptomatic men with PSA 3–20 ng/mL, decide on biopsy using **MRI** (Strong), **or** a risk calculator calibrated to the local prevalence (Weak), **or** an extra serum/urine biomarker (Weak). If PSA is 3–10 ng/mL, repeat PSA first (Weak). | VERIFIED | [10] |
| 1.8 | EAU 2026: risk calculators show **miscalibration** when used in populations whose prevalence differs from the population they were built on. EAU Table 5.4 lists calculators validated externally at least 5 times. Pre-MRI aggregated AUCs are roughly 0.69–0.78; for example PBCG 0.70, PCPTRC 2.0 0.69, ERSPC RPCRC-RC3 0.78. | VERIFIED | [10] |
| 1.9 | **MRI as a triage test before biopsy.** | VERIFIED; NEEDS-CARE (guideline strength differs) | [6, 7, 8, 9, 10, 12] |
| | - PROMIS: mpMRI sensitivity 93%, specificity 41% for csPCa; TRUS biopsy sensitivity 48%; about 27% of men could avoid biopsy. | | [6] |
| | - PRECISION: MRI ± targeted biopsy found csPCa in 38% vs 26% with TRUS biopsy; 28% of men in the MRI arm avoided biopsy; 13 points fewer insignificant cancers. | | [7] |
| | - MRI-FIRST: systematic and targeted biopsy found similar amounts of ISUP ≥2 cancer (29.9% vs 32.3%); combining them found the most. | | [8] |
| | - STHLM3-MRI (screening setting): non-inferior detection of csPCa and fewer insignificant cancers (4% vs 12%). | | [9] |
| 1.10 | **Guidelines disagree on how strongly to recommend MRI before a first biopsy.** | NEEDS-CARE | [10, 12, 13] |
| | - EAU 2026 says "Perform MRI before prostate biopsy in male patients with suspected organ-confined disease" (**Strong**). | | [10] |
| | - AUA 2023 Statement 13 says clinicians "**may** use MRI prior to initial biopsy" (Conditional; Grade B) and that MRI "cannot be regarded as the standard approach based on the currently available evidence". | | [12] |
| | - The AUA 2026 amendment revised the strength of evidence for MRI in biopsy-naive men. Its final wording was not verified here. | | [13] |
| | - Both guidelines say MRI should **not** be used as the first screening test. EAU: "Do not use MRI as an initial screening tool" (Strong). | | [10] |
| 1.11 | PI-RADS asks the radiologist to have the recent PSA and PSA history, prior biopsy results, DRE findings, medications (especially hormonal), and history of infection, surgery, radiotherapy and family history. | VERIFIED | [2, 5] |

### Where AI is proposed (Stage 1)

- Machine-learning risk models that combine clinical variables with MRI. EAU lists post-MRI calculators with AUC of about 0.82–0.86 [10]. (REVIEW/GUIDELINE)
- A known limitation is calibration drift across populations [10].

---

## Stage 2 — MRI acquisition and quality assessment

### What the team does

- A radiologist or radiographer chooses the protocol (mpMRI or bpMRI) and prepares the patient.
- They scan at 1.5 T or 3 T and check image quality.
- They repeat sequences that fail. PI-RADS says that if a sequence is compromised by motion, "measures should be taken to rectify the problem and the sequence should be repeated" [2].
- They may score quality with PI-QUAL.

### Information involved

- **T2-weighted (T2W)**: anatomy.
- **Diffusion-weighted imaging (DWI)** and the **ADC map**: cellularity.
- **High-b-value DWI**.
- **Dynamic contrast-enhanced (DCE)** T1: blood flow; needs gadolinium.
- Large-field-of-view T1/T2 for lymph nodes and bone.
- DICOM acquisition parameters.

### Verified statements

| # | Statement | Label | Source |
|---|---|---|---|
| 2.1 | Both **1.5 T and 3 T** "can provide adequate and reliable diagnostic exams" when parameters are optimised. Most Steering Committee members prefer 3 T. 1.5 T may be preferred for some implanted devices. | VERIFIED | [2, 5] |
| 2.2 | **Endorectal coil (ERC):** increases SNR at any field strength. Its downsides are cost, time, gland deformation, artefacts and patient discomfort. It is optional. With some older 1.5 T systems it was considered indispensable for staging-quality images. | VERIFIED (v2 text) | [2] |
| 2.3 | **T2W specification** (v2; retained in v2.1): slice thickness 3 mm with no gap; FOV usually 12–20 cm; in-plane ≤0.7 mm (phase) × ≤0.4 mm (frequency). v2.1 requires axial T2W **plus at least one orthogonal plane** (sagittal and/or coronal). | VERIFIED | [2, 5] |
| 2.4 | **DWI specification:** free-breathing spin-echo EPI with fat suppression; TE ≤90 ms; TR ≥3000 ms; slice thickness ≤4 mm with no gap; FOV 16–22 cm; in-plane ≤2.5 mm. | VERIFIED (v2 text) | [2] |
| 2.5 | **b-values (v2.1):** low b = 0–100 s/mm² (50–100 preferred); intermediate b = 800–1000 s/mm²; optional extra b-values between 100 and 1000. The **high b-value set (≥1400 s/mm²) is required**. It can be acquired separately or *calculated* (extrapolated) from the lower b-values. The ADC map is computed from the low and intermediate b-values, not from the high b. | VERIFIED | [2, 3, 5] |
| 2.6 | **DCE (v2):** 3D T1 gradient-echo; in-plane ≤2 mm × ≤2 mm; temporal resolution ≤15 s (v2 said <7 s preferred); total observation ≥2 min; 0.1 mmol/kg gadolinium-based contrast at 2–3 mL/s. v2.1 keeps temporal resolution at **≤15 s** and prefers 3D acquisition. | VERIFIED (v2); NEEDS-CARE (whether v2.1 kept the "<7 s preferred" wording was not confirmed from the ACR text) | [2, 5] |
| 2.7 | **Patient preparation:** "At present, there is no consensus" (PI-RADS). | VERIFIED | [2, 5] |
| | - Antispasmodic (glucagon, butylscopolamine, hyoscyamine) "may be beneficial in some patients". | | |
| | - Empty the rectum before the scan; a mini-enema may help DWI but can increase peristalsis. | | |
| | - Some recommend 3 days without ejaculation to distend the seminal vesicles, but the benefit is "not firmly established". | | |
| | - After biopsy, wait at least 6 weeks before MRI for staging, because of haemorrhage. | | |
| 2.8 | **mpMRI vs bpMRI:** | VERIFIED; NEEDS-CARE (still evolving) | [3, 5, 10, 14, 32] |
| | - PI-RADS v2.1 says bpMRI (T2W + DWI, no contrast) should be reserved for selected indications. | | [3, 5, 32] |
| | - Without DCE, a PZ lesion with DWI score 3 cannot be upgraded. This leads to more PI-RADS 3 and fewer PI-RADS 4 results. | | |
| | - mpMRI is preferred, for example, in patients with hip implants. | | |
| | - **PRIME trial (JAMA 2025; prospective, 22 centres, 490 men):** bpMRI was non-inferior to mpMRI for csPCa (29.2% vs 29.6%). The condition is that image quality is adequate; central QC found 99% of scans adequate. | | [14] |
| | - EAU 2026: bpMRI only "if certain prerequisites such as high-quality imaging, expert interpretation quality, and availability of patient recall are mandated". | | [10] |
| 2.9 | **PI-QUAL v1 (2020):** | VERIFIED | [15] |
| | - A 1–5 Likert score for the whole mpMRI study. 1 = no sequence of diagnostic quality; 5 = every sequence independently of optimal quality. | | |
| | - Developed on 58 scans from the PRECISION trial. 95% scored PI-QUAL ≥3. Diagnostic quality was reached by 95% of T2W, 79% of DWI and 66% of DCE series. | | |
| 2.10 | **PI-QUAL v2 (2024):** | VERIFIED (abstract) | [16] |
| | - A **simplified 3-point scale** that applies to MRI **with or without** contrast (mpMRI and bpMRI). | | |
| | - It focuses on "critical technical and qualitative image parameters" and "emphasises T2-WI and DWI". | | |
| | - Category names (commonly "inadequate / acceptable / optimal") were not checked against the full text. | NEEDS-CARE | |
| 2.11 | EAU 2026: "Adhere to PI-RADS guidelines for MRI acquisition and interpretation" and discuss MRI results in multidisciplinary meetings with pathology feedback (Strong). PI-QUAL "provides simple criteria to assess image quality and decides when to repeat the examination". | VERIFIED | [10] |
| 2.12 | ESUR/ESUI consensus (de Rooij 2020) set minimum standards for image quality, reader training and quality assurance. Only the citation was verified (no abstract). The details were not verified. | NEEDS-CARE | [17] |

### Where AI is proposed (Stage 2)

- **Automated image-quality assessment.** Alis 2023 is a retrospective study on PI-CAI bpMRI with 500 development and 100 test cases. Agreement with the expert consensus was κ 0.42 for T2W and 0.61 for ADC, similar to less-experienced readers. (RETROSPECTIVE) [18]
- **Review of AI for quality and interpretation:** Kim 2023 (REVIEW) [19].
- **AI-accelerated (deep-learning reconstruction) prostate MRI.** A systematic review found shorter scan times without loss of image quality. (REVIEW of mostly retrospective or small prospective studies) [20]

---

## Stage 3 — Anatomical assessment

### What the radiologist does

- Identify the zones and the base, mid-gland and apex.
- Recognise benign prostatic hyperplasia (BPH), cysts and post-biopsy haemorrhage.
- Assess the seminal vesicles (SV), the neurovascular bundles (NVB) and the capsule.
- Map findings to the PI-RADS sector map.

### Verified statements

| # | Statement | Label | Source |
|---|---|---|---|
| 3.1 | Zones (PI-RADS v2 text): | VERIFIED | [2] |
| | - The **TZ** surrounds the urethra above the verumontanum and contains ~5% of glandular tissue. | | |
| | - The **CZ** surrounds the ejaculatory ducts and contains ~20%. | | |
| | - The **PZ** contains 70–80%. | | |
| | - The **AFMS** contains no glandular tissue. | | |
| | - With BPH, the TZ takes up a growing share of gland volume. | | |
| | - About 70–75% of cancers arise in the PZ and 20–30% in the TZ. CZ cancers are uncommon. | | |
| 3.2 | **Sector map (v2.1): 41 sectors** = 38 prostate (19 per side) + 2 seminal vesicles + 1 external urethral sphincter. v2 had 39 sectors (36 prostate). v2.1 added the left and right posteromedial PZ sectors at the base. | VERIFIED ([5]); v2 count verified ([2]) | [2, 5] |
| 3.3 | **CZ:** symmetric, low T2 signal at the base around the ejaculatory ducts. It can be asymmetric in a minority of men; Scott quotes 18%. CZ cancers are rare (~5% per Scott) but tend to be aggressive. | VERIFIED (as reported by [5]); NEEDS-CARE (the percentages come from secondary literature) | [5] |
| 3.4 | **AFMS:** normally symmetric and low in signal on all sequences. Cancer does not start there; it spreads into it from the PZ or TZ. | VERIFIED | [5] |
| 3.5 | **BPH in v2.1:** | VERIFIED | [3, 5] |
| | - A typical, completely encapsulated nodule is now **T2W score 1** (it was 2). | | |
| | - Atypical or mostly encapsulated nodules, or homogeneous mildly hypointense areas between nodules, are T2W 2. | | |
| | - An "extruded" BPH nodule in the PZ can mimic a PZ lesion. | | |
| 3.6 | Other PZ pitfalls: prostatitis, post-biopsy haemorrhage, NVB contact, and normal CZ. PI-RADS recommends the same plane angle, location and slice thickness across T2W, DWI and DCE so images can be scrolled together. | VERIFIED | [2, 5] |
| 3.7 | **Seminal vesicles:** a normal SV is fluid-filled and bright on T2. Asymmetric loss of that brightness suggests invasion. The NVB runs posterolaterally; asymmetry or thickening is an EPE sign. | VERIFIED | [2, 5] |

### Where AI is proposed (Stage 3)

- Automatic segmentation of the gland and zones (TZ and PZ), which is needed for volume, sector mapping and AI lesion detection.
- Retrospective example: Salvaggio 2022 (ENet; Dice 0.90 vs manual; median-lobe enlargement cases) [21]. (RETROSPECTIVE)

---

## Stage 4 — Quantitative measurements

### Verified statements

| # | Statement | Label | Source |
|---|---|---|---|
| 4.1 | PI-RADS says gland volume "should always be reported". It can be measured by manual or automated segmentation, or by the prolate-ellipsoid formula: **AP × transverse × longitudinal (craniocaudal) × 0.52**. | VERIFIED | [2] |
| 4.2 | **v2.1 clarifies the measurement planes:** | VERIFIED | [3, 5] |
| | - Maximum **AP** and **longitudinal** diameters on the **mid-sagittal T2W** image. | | |
| | - Maximum **transverse** diameter on the **axial T2W** image. | | |
| 4.3 | 0.52 ≈ π/6 (0.5236). | VERIFIED (arithmetic) | — |
| 4.4 | **PSA density** = PSA (ng/mL) ÷ gland volume (mL or cc). PI-RADS mentions PSAD as a use of volume. PSAD is **not** part of the PI-RADS category: the "assessment category should be based on mpMRI findings only and should not incorporate other factors such as serum PSA". | VERIFIED | [2] |
| 4.5 | **PSAD thresholds depend on the guideline and the context.** | VERIFIED; NEEDS-CARE (guideline-dependent) | [10, 12, 22] |
| | - EAU 2026 uses <0.10, 0.10–0.15, 0.15–0.20 and >0.20 ng/mL/cc in its risk-adapted matrix (Table 5.5). This is based on Schoots 2021, a meta-analysis of more than 3000 biopsy-naive men. | | [10, 22] |
| | - EAU 2026: omit biopsy if PI-RADS ≤2 **and** PSAD <0.20 with no family history (Weak). | | [10] |
| | - EAU 2026: omit biopsy if PI-RADS 3 **and** PSAD <0.10 with no family history (Weak). | | [10] |
| | - EAU text: PSAD <0.09 was linked to only ~4% csPCa. The risk of ISUP ≥2 cancer is "as high as 27–40%" when MRI is negative but PSAD is >0.15–0.20. | | [10] |
| | - AUA 2023 (repeat biopsy) cites PSAD >0.15 as a risk factor after a negative biopsy and a negative MRI. | | [12] |
| | - So **0.15** is the classic threshold and **0.20** is the EAU threshold for skipping biopsy after a negative MRI. | | |
| 4.6 | Volume-method variability: | VERIFIED | [10, 21] |
| | - EAU 2026 notes that volume estimation is not standardised. One study found ellipsoid and planimetry methods were both reproducible (ICC >0.90). | | [10] |
| | - TRUS volumes were on average 8% smaller than MRI volumes. MRI volume correlated better with the prostatectomy specimen. | | [10] |
| | - The ellipsoid formula can overestimate volume when the median lobe is enlarged. | | [21] |
| 4.7 | **Lesion size rules (v2.1):** | VERIFIED | [2, 3, 5] |
| | - Report the largest dimension on an **axial** image. If the largest dimension is in another plane, report that as well. | | |
| | - **PZ lesions are measured on ADC; TZ lesions on T2W.** If that sequence is compromised, use the sequence that shows the lesion best. | | |
| | - MRI tends to **underestimate** tumour size compared with histology. | | |
| | - Report up to 4 lesions scoring 3–5 and identify the **index lesion**. The index lesion is the one with the highest category; if tied, the one with EPE; otherwise the largest. | | |
| 4.8 | **ADC numbers:** | VERIFIED (v2 text); NEEDS-CARE (vendor and b-value dependent; not used for scoring) | [2, 10] |
| | - PI-RADS v2 notes that ADC values below about **750–900 µm²/s** in the PZ may help separate cancer from benign tissue. | | [2] |
| | - ADC varies with vendor and b-value, so **visual (qualitative) assessment is primary**. | | [2] |
| | - EAU 2026: quantitative thresholds are still hard to use widely because of variation between scanners and protocols. | | [10] |
| 4.9 | PRECISE v2 (active surveillance): measure PI-RADS/Likert ≥3 lesions **on T2W** and report them pictorially. There was **no consensus on how to measure tumour size**. This differs from the PI-RADS rule of ADC for PZ lesions. | VERIFIED; NEEDS-CARE (guideline-dependent) | [23] |

### Where AI is proposed (Stage 4)

- Automatic gland volume and PSAD from segmentation [21] (RETROSPECTIVE). AI segmentation is also discussed in the reviews [19, 24].
- Lesion volume and tracking over time for active surveillance [24] (REVIEW, 2026).

---

## Stage 5 — Lesion detection and characterisation

### Verified statements

| # | Statement | Label | Source |
|---|---|---|---|
| 5.1 | **Dominant sequence:** DWI (with ADC and high-b) for the **PZ**; T2W for the **TZ**. DCE has a secondary role. This "dominant sequence" idea was introduced in v2 and kept in v2.1. | VERIFIED | [2, 3, 5] |
| 5.2 | **PZ scoring:** | VERIFIED | [3, 5] |
| | - DWI 1 → PI-RADS 1; DWI 2 → 2; DWI 4 → 4; DWI 5 → 5. | | |
| | - DWI 3 with **DCE negative → PI-RADS 3**. | | |
| | - DWI 3 with **DCE positive → PI-RADS 4**. This "DCE upgrade" is the only role DCE plays in the overall category. | | |
| | - DCE-positive means focal enhancement, earlier than or at the same time as normal tissue, that matches a suspicious T2W/DWI finding. | | |
| 5.3 | **TZ scoring (changed in v2.1):** | VERIFIED | [3, 5] |
| | - T2W 1 → 1. | | |
| | - T2W 2 with DWI ≤3 → 2; **T2W 2 with DWI ≥4 → 3** (new in v2.1). | | |
| | - T2W 3 with DWI ≤4 → 3; **T2W 3 with DWI 5 → 4**. | | |
| | - T2W 4 → 4; T2W 5 → 5. | | |
| | - DCE plays **no** role in the TZ. | | |
| 5.4 | **DWI score definitions (v2.1):** | VERIFIED; NEEDS-CARE (the size cut-off wording is "<1.5 cm" for 4 and "≥1.5 cm" for 5; Scott's table says "≤1.5" for score 4) | [3, 5] |
| | - Score 2: linear or wedge-shaped hypointensity on ADC and/or linear/wedge hyperintensity on high-b. | | |
| | - Score 3: focal, mild to moderate hypointensity on ADC and/or mild hyperintensity on high-b. It "may be markedly hypointense on ADC or markedly hyperintense on high b-value DWI, but not both". | | |
| | - Score 4: focal, markedly abnormal on **both** ADC and high-b, **<1.5 cm**. | | |
| | - Score 5: the same as 4 but **≥1.5 cm** or with definite EPE or invasive behaviour. | | |
| 5.5 | **TZ T2W 4 and 5:** lenticular or non-circumscribed, homogeneous, moderately hypointense. Score 4 if <1.5 cm; score 5 if ≥1.5 cm or with EPE or invasive behaviour. | VERIFIED | [3, 5] |
| 5.6 | **EPE signs:** | VERIFIED; NEEDS-CARE (thresholds for capsular-contact length vary: v2 lexicon ">1 cm"; Scott "10–20 mm") | [2, 5] |
| | - Asymmetry or invasion of the neurovascular bundles. | | |
| | - Bulging or irregular prostatic contour. | | |
| | - Obliterated rectoprostatic angle. | | |
| | - Tumour–capsule contact length greater than about 1 cm (v2 lexicon says ">1 cm"; Scott says 10–20 mm). | | |
| | - Frank breach of the capsule. | | |
| | - Bladder neck invasion. | | |
| | - SV invasion. | | |
| 5.7 | MRI detects intermediate- to high-grade cancers of **≥0.5 cc**, depending on where they are. Small or low-grade cancers can be missed. | VERIFIED (v2 text) | [2] |
| 5.8 | EAU 2026: most MRI–histology studies link MRI visibility with aggressiveness. Cribriform and intraductal patterns were visible on MRI in >95% of cases in larger series. | VERIFIED | [10] |

### Where AI is proposed (Stage 5)

- **PI-CAI (Saha et al., Lancet Oncol 2024)** [25]. Evidence level: CHALLENGE/BENCHMARK plus a paired retrospective reader study; this is *not* a prospective clinical trial.
  - International confirmatory study with 10,207 examinations; the AI was tested on 1000 cases.
  - On 400 cases with 62 radiologists, AI AUROC was **0.91 vs 0.86** for radiologists.
  - At the same specificity, AI detected 6.8% more GG ≥2 cancers.
  - Non-inferiority was **not** shown against the historical multidisciplinary standard-of-care readings.
- **Sushentsev 2022 systematic review** [26] (REVIEW): fully automated deep learning vs semi-automated machine learning for csPCa. There was substantial heterogeneity and few studies were of high quality.
- **EAU 2026** [10] (GUIDELINE): AI as a standalone tool has given "excellent results … and can even outperform experienced human readers". However, performance falls on different vendors or protocols, and "only a few AI systems" have been tested prospectively.

---

## Stage 6 — Clinical interpretation and PI-RADS assessment

### Verified statements

| # | Statement | Label | Source |
|---|---|---|---|
| 6.1 | **PI-RADS categories:** | VERIFIED | [2, 3] |
| | - 1 = **very low** (csPCa highly unlikely). | | |
| | - 2 = **low** (unlikely). | | |
| | - 3 = **intermediate** (equivocal). | | |
| | - 4 = **high** (likely). | | |
| | - 5 = **very high** (highly likely). | | |
| 6.2 | The category reflects **MRI findings only**, not PSA, DRE or history. PI-RADS itself does **not** give management rules. It notes biopsy "should be considered for PI-RADS 4 or 5, but not for PI-RADS 1 or 2", and that for 2–3 the decision depends on other factors. | VERIFIED (v2 text) | [2] |
| 6.3 | **PI-RADS definition of csPCa (v2):** on pathology, Gleason score ≥7 (including 3+4 with a prominent but not predominant pattern 4), and/or volume ≥0.5 cc, and/or EPE. PI-RADS also says "there is no universal agreement" on the definition. Whether v2.1 kept this exact wording was not verified. | VERIFIED (v2); NEEDS-CARE (v2.1) | [2] |
| 6.4 | **Cancer detection rates by category, PI-RADS v2.1** (Oerther 2022 meta-analysis; 17 studies; csPCa) [27]: | VERIFIED | [27] |
| | - Lesion level: 1 = 2%; 2 = 4%; 3 = 20%; 4 = 52%; 5 = 89%. | | |
| | - Patient level: 1 = 6%; 2 = 9%; 3 = 16%; 4 = 59%; 5 = 85%. | | |
| | - No systematic difference between PZ and TZ. | | |
| 6.5 | **Mazzone 2021 meta-analysis, PI-RADS v2** (56 studies; 16,537 men): | VERIFIED | [28] |
| | - PPV for csPCa: PI-RADS 3 = **13%**; PI-RADS 4 = **40%**; PI-RADS 5 = **69%**. | | |
| | - PPV of a suspicious MRI overall was 40%, with large heterogeneity. | | |
| | - PPV was higher in biopsy-naive men (42%) than after a prior negative biopsy (32%). | | |
| 6.6 | **AUA 2023 pooled data** (23 studies, versions 1–2.1), csPCa detection: PI-RADS 1–2 = 7%; 3 = 11%; 4 = 37%; 5 = 70%. | VERIFIED | [12] |
| 6.7 | **Variation between centres:** across 26 US centres, PPV was 35% for PI-RADS ≥3 and 49% for PI-RADS ≥4. The interquartile range of PPV between centres was 27–48%. | VERIFIED | [29] |
| 6.8 | **Agreement between readers:** | VERIFIED | [10, 33, 34] |
| | - PI-RADS v2 pooled κ = 0.61, which is moderate to substantial [33]. | | |
| | - PI-RADS v2.1 pooled κ = 0.65 for the whole gland and 0.62 for the TZ. Reader experience (<5 vs ≥5 years) explained the heterogeneity [34]. | | |
| | - EAU 2026: inter-reader reproducibility "remains moderate at best" [10]. | | |
| 6.9 | Detection rates are **positive predictive values**. They depend on how common csPCa is in the population scanned, so they cannot be moved directly from one population to another. | VERIFIED | [10, 28] |

### Where AI is proposed (Stage 6)

- PI-CAI [25]; EAU 2026 [10]; systematic reviews [26].
- AI as a second reader or "concurrent reader" to reduce variability between readers. This is still mostly retrospective.

---

## Stage 7 — Reporting and evidence verification

### Verified statements

| # | Statement | Label | Source |
|---|---|---|---|
| 7.1 | **Report contents required or recommended by PI-RADS v2/v2.1:** | VERIFIED; NEEDS-CARE (a single official ACR "minimum report" checklist was not read in the ACR PDF; items are taken from the v2 text and [5]) | [2, 3, 5] |
| | - Gland volume, with PSAD optional. | | |
| | - Up to 4 lesions with category 3–5, each with location on the **sector map**, size (with sequence and image number), and per-sequence scores. | | |
| | - The index lesion. | | |
| | - EPE, SV involvement and NVB involvement. | | |
| | - Lymph nodes (FOV should reach the aortic bifurcation) and bone findings. | | |
| | - Benign findings when relevant. | | |
| | - The overall assessment category. | | |
| 7.2 | PI-RADS provides a **standardised lexicon**. Examples: "abuts/bulges capsule", "broad-based contact", "rectoprostatic angle", "lenticular", "encapsulated". | VERIFIED | [2] |
| 7.3 | EAU 2026: discuss MRI results in **multidisciplinary meetings with pathological feedback** (Strong). Certification, audit and peer-review programmes are being developed in Europe. | VERIFIED | [10] |
| 7.4 | AUA: "Radiologists should utilize PI-RADS in the reporting of mpMRI" (Moderate; Grade C). Interpret scores in light of local experience. | VERIFIED | [12] |
| 7.5 | **Quality assurance ideas:** | NEEDS-CARE (consensus-based, not trial-proven) | [10, 15, 16, 17, 35] |
| | - Audit of PI-RADS-category PPV against biopsy results. | | [10, 35] |
| | - Double reading. | | [17, 35] |
| | - PI-QUAL scoring. | | [15, 16] |
| | - Feedback from pathology. | | [10, 35] |
| | - Reader training and certification. | | [17, 35] |
| | The PI-RADS Steering Committee status update [35] discusses quality assurance, reader training and joint working in the MDT. | | |
| 7.6 | **Active surveillance follow-up reports use PRECISE, not PI-RADS:** | VERIFIED | [23, 36] |
| | - PRECISE v2 (2024): the scan must meet a minimum quality or be scored "X". | | |
| | - Compare the scan with both the baseline and the previous scan. | | |
| | - PRECISE 3 is split into 3-V (visible) and 3-NonV (not visible). | | |
| | - PRECISE 5 means progression to ≥T3a. | | |

### Where AI is proposed (Stage 7)

- Structured-report generation and checking reports for consistency between findings and scores. This is an emerging area with very little clinical evidence, so treat it as a research gap.
- AI in longitudinal surveillance aligned with PRECISE v2 [24] (REVIEW).

---

## Stage 8 — Clinical decisions, biopsy, pathology and follow-up

### Verified statements

| # | Statement | Label | Source |
|---|---|---|---|
| 8.1 | **EAU 2026 biopsy rules:** | VERIFIED; NEEDS-CARE (EAU vs AUA differ) | [10] |
| | - "Combine targeted biopsy with perilesional sampling when MRI is positive (i.e. **PI-RADS ≥4**)" (Weak). | | |
| | - **PI-RADS 3:** omit biopsy if suspicion is very low (PSAD <0.10, no family history). Otherwise consider targeted biopsy with perilesional sampling (Weak). | | |
| | - **PI-RADS ≤2:** omit biopsy and monitor PSA if PSAD <0.20 and there is no family history (Weak). | | |
| | - Note: EAU now uses **perilesional or regional** sampling rather than full systematic biopsy. | | |
| 8.2 | **AUA 2023 biopsy rules:** | VERIFIED (2023 text); NEEDS-CARE (2026 amendment updated Statement 16 on systematic biopsy) | [12, 13] |
| | - An abnormal MRI is **PI-RADS 3–5**, though "some clinicians may opt to limit an abnormal MRI to PI-RADS 4 to 5". | | |
| | - With a suspicious lesion: targeted biopsy **should** be done (Moderate), and systematic biopsy **may** be added (Conditional). | | |
| | - **Negative MRI but elevated risk → systematic biopsy** (Moderate). The NPV of a negative MRI (PI-RADS 1–2) was 91% in biopsy-naive men. | | |
| | - At least 2 cores per target (Moderate). | | |
| 8.3 | **Targeting techniques:** cognitive, MRI–ultrasound software fusion, and in-bore MRI. | VERIFIED | [10, 12] |
| | - EAU: all three are acceptable (Weak). | | [10] |
| | - AUA: fusion software *may* be used. Most studies, including an RCT, show similar detection across the three; one RCT favoured software fusion. Operators using cognitive targeting only need advanced MRI training. | | [12] |
| 8.4 | **Biopsy route — the guidelines disagree.** | NEEDS-CARE | [10, 12, 13] |
| | - EAU 2026: "Perform prostate biopsy using the **transperineal** approach due to the low risk of infectious complications and better antibiotic stewardship" (**Strong**). If transrectal, use povidone-iodine rectal cleansing and targeted or augmented prophylaxis. | | [10] |
| | - AUA 2023: clinicians "may use either a transrectal or transperineal" route (Conditional; Grade C). | | [12] |
| | - The AUA 2026 amendment upgraded this statement's evidence level to Grade B. This is reported by a secondary news source and the new wording was not verified. | | [13] |
| 8.5 | **ISUP 2014 Grade Groups:** | VERIFIED | [37] |
| | - GG1 = Gleason ≤6. | | |
| | - GG2 = 3+4 = 7. | | |
| | - GG3 = 4+3 = 7. | | |
| | - GG4 = 8 (4+4, 3+5, 5+3). | | |
| | - GG5 = 9–10. | | |
| | - The 2014 conference also ruled that cribriform glands are pattern 4. | | |
| 8.6 | **ISUP 2019 update:** report the quantity of pattern 4/5; report invasive cribriform carcinoma; **incorporate intraductal carcinoma into grading**; grade systematic and MRI-targeted biopsies per lesion or in aggregate. | VERIFIED (abstract); NEEDS-CARE (GUPS disagrees) | [38, 39] |
| | - The parallel GUPS 2019 white paper **disagrees** on some points. For example, GUPS does not grade intraductal carcinoma. | | [39] |
| 8.7 | **"Clinically significant" cancer has several definitions.** | VERIFIED; NEEDS-CARE (definitions differ) | [2, 6, 7, 8, 9, 10, 11, 12, 25] |
| | - Most modern guidelines and trials, and PI-CAI, use **ISUP GG ≥2** (AUA, EAU, PRECISION, MRI-FIRST, PI-CAI). | | |
| | - PROMIS used **Gleason ≥4+3 or maximum cancer core length ≥6 mm**. | | [6] |
| | - STHLM3-MRI used Gleason ≥7. | | [9] |
| | - PI-RADS v2 adds volume ≥0.5 cc and/or EPE. | | [2] |
| | - AI papers must state which definition they use. | | |
| 8.8 | **Active surveillance (AS):** | VERIFIED (statements as quoted); NEEDS-CARE (eligibility criteria not re-verified here) | [12, 23] |
| | - AUA: AS is the preferred management for low-risk cancer. Patients should be told before biopsy that a cancer suitable for monitoring may be found. | | [12] |
| | - In AUA data, GG1 made up 44% of positive initial biopsies and 61% of positive repeat biopsies. | | [12] |
| | - Follow-up MRI in AS is reported with **PRECISE** (v1 2016 [36]; v2 2024 [23]). Scores run from 1–5: likelihood of radiological progression. | | [23, 36] |
| 8.9 | **Prostatectomy pathology as the reference:** whole-mount radical prostatectomy is the most complete reference, but only men who have surgery get it, which causes **verification bias**. | NEEDS-CARE (conceptual; supported by the trial designs cited, not a single guideline statement) | [6, 25] |
| | - PROMIS used template mapping biopsy for all men as the reference [6]. | | [6] |
| | - PI-CAI used histopathology **plus ≥3 years of follow-up** [25]. | | [25] |
| 8.10 | **After a negative biopsy (AUA):** do not stop screening because of one negative biopsy (Strong). Get an MRI before any repeat biopsy if none was done before (Strong). Use risk tools that account for the prior negative biopsy (Strong). | VERIFIED | [12] |
| 8.11 | **Staging (EAU 2026):** use the pre-biopsy MRI for local staging (Weak). For unfavourable intermediate- or high-risk disease, use PSMA PET/CT if available. | VERIFIED | [10] |

### Where AI is proposed (Stage 8)

- AI-assisted biopsy targeting and fusion registration (early-stage evidence).
- AI pathology grading, discussed at ISUP 2019 [38].
- AI for longitudinal AS monitoring [24] (REVIEW).
- Prospective outcome evidence is lacking.

---

## Summary: AI evidence map

| Stage | Example | Evidence level |
|---|---|---|
| 1 | Post-MRI risk calculators (EAU Table 5.4) [10] | Multiple external validations (retrospective) |
| 2 | DL image-quality scoring (Alis 2023) [18]; AI-accelerated MRI systematic review [20]; AI for quality review [19] | Retrospective; review |
| 3–4 | DL gland segmentation and volume (Salvaggio 2022) [21] | Retrospective, single centre |
| 5–6 | PI-CAI (Saha 2024) [25]; Sushentsev 2022 systematic review [26] | Challenge plus paired retrospective reader study; review |
| 7–8 | AI for surveillance (Fujiwara 2026) [24] | Narrative review |

**Gap shared by all stages:** EAU 2026 says only a few AI systems have been evaluated prospectively. Performance drops across vendors and protocols, so external validation is essential [10].

---

## Points where common teaching is wrong, out of date or depends on the guideline

1. **"There is a PI-RADS v3."** False as of 2026-12-25. v2.1 is current [30, 31].
2. **"The high-b DWI must be acquired."** False. v2.1 allows ≥1400 s/mm² to be acquired **or calculated** [3, 5].
3. **"DCE upgrades TZ lesions."** False. DCE upgrades only PZ DWI-3 lesions to 4. In the TZ, a T2W-2 lesion is upgraded to 3 by **DWI ≥4** (new in v2.1) [3, 5].
4. **"Typical BPH nodules are T2W 2."** Out of date. They are T2W 1 in v2.1 [3, 5].
5. **"The sector map has 39 sectors."** Out of date. v2.1 has 41 [5].
6. **"PSAD is part of the PI-RADS score."** False. It is a separate clinical adjunct, though the upcoming PI-RADS pathway may combine them [2, 30].
7. **The PSAD threshold for skipping biopsy is 0.15 (classic) vs 0.20 (EAU, PI-RADS ≤2) vs 0.10 (EAU, PI-RADS 3)** [10, 12].
8. **The threshold for a "positive MRI" is PI-RADS ≥3 (AUA) vs ≥4 (EAU 2026 for routine targeted biopsy)** [10, 12].
9. **The biopsy route depends on the guideline:** transperineal is Strong in EAU; either route is acceptable in AUA [10, 12].
10. **"MRI before first biopsy is universally standard."** EAU says Strong; AUA 2023 says Conditional. The AUA 2026 amendment's new wording was not verified [10, 12, 13].
11. **"PI-RADS 4 means cancer."** Pooled PPV for csPCa is only about 40–59%, and it varies widely between centres [27, 28, 29].
12. **The definition of csPCa varies** (GG ≥2; ≥4+3 or core ≥6 mm; adding volume or EPE). Always state which one is used [2, 6].
13. **Scott 2021, Table 6 has a typo** (T2W 3 + DWI ≤4 should give 3, not 4) [5].
14. **"PI-QUAL is 1–5."** That is only v1. v2 (2024) uses a 3-point scale and also covers bpMRI [15, 16].

---

## References (accessed 2026-12-25)

1. (reserved)
2. Weinreb JC, Barentsz JO, Choyke PL, et al. PI-RADS Prostate Imaging – Reporting and Data System: 2015, Version 2. *Eur Urol*. 2016;69(1):16-40. doi:10.1016/j.eururo.2015.08.052. Open access: PMC6467207.
3. Turkbey B, Rosenkrantz AB, Haider MA, et al. Prostate Imaging Reporting and Data System Version 2.1: 2019 Update of Prostate Imaging Reporting and Data System Version 2. *Eur Urol*. 2019;76(3):340-351. doi:10.1016/j.eururo.2019.02.033.
4. American College of Radiology. PI-RADS v2.1 (2019). https://www.acr.org/-/media/ACR/Files/RADS/Pi-RADS/PIRADS-V2-1.pdf. On 2026-12-25 the URL redirected to a CMS page and was not readable.
5. Scott R, Misser SK, Cioni D, Neri E. PI-RADS v2.1: What has changed and how to report. *SA J Radiol*. 2021;25(1):2062. doi:10.4102/sajr.v25i1.2062. Open access: PMC8252188. Note the Table 6 typo.
6. Ahmed HU, El-Shater Bosaily A, Brown LC, et al. Diagnostic accuracy of multi-parametric MRI and TRUS biopsy in prostate cancer (PROMIS). *Lancet*. 2017;389(10071):815-822. doi:10.1016/S0140-6736(16)32401-1.
7. Kasivisvanathan V, Rannikko AS, Borghi M, et al. MRI-Targeted or Standard Biopsy for Prostate-Cancer Diagnosis (PRECISION). *N Engl J Med*. 2018;378(19):1767-1777. doi:10.1056/NEJMoa1801993.
8. Rouvière O, Puech P, Renard-Penna R, et al. Use of prostate systematic and targeted biopsy on the basis of multiparametric MRI in biopsy-naive patients (MRI-FIRST). *Lancet Oncol*. 2019;20(1):100-109. doi:10.1016/S1470-2045(18)30569-2.
9. Eklund M, Jäderling F, Discacciati A, et al. MRI-Targeted or Standard Biopsy in Prostate Cancer Screening (STHLM3-MRI). *N Engl J Med*. 2021;385(10):908-920. doi:10.1056/NEJMoa2100852.
10. Cornford P, Tilki D, van den Bergh RCN, et al. (EAU Guidelines Panel). EAU-EANM-ESTRO-ESUR-ISUP-SIOG Guidelines on Prostate Cancer, 2026 edition, Chapter 5 Diagnostic Evaluation. EAU Guidelines Office, Arnhem. https://uroweb.org/guidelines/prostate-cancer/chapter/diagnostic-evaluation. Text read directly. Panel author list as for prior editions; confirm on the site.
11. Wei JT, Barocas D, Carlsson S, et al. Early Detection of Prostate Cancer: AUA/SUO Guideline Part I: Prostate Cancer Screening. *J Urol*. 2023;210(1):46-53. doi:10.1097/JU.0000000000003491. Open access: PMC11060750. A correction was published: *J Urol* 2025;214:111.
12. Wei JT, Barocas D, Carlsson S, et al. Early Detection of Prostate Cancer: AUA/SUO Guideline Part II: Considerations for a Prostate Biopsy. *J Urol*. 2023;210(1):54-63. doi:10.1097/JU.0000000000003492. Open access: PMC11321723.
13. Lin DW, Carlsson S, Filson CP, et al. Updates to Early Detection of Prostate Cancer: AUA/SUO Guideline (2026). *J Urol*. 2026;215(5):491-501. doi:10.1097/JU.0000000000004995. Only the abstract was read.
14. Ng ABCD, Asif A, Agarwal R, et al. Biparametric vs Multiparametric MRI for Prostate Cancer Diagnosis: The PRIME Diagnostic Clinical Trial. *JAMA*. 2025;334(13):1170-1179. doi:10.1001/jama.2025.13722. A correction was published: *JAMA* 2026;335:727.
15. Giganti F, Allen C, Emberton M, Moore CM, Kasivisvanathan V; PRECISION study group. Prostate Imaging Quality (PI-QUAL): A New Quality Control Scoring System for Multiparametric MRI of the Prostate from the PRECISION trial. *Eur Urol Oncol*. 2020;3(5):615-619. doi:10.1016/j.euo.2020.06.007.
16. de Rooij M, Allen C, Twilt JJ, et al. PI-QUAL version 2: an update of a standardised scoring system for the assessment of image quality of prostate MRI. *Eur Radiol*. 2024;34(11):7068-7079. doi:10.1007/s00330-024-10795-4. Open access: PMC11519155.
17. de Rooij M, Israël B, Tummers M, et al. Focus on the Quality of Prostate Multiparametric MRI: Synopsis of the ESUR/ESUI Recommendations on Quality Assessment and Interpretation of Images and Radiologists' Training. *Eur Urol*. 2020;78(4):483-485. doi:10.1016/j.eururo.2020.06.023. Co-authors after the first author were not verified.
18. Alis D, et al. Deep learning for assessing image quality in bi-parametric prostate MRI: A feasibility study. *Eur J Radiol*. 2023;165:110924. doi:10.1016/j.ejrad.2023.110924.
19. Kim, et al. The role of AI in prostate MRI quality and interpretation: Opportunities and challenges. *Eur J Radiol*. 2023;165:110887. doi:10.1016/j.ejrad.2023.110887.
20. Reinhardt, et al. AI-accelerated prostate MRI: a systematic review. *Br J Radiol*. 2024;97:1234-1242. doi:10.1093/bjr/tqae093.
21. Salvaggio G, Comelli A, Portoghese M, et al. Deep Learning Network for Segmentation of the Prostate Gland With Median Lobe Enlargement in T2-weighted MR Images. *Curr Probl Diagn Radiol*. 2022;51(3):328-333. doi:10.1067/j.cpradiol.2021.06.006.
22. Schoots IG, Padhani AR. Risk-adapted biopsy decision based on prostate MRI and PSA density for enhanced biopsy avoidance in first prostate cancer diagnostic evaluation. *BJU Int*. 2021;127(2):175-178. doi:10.1111/bju.15277.
23. Englman C, Maffei D, Allen C, et al. PRECISE Version 2: Updated Recommendations for Reporting Prostate MRI in Patients on Active Surveillance for Prostate Cancer. *Eur Urol*. 2024;86(3):240-255. doi:10.1016/j.eururo.2024.03.014.
24. Fujiwara, et al. Artificial intelligence-enabled MRI surveillance of prostate cancer: integrating PRECISE v2, PI-QUAL, and longitudinal biomarkers — a narrative review. *Abdom Radiol*. 2026. doi:10.1007/s00261-026-05634-7.
25. Saha A, Bosma JS, Twilt JJ, et al. Artificial intelligence and radiologists in prostate cancer detection on MRI (PI-CAI): an international, paired, non-inferiority, confirmatory study. *Lancet Oncol*. 2024;25(7):879-887. doi:10.1016/S1470-2045(24)00220-1.
26. Sushentsev N, Moreira Da Silva N, Yeung M, et al. Comparative performance of fully-automated and semi-automated AI methods for the detection of clinically significant prostate cancer on MRI: a systematic review. *Insights Imaging*. 2022;13:59. doi:10.1186/s13244-022-01199-3.
27. Oerther B, Engel H, Bamberg F, et al. Cancer detection rates of the PI-RADS v2.1 assessment categories: systematic review and meta-analysis on lesion level and patient level. *Prostate Cancer Prostatic Dis*. 2022;25(2):256-263. doi:10.1038/s41391-021-00417-1.
28. Mazzone E, Stabile A, Pellegrino F, et al. Positive Predictive Value of PI-RADS Version 2 for the Detection of Clinically Significant Prostate Cancer: A Systematic Review and Meta-analysis. *Eur Urol Oncol*. 2021;4(5):697-713. doi:10.1016/j.euo.2020.12.004.
29. Westphalen AC, McCulloch CE, Anaokar JM, et al. Variability of the Positive Predictive Value of PI-RADS for Prostate MRI across 26 Centers. *Radiology*. 2020;296(1):76-84. doi:10.1148/radiol.2020190646.
30. Ponsiglione A, Schoots IG, Padhani AR. The evolving PI-RADS paradigm. *Cancer Imaging*. 2026;26:86. doi:10.1186/s40644-026-01035-7. Open access: PMC13348743. The first ~100k characters were read.
31. AJR Point/Counterpoint (2025): "Updating PI-RADS Version 2.1: Point — The Time Is Now!" doi:10.2214/AJR.24.32393; "Counterpoint — Not Yet Ready for Version 3.0" doi:10.2214/AJR.24.32420. Only the titles and DOIs were seen; the content was not read.
32. Schoots IG, Barentsz JO, Bittencourt LK, et al. PI-RADS Committee Position on MRI Without Contrast Medium in Biopsy-Naive Men With Clinically Suspected Prostate Cancer: Narrative Review. *AJR Am J Roentgenol*. 2021;216(1):3-19. PMID 32812795. The DOI 10.2214/AJR.20.24268 is from memory; confirm it.
33. Park KJ, et al. Interreader Agreement with PI-RADS Version 2 for Prostate Cancer Detection: A Systematic Review and Meta-Analysis. *J Urol*. 2020;204(4):661-670. doi:10.1097/JU.0000000000001200.
34. Wen J, et al. Inter-reader agreement of PI-RADS v2.1 for detection of prostate cancer: A systematic review and meta-analysis. *Front Oncol*. 2022;12:1013941. doi:10.3389/fonc.2022.1013941.
35. Padhani AR, Weinreb J, Rosenkrantz AB, et al. PI-RADS Steering Committee: PI-RADS v2 Status Update and Future Directions. *Eur Urol*. 2019;75(3):385-396. doi:10.1016/j.eururo.2018.05.035.
36. Moore CM, Giganti F, Albertsen P, et al. Reporting MRI in Men on Active Surveillance for Prostate Cancer: The PRECISE Recommendations. *Eur Urol*. 2017;71(4):648-655. doi:10.1016/j.eururo.2016.06.011.
37. Epstein JI, Egevad L, Amin MB, et al. The 2014 ISUP Consensus Conference on Gleason Grading of Prostatic Carcinoma: Definition of Grading Patterns and Proposal for a New Grading System. *Am J Surg Pathol*. 2016;40(2):244-252. doi:10.1097/PAS.0000000000000530.
38. van Leenders GJLH, van der Kwast TH, Grignon DJ, et al. The 2019 ISUP Consensus Conference on Grading of Prostatic Carcinoma. *Am J Surg Pathol*. 2020;44(8):e87-e99. doi:10.1097/PAS.0000000000001497. Open access: PMC7382533.
39. Epstein JI, Amin MB, Fine SW, et al. The 2019 Genitourinary Pathology Society (GUPS) White Paper on Contemporary Grading of Prostate Cancer. *Arch Pathol Lab Med*. 2021;145(4):461-493. PMID 32589068. The DOI 10.5858/arpa.2020-0015-RA is from memory; confirm it.
40. Drost FJH, Osses DF, Nieboer D, et al. Prostate MRI, with or without MRI-targeted biopsy, and systematic biopsy for detecting prostate cancer. *Cochrane Database Syst Rev*. 2019;4:CD012663. doi:10.1002/14651858.CD012663.pub2. The AUA cites this for MRI sensitivity 0.91 and specificity 0.37.

### Verification gaps to close before publication

- Read the ACR PI-RADS v2.1 PDF or the full text of Turkbey 2019 to confirm:
  - the DCE temporal-resolution wording;
  - the exact v2.1 csPCa definition;
  - the official report-content list.
- Read the full text of the AUA 2026 amendment [13] for the new wording of Statements 13, 15, 16 and 35.
- Read the full text of PI-QUAL v2 [16] for the exact category names and criteria.
- Confirm the DOIs for [32] and [39], which were given from memory with verified PMIDs.
