# S06 literature review: AI-assisted reading in prostate MRI and forms of AI assistance

**Status:** exploratory summary (2026-12-25). It is not a systematic review
and makes no novelty claim.

**Sources:**
- PubMed records retrieved on 2026-12-25 (33 PMIDs, metadata or abstract
  level);
- records carried over from
  [R03 reliability findings](../../reviews/R03_clinical_reliability/evidence/R03_reliability_findings.md)
  and
  [R04 quantitative findings](../../reviews/R04_quantitative_imaging/evidence/R04_quantitative_findings.md).

**Verification levels:**
- **V2:** abstract or PubMed record read.
- **V3:** snippet, or carried over without re-checking.

**No full texts were read in this pass.** Washout periods and per-reader loads
that are not in the abstracts are therefore unconfirmed. All numbers are
author-reported.

## 1. Prostate MRI reader studies

| Study | Status | Design | Main result | Lesson for S06 |
|---|---|---|---|---|
| Saha, *Lancet Oncol* 2024 (PI-CAI; 10.1016/S1470-2045(24)00220-1) | PR, **FT (2026-12-25)** | 62 radiologists in **4 blocks of 100 cases per reader** (not all 400 each). Biparametric then multiparametric reading in sequence, with no washout; only the multiparametric reads were analysed. Pre-registered (NCT05489341). **AI alone vs readers** (not assisted reading); histopathology + ≥3-year follow-up; pre-registered | AI AUROC 0.91 vs readers 0.86. Non-inferiority vs routine practice (n=1,000) **not** confirmed. | Standalone comparison. A model for pre-registration and the reference standard. |
| Twilt, *JAMA Netw Open* 2025 (PI-CAI reader component; 10.1001/jamanetworkopen.2025.15672) | PR, **FT (2026-12-25)** | 61 readers in 6 sub-studies of **60 exams each, 8–11 readers per sub-study** (each reader read 60 exams twice; 3,660 reads). Crossover with a **4-week washout**. Both arms received PSA, volume and PSA density as metadata. Scores changed in 33% of reads. Standalone AI 0.947 beat assisted readers. unassisted vs AI-assisted (lesion map + 1–10 score) | AUROC 0.882 → 0.916 (Δ 0.033, 95% CI 0.018–0.049). Non-experts gained more. | The largest anchor. **Score + map only.** |
| Gelikman, *AJR* 2025 (10.2214/AJR.24.32399) | PR, V2 | 6 readers × 180; balanced incomplete-block design | Lesion PPV 67 → 77%, but lesion sensitivity 48 → 44%. Patient AUC unchanged. κ 0.34 → 0.75. Lesion-size agreement improved. | Assistance can change agreement and measurement without changing AUROC. Precedent for an incomplete-block design. |
| Winkel, *Invest Radiol* 2021 (10.1097/RLI.0000000000000780) | PR, V2 | 7 readers × 100; ≥2-week washout | AUC 0.84 → 0.88. κ 0.22 → 0.36. Time 103 → 81 s. | A small design that still detected about 0.04 |
| Labus, *Eur Radiol* 2023 (10.1007/s00330-022-08978-y) | PR, V2 | 4 readers × 172 | Less experienced 0.68 → 0.80. Experienced 0.81 → 0.84 (not significant). | The effect depends on experience |
| Sun, *Insights Imaging* 2023 (10.1186/s13244-023-01421-w) | PR, V2 | 16 readers × 30 each; crossover after 4 weeks | Time 423 → 185 s; specificity 58 → 72% | Split-plot crossover with time data |
| Sun, *JMRI* 2025 (10.1002/jmri.29660) | PR, V2 | 16 readers; 900 patients split across readers; 4-week washout | Less experienced 0.84 → 0.89; experts gained only at sextant level | Splitting cases across readers |
| Maki, *Curr Probl Diagn Radiol* 2024 (10.1067/j.cpradiol.2024.04.003) | PR, V2 | 9 readers × 150 | ΔAUC +0.045. Unassisted reader AUCs ranged 0.42–0.76. | Readers vary greatly |
| Arslan, *Insights Imaging* 2023 (10.1186/s13244-023-01386-w) | PR, V2 | 4 readers × 153; commercial tool | Readers changed scores in 0–1.9% of cases; no gain | **Negative:** readers may ignore AI |
| Ponsiglione, *Eur Radiol Exp* 2026 (10.1186/s41747-026-00695-1) | PR, V2 | 6 readers × 100 | AUC 0.87 vs 0.86 (p = 0.73). Residents changed PI-RADS most often. | **Negative.** Track how often readers change their answer. |
| Hamm, *Radiology* 2023 (10.1148/radiol.222276) | PR, V2 | Explainable AI with **visual + text explanations based on PI-RADS features** | 80% of explanations judged accurate. Non-expert confidence on PI-RADS 3 rose. Time −58 s. | **The closest precedent for "AI-generated evidence"**, but there was no score-only arm |
| Xie, *Prostate Cancer Prostatic Dis* 2026 (meta-analysis; 10.1038/s41391-025-01053-9) | PR, V2 | 29 studies, 7,398 patients | Assisted vs unassisted: sensitivity 86.5 vs 82.6%; specificity 57.8 vs 50.0% | Pooled anchor |
| ProViCNet (arXiv 2502.00366) | PP, V3 | Reader-study numbers from a snippet | Not used | The model is blocked in this project |

