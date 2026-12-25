# R01 comparison with existing reviews (scoping stage, 2026-12-25)

**Status: EXPLORATORY.**
- Overlap ratings compare each review with the R01 scope in
  [SEARCH_STRATEGY.md](SEARCH_STRATEGY.md).
- Several ratings are based on abstracts only. Those are marked, and they must
  be re-checked against the full text.
- Full inventory: 45+ reviews in four groups, with search strings, in
  [evidence/R01_existing_reviews_and_methods.md](evidence/R01_existing_reviews_and_methods.md)
  §2–§4.

## 1. Closest reviews

| Review | Type | Read | Prostate content | Image vs text separated? | Capability taxonomy? | Overlap |
|---|---|---|---|---|---|---|
| **Tordjman et al.** *Cell Rep Med* 2026. doi 10.1016/j.xcrm.2026.103134 | Systematic review (PRISMA 2020), MRI across all organs, search to March 2026, 35 studies | Full text | 3 prostate studies (MRI-PTPCa, PCaSAM, U-Found). Not ProViCNet, ProFound, Prost-LM or EmbeddingProstate | Yes, by exclusion: text-only LLMs are excluded | No (model class × task). Its risk-of-bias tool includes a "leakage control" domain | **Medium–high (closest)** |
| **Alzate-Grisales et al.** *JMIR* 2026. doi 10.2196/105912 | Scoping review (PRISMA-ScR), prostate, 2021–2025, 26 studies | Full text | Yes, but "multimodal" means data fusion (MRI + clinical / pathology / PSMA) | No | No (fusion-strategy map) | Medium |
| **Fujiwara et al.** *Abdom Radiol* 2026. doi 10.1007/s00261-026-05723-7 | Narrative review | **Abstract only** | Yes. Mentions foundation models and LLMs for reports | Partly | Unknown | Medium (needs full text) |
| **Cavallo et al.** *Abdom Radiol* 2026. doi 10.1007/s00261-026-05719-3 | Perspective | **Abstract only** | Yes (reporting) | Text-only LLMs only | No (proposes "no new facts", provenance, sign-off) | Medium (language and verification layers; mainly for R05) |
| **Rajendran et al.** *Med Image Anal* 2027. doi 10.1016/j.media.2026.104293 | Systematic review + pooled results, all imaging, 237 studies | Full text | MRI-PTPCa only (plus non-MRI prostate) | Yes, by exclusion | Architectural | Medium–low |
| **Belue & Turkbey 2022**, "Tasks for AI in prostate MRI" (PMC9339059) | Narrative, before foundation models | **Not yet read** | Yes | n/a | **A task list across the prostate MRI workflow: a possible precedent for our taxonomy** | Must read |
| **Kalinzi et al.** *J Imaging* 2026. doi 10.3390/jimaging12110559 | Narrative review of chest X-ray grounding | Abstract only | No | Separates training-time from inference-time text | A five-level "granularity ladder" | Low topic overlap; precedent for a ladder idea (credit it) |
| **Yu et al.** *Brain Sci* 2026 (glioma foundation models) | Scoping review (PRISMA-ScR) | Abstract only | No | Charts VLM/LLM uses separately | Category scheme | Low; **closest design analogue** (an organ-specific foundation-model scoping review) |

**Other related reviews.** These have lower overlap. Details are in the
evidence file.
- Prostate multimodal fusion: Manzoor, Doniyor, Haque, Gebbia, Tun, Hamm.
- General foundation-model and VLM reviews: Huang, Sun, Mehmood, Alfattni,
  Ryu, Paschali, Tavakoli, Moor, Vergara-Richart, Razzaq, Hartsock, Zhao,
  Wakili, Qamar.
- Reports and LLMs in radiology: Huang JL, Lee RC, Al Zaabi, Reichenpfader,
  Alabed, Ito, Izhar, Tran, Wang X, Martín-Noguerol, Noshin, Hao.
- Prostate-MRI CNN detection reviews: cited, not re-reviewed.

## 2. Element-by-element comparison

| R01 scope element | Already covered? | By |
|---|---|---|
| Prostate-specific review of image-reading foundation models and VLMs | **Not as a dedicated review** | Tordjman covers 3 prostate studies |
| Image-reading and report-only models charted side by side | **Partly.** Existing reviews separate them by *excluding* text-only LLMs. Nobody charts both together for prostate | Tordjman, Rajendran (by exclusion); Cavallo (text side only) |
| Checking whether "multimodal" prostate models actually depend on the image | **Not found** | — |
| Capability taxonomy from anatomy to verification | **Not found in this form.** Possible precedents: Belue & Turkbey 2022; Kalinzi 2026; ESUR 2027 interaction paradigms | — |
| Dataset-level audit of pretraining / test overlap for prostate | **Principle covered, audit not done** | Tordjman's leakage domain; PI-RADS Steering Committee 2025 transparency requirements |
| Evidence verification for prostate image models | **Not covered** | Cavallo (text only) |
| CNN detection layer | **Well covered**, by many systematic reviews and meta-analyses | Cite them, do not repeat |
| LLMs applied to prostate MRI report text | **No dedicated review** | Primary studies only; general radiology-LLM scoping reviews exist |

## 3. Main risks

1. **Tordjman 2026 already covers the image side for MRI in general.**
   - If our included prostate image studies end up being the same handful,
     reviewers may say the topic is already covered.
   - Our extra contributions would have to be: the prostate-specific depth,
     preprints from 2026, the text-only comparison arm, the capability
     taxonomy and the overlap audit.
2. **The field is moving fast.**
   - The two closest reviews appeared in November 2026.
   - Three prostate multimodal or LLM reviews appeared in *Abdominal
     Radiology* in August 2026.
3. **Unread full texts.** Belue & Turkbey 2022 and Fujiwara 2026 must be read
   in full before the taxonomy or the scope can be called different.
