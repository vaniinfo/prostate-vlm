# Image credits: published clinical example figures

**What these images are.**
- Every image in this folder is a **figure from a published, open-access
  article**, reused under the Creative Commons Attribution 4.0 licence
  (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/).
- They are **published clinical examples**. They are **not** from our
  datasets, **not** produced by our models, and **not** synthetic.
- Our own conceptual diagrams are drawn as Mermaid code inside
  [PROSTATE_MRI_CLINICAL_WORKFLOW.md](../../PROSTATE_MRI_CLINICAL_WORKFLOW.md).
  They are labelled "original diagram".
- Our experimental results appear only in the results documents and are
  labelled as such.

**How the licences were checked (2026-12-25).**
- The licence statement was read on PMC (and, where reachable, the publisher
  page) for each article.
- No figure carries a third-party credit line or a "not covered by the
  licence" notice.
- No figure shows patient names, dates or other identifiers. We inspected
  each image visually.
- Evidence (licence quotes, download URLs, sizes):
  [FIGURE_LICENSE_FINDINGS.md](../../evidence/workflow_2026-12-25/FIGURE_LICENSE_FINDINGS.md).

**Modifications.**
- No pixels have been changed: no cropping, resizing, annotation or colour
  change.
- The three JPEG figures were re-saved as PNG (lossless). The decoded pixels
  were checked to be identical.
- The three MDPI figures are byte-for-byte copies of the publisher files.
- **Captions are ours.** They are written for students and checked against
  PI-RADS v2.1 (Turkbey 2019; Scott 2021 text). They do not reproduce the
  original captions. The original caption of Scott Fig. 4 calls suspicious
  T2 lesions "hyperintense"; under PI-RADS v2.1 they are hypointense, so we
  did not copy that wording.

**Removal policy.** If a rights holder asks, we remove the image.

---

## 1. `anatomy.png`