**Corrections after the full-text check (2026-12-25):**
- The Saha and Twilt reader loads above were corrected.
- "No prostate study of AI volume/PSAD assistance" stays true for AI-*generated* measurements. However, Twilt's readers received volume and PSAD as metadata in both arms.
- The Gaube 2026 washout length is unverified (it comes from a blog). Its full text was blocked.
- The Dratsch figures compare correct with incorrect AI suggestions, not before with after.
- New: Li 2026, *JMRI* (10.1002/jmri.70411): 4 readers × 646 cases, counterbalanced, 4-week washout.
- New: a registered prospective trial (NCT07875491) of concurrent AI that includes volume, a map, a score and a preliminary report. It is not yet recruiting, and it does not compare forms of assistance.

**Not found:**
- any prostate MRI study comparing **forms** of assistance (map/score vs
  measurements vs text vs verified text);
- any prostate study of assistance with AI volume or PSA density;
- any prostate study that seeded incorrect AI outputs (PubMed: 0 hits);
- any study of deskilling in prostate MRI.

## 2. Forms of assistance and generated text (other imaging)

| Study | Status | Design | Main result | Lesson |
|---|---|---|---|---|
| Yu, *Nat Med* 2024 (10.1038/s41591-024-02850-w) | PR, V2 | 140 radiologists, 15 chest X-ray tasks | Experience did not reliably predict who benefits. **Incorrect AI harmed performance.** | Analyse per reader; record when the AI was wrong |
| Tanno, *Nat Med* 2025 (Flamingo-CXR; 10.1038/s41591-024-03302-1) | PR, V2 | Expert evaluation of AI vs clinician reports | Clinically significant errors: 22.8% AI-only, 14.0% human-only, 24.8% both | Generated text carries errors; motivates a verification arm |
| Hong, *Radiology* 2025 (10.1148/radiol.241646) | PR, V2 | 5 readers × 758 CXR; sequential: without, then with an AI draft | Time 34 → 20 s | Template for a draft condition (the sequential design builds in anchoring) |
| Hong, *JACR* 2026 (10.1016/j.jacr.2025.09.015) | PR, V2 | 7 batches | Unedited acceptance rose 55 → 60% over time | Reliance grows; track it by session |
| Lim, *Eur Radiol* 2026 (10.1007/s00330-026-12648-8) | PR, V2 | 5 VLMs vs radiologist reports; 3 blinded raters | Hallucination 5.4–17.4% for most VLMs | Hallucination must be an endpoint |
| Gaube, *Sci Rep* 2023 (10.1038/s41598-023-28633-w) | PR, V2 | Advice with vs without a visual annotation | Annotated AI advice gave the highest accuracy | Format matters |
| **Gaube, *Lancet Digit Health* 2026** (10.1016/j.landig.2026.101050) | PR, V2 | 50 radiologists + 75 novices × 50 head CTs × 3 conditions (none / basic AI / explainable AI); randomised crossover in 6 order groups; **20% of advice deliberately incorrect**; pre-registered | Both over- and under-reliance occurred. Correct explainable AI helped (OR 1.84). | **The best design template for S06** |

