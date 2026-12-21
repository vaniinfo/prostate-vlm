# Research gaps

Each gap is supported by what the Phase 1 review found **and** what it did not
find. "Not found" means not found in a targeted (non-systematic) search as of
2026-12-21 — a gap claim, not proof of absence. Evidence IDs refer to
[`evidence/literature.json`](evidence/literature.json).

| # | Gap | Evidence it exists | Strength |
|---|---|---|---|
| G1 | **No reproducible, public-data benchmark of generalist and medical VLMs on prostate MRI.** The only quantitative zero-shot evidence is a 60-study proprietary test inside a preprint, with many unanswered studies. | `[a4mr_2026]` ✔︎ (Table 8); `[wang_qims_2026]` (key images, LLM); no benchmark found on PI-CAI or other public data | Strong |
| G2 | **No same-backbone comparison of medical vs general VLMs for prostate MRI** (e.g. MedGemma 1.5 vs Gemma 3; MedGemma 2 vs Gemma 4). General-domain studies show general VLMs often match medical ones. | `[how-far-medvlm]`; model cards ✔︎ | Strong |
| G3 | **No open-weight prostate MRI vision–language model.** EmbeddingProstate and Prost-LM are unreleased; A4-MR and Decipher-MR unreleased. | `[embeddingprostate_2026]` ✔︎, `[prost_lm_2026]` ✔︎, models audit | Strong |
| G4 | **No public prostate MRI–report dataset at useful scale.** Only PROSTATE-DIAGNOSIS (~54 subjects with report text in XLS, 1.5 T, legacy). | `[ccella_grabke_2025]` explicit statement; dataset survey ✔︎ | Strong |
| G5 | **Unknown whether annotation-derived text adds value over image-only pretraining or plain supervision** for prostate MRI. Report-guided pseudo-labels help `[bosma_rgssl_2023]`; image-only SSL helps `[dealmeida2025_ssl_prostate]`; general literature is mixed `[perezgarcia2025_raddino]`, `[santurkar2023_caption]`, `[you2023_cxrclip]`. No head-to-head prostate study found. | as listed | Strong (as a gap); answer uncertain |
| G6 | **No prostate comparison of 2D vs 2.5D vs 3D image–text models.** Evidence for 3D > 2D comes from CT `[blankemeier2026_merlin]`. | as listed | Moderate |
| G7 | **Zero-shot / VLM external generalisation on prostate MRI is unmeasured.** Supervised external drops are well documented. | `[chung2026_meta]`, `[li2025_cswin]`, `[netzer2023_transferability]`, `[li2024_uda_multisite]` | Moderate |
| G8 | **Handling of repeated near-identical texts** (e.g. many "no suspicious lesion" cases) in prostate contrastive learning has not been studied; methods exist for CXR. | `[wang2022_medclip]`, `[wang2022_mgca]`, `[ko2025_clip_clinic]` | Moderate |
| G9 | **Calibration and prompt sensitivity of VLMs on prostate MRI** are unreported. | `[sharifdeen2026_mvcbench]`, `[prompt-sensitivity-medvlp]` (non-prostate) | Moderate |
| G10 | **Text-conditioned prostate lesion localisation** is only supported by BiomedParse v2; no published prostate evaluation of it was found. | models audit | Weak–moderate (small evidence base) |

## Gaps that are **not** genuine (already well covered)

- Supervised csPCa detection on bpMRI and its external validation — mature
  (PI-CAI, many external studies). A new supervised detector is not novel.
- Gland/zonal segmentation — mature (systematic review, mean DSC ≈ 0.90).
- Report-based prostate image–text alignment at scale — done institutionally
  (EmbeddingProstate, Prost-LM); we cannot compete without comparable data.
- LLM extraction of PI-RADS from reports — well studied.

## Implications

The defensible contributions for a student team with public data are G1+G2
(benchmark), G5 (with G6/G8 as design ablations) and G7/G9 as evaluation axes.
G3/G4 can only be addressed with an institutional partner (Track B2).