| Field | Value |
|---|---|
| Alt text | Axial T2-weighted MRI of a prostate with three outlines: the whole gland in green, the transition zone in blue, and the central zone in purple at the back of the gland. |
| Our caption | The prostate's zones on one axial T2-weighted slice. The peripheral zone is the area between the green and blue outlines. The transition zone (blue) is in the middle. The central zone (purple) is near the base, at the back. |
| Article | Challenge of prostate MRI segmentation on T2-weighted images: inter-observer variability and impact of prostate morphology |
| Authors | Montagne S, Hamzaoui D, Allera A, Ezziane M, Luzurier A, Quint R, Kalai M, Ayache N, Delingette H, Renard-Penna R |
| Journal, year | Insights into Imaging, 2021; 12:71 |
| DOI | [10.1186/s13244-021-01010-9](https://doi.org/10.1186/s13244-021-01010-9) |
| Original figure | Figure 1 |
| Source URL | https://pmc.ncbi.nlm.nih.gov/articles/PMC8179870/ (image: PMC CDN `13244_2021_1010_Fig1_HTML.jpg`). The publisher's full-size image was blocked by bot protection, so this is the PMC resolution (598 × 510). |
| Licence | CC BY 4.0 |
| Attribution | © The Author(s) 2021. Licensed under CC BY 4.0. |
| Modifications | JPEG → PNG (lossless, pixel-identical); our own caption |
| SHA-256 (first 16) | source `02d1fd80dee429cc`, file `88a34d1bc2e8078d` |
| Date verified | 2026-12-25 |

## 2. `gland_measurements.png`

| Field | Value |
|---|---|
| Alt text | Two T2-weighted MRI images. Left (sagittal): a red line marks the prostate's longest length (L) and a yellow line its front-to-back depth (AP). Right (axial): a blue line marks its width (T). |
| Our caption | How prostate volume is estimated by the ellipsoid formula (PI-RADS v2.1): length and AP diameter on the mid-sagittal T2W image, transverse width on the axial T2W image. Volume ≈ L × AP × T × 0.52. |
| Article | PI-RADS v2.1: What has changed and how to report |
| Authors | Scott R, Misser SK, Cioni D, Neri E |
| Journal, year | South African Journal of Radiology, 2021; 25(1):a2062 |
| DOI | [10.4102/sajr.v25i1.2062](https://doi.org/10.4102/sajr.v25i1.2062) |
| Original figure | Figure 3 |
| Source URL | https://pmc.ncbi.nlm.nih.gov/articles/PMC8252188/ (image: PMC CDN `SAJR-25-2062-g003.jpg`) |
| Licence | CC BY 4.0 |
| Attribution | © 2021 The Authors. Licensee: AOSIS. Licensed under CC BY 4.0. |
| Modifications | JPEG → PNG (lossless, pixel-identical); our own caption |
| SHA-256 (first 16) | source `e6d2676440f3b996`, file `e70431a4c21e4fa0` |
| Date verified | 2026-12-25 |

## 3. `lesion_examples.png`

| Field | Value |
|---|---|
| Alt text | A table of MRI images with five rows (PI-RADS 1 to 5) and three columns (high-b-value DWI, ADC map, T2-weighted). Arrows point to peripheral-zone findings that become more conspicuous from row 1 to row 5. |
| Our caption | Typical **peripheral-zone** examples of PI-RADS v2.1 categories 1–5. In the peripheral zone, DWI is the dominant sequence. A suspicious lesion is **bright on high-b DWI, dark on the ADC map and dark (hypointense) on T2W**. Category 4 is focal and markedly abnormal on both DWI and ADC, under 1.5 cm. Category 5 is the same but ≥ 1.5 cm or with extraprostatic extension. These are teaching examples from one article, not our data. |
| Article | PI-RADS v2.1: What has changed and how to report |
| Authors | Scott R, Misser SK, Cioni D, Neri E |
| Journal, year | South African Journal of Radiology, 2021; 25(1):a2062 |
| DOI | [10.4102/sajr.v25i1.2062](https://doi.org/10.4102/sajr.v25i1.2062) |
| Original figure | Figure 4 |
| Source URL | https://pmc.ncbi.nlm.nih.gov/articles/PMC8252188/ (image: PMC CDN `SAJR-25-2062-g004.jpg`) |
| Licence | CC BY 4.0 |
| Attribution | © 2021 The Authors. Licensee: AOSIS. Licensed under CC BY 4.0. |
| Modifications | JPEG → PNG (lossless, pixel-identical). Our own caption; the original caption's "hyperintense" T2 wording is not reused (see above). |
| SHA-256 (first 16) | source `a81cae6248f25405`, file `bbe0024518d45cd9` |
| Date verified | 2026-12-25 |

## 4. `mri_sequences.png`

| Field | Value |
|---|---|
| Alt text | Four axial MRI images of the same prostate, labelled T2, DWI, ADC and DCE. On the T2 image a yellow outline marks a dark area in the right peripheral zone near the apex. |
| Our caption | The same slice in the four main prostate MRI sequences: T2-weighted (anatomy), high-b-value DWI, the ADC map, and early contrast enhancement (DCE). The radiologist outlined a lesion (yellow) that is dark on T2, bright on DWI, dark on ADC and enhances early. **In the source study this lesion was missed by the fully automated AI method** (a false negative). |
| Article | Comparing AI and Manual Segmentation of Prostate MRI: Towards AI-Driven 3D-Model-Guided Prostatectomy |
| Authors | Boellaard TN, van Erck R, van der Graaf SH, de Boer L, van der Poel HG, Mertens LS, van Leeuwen PJ, Dashtbozorg B |
| Journal, year | Diagnostics, 2025; 15(9):1141 |
| DOI | [10.3390/diagnostics15091141](https://doi.org/10.3390/diagnostics15091141) |
| Original figure | Figure 2 |
| Source URL | https://www.mdpi.com/2075-4418/15/9/1141 (image: `diagnostics-15-01141-g002.png`); PMC12071633 |
| Licence | CC BY 4.0 |
| Attribution | © 2025 by the authors. Licensee MDPI, Basel, Switzerland. Licensed under CC BY 4.0. |
| Modifications | None (byte-identical); our own caption |
| SHA-256 (first 16) | `59ce107980bdf68e` |
| Date verified | 2026-12-25 |

## 5. `gland_segmentation_3d.png`

| Field | Value |
|---|---|
| Alt text | Three panels: an axial T2 MRI with the prostate outlined in green; the same outline as a white-on-black mask; and a 3D model of the prostate (green) with a tumour (orange-red) inside. |
| Our caption | From outline to 3D model: a prostate boundary drawn on T2W MRI, the binary mask a computer uses, and the 3D reconstruction of gland and tumour that can help plan surgery. |
| Article / authors / journal / DOI | As for `mri_sequences.png` (Boellaard et al., Diagnostics 2025; [10.3390/diagnostics15091141](https://doi.org/10.3390/diagnostics15091141)) |
| Original figure | Figure 1 |
| Source URL | https://www.mdpi.com/2075-4418/15/9/1141 (image: `diagnostics-15-01141-g001.png`) |
| Licence | CC BY 4.0 |
| Attribution | © 2025 by the authors. Licensee MDPI, Basel, Switzerland. Licensed under CC BY 4.0. |
| Modifications | None (byte-identical); our own caption |
| SHA-256 (first 16) | `6a96f6326f7b26f5` |
| Date verified | 2026-12-25 |

## 6. `ai_vs_radiologist_segmentation.png`

| Field | Value |
|---|---|
| Alt text | Two copies of the same axial T2 MRI slice. Left, labelled "Radiologist": prostate shaded green and tumour yellow. Right, labelled "Fully Automated AI": prostate shaded red and tumour orange. |
| Our caption | A radiologist's segmentation (left) and a fully automated AI segmentation (right) of the same gland and tumour. In this example they look similar; the source study measures agreement across many patients. |
| Article / authors / journal / DOI | As for `mri_sequences.png` (Boellaard et al., Diagnostics 2025; [10.3390/diagnostics15091141](https://doi.org/10.3390/diagnostics15091141)) |
| Original figure | Figure 4 |
| Source URL | https://www.mdpi.com/2075-4418/15/9/1141 (image: `diagnostics-15-01141-g004.png`) |
| Licence | CC BY 4.0 |
| Attribution | © 2025 by the authors. Licensee MDPI, Basel, Switzerland. Licensed under CC BY 4.0. |
| Modifications | None (byte-identical); our own caption |
| SHA-256 (first 16) | `5b452d05701d00a6` |
| Date verified | 2026-12-25 |

---

**Not used:** Scott et al. Figures 6 and 7 cite another source, probably the
ACR PI-RADS schematics, so they may be third-party material. Images in the
lead's discussion document were **not** reused, because their licences were
not verified. Everything was taken directly from PMC or the publisher.