## 3. Automation bias

| Study | Status | Main result |
|---|---|---|
| Dratsch, *Radiology* 2023 (10.1148/radiol.222176) | PR, V2 | With incorrect AI suggestions, accuracy fell from 79.7 to 19.8% (inexperienced) and from 82.3 to 45.5% (very experienced) |
| Bernstein, *Eur Radiol* 2023 (10.1007/s00330-023-09747-1) | PR, V2 | Sham AI raised false negatives from 2.7% to 21–33%. A box around the region, or believing the AI result would be deleted, reduced the effect. |
| Gaube, *npj Digit Med* 2021 (10.1038/s41746-021-00385-9) | PR, V2 | Inaccurate advice lowered accuracy whatever source it was attributed to |
| Goddard, *JAMIA* 2012 (systematic review; 10.1136/amiajnl-2011-000089) | PR, V2 | Mitigators: training, accountability, displayed confidence, **information rather than recommendations** |

The last point supports S06's central idea: **evidence** (what the AI measured
and where) may lead to more appropriate reliance than a **recommendation**
(a risk score). This is a hypothesis, not a finding.

## 4. Methods and reporting

| Item | Use |
|---|---|
| Obuchowski–Rockette / Dorfman–Berbaum–Metz MRMC analysis; Hillis & Schartz 2018 sample-size program (10.1117/1.JMI.5.4.045503); Obuchowski & Hillis 2011 tables (10.2214/AJR.11.6764) | Primary analysis and sizing |
| Split-plot MRMC (Obuchowski, Gallas & Hillis 2012; 10.1016/j.acra.2012.09.012) | Reduces each reader's load while keeping the nominal type I error |
| MRMC agreement analysis (Gallas 2016; 10.1117/12.2217074) | κ and measurement-agreement endpoints |
| Memory effect (Hardesty 2005; 10.1016/j.acra.2004.11.026) | Evidence for washout; published washouts are ≥2 to 4 weeks |
| FDA CADe clinical performance guidance; iMRMC tool | Unaided reading is the comparator; fully crossed is most powerful; enrichment changes behaviour (V3, secondary sources) |
| CLAIM 2024, STARD-AI 2025, DECIDE-AI 2022, TRIPOD+AI 2024 | Reporting. DECIDE-AI covers early-stage and human-factors evaluation. |
| System Usability Scale (Brooke 1996) | Usability score (0–100) |

## 5. Reader burden (author-reported)

| Study | Load per reader | Time per case (unassisted → assisted) |
|---|---|---|
| Sun 2023 | 30 × 2 | 423 → 185 s |
| Sun 2025 | 90 × 2 (experts) | 250 → 130 s |
| Winkel 2021 | 100 × 2 | 103 → 81 s |
| Labus 2023 | 172 × 2 | 157 → 150 s |

A bpMRI read takes about 1.5–7 minutes.

## 6. Conclusions for S06

1. The gap is real but narrow. A study of "evidence vs score" is only new if
   it includes a **score + map** arm as the active comparator.
2. The difference between two *forms* of assistance is likely smaller than
   assisted vs unassisted (Δ about 0.03–0.05). It needs more readers and
   cases, or a non-AUROC primary endpoint.
3. Negative prostate studies show that readers may ignore AI. Engagement must
   be checked first, in a usability study.
4. Automation bias is large and measurable with seeded errors. Whether
   independent verification reduces over-reliance may be the most useful
   question.
