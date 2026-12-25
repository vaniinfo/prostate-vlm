# Figure licence findings (verified 2026-12-25)

Sources checked for each article: DOI resolution, publisher landing page (where reachable), PubMed Central (PMC) article page, and the PMC/Europe PMC JATS full-text XML (`<permissions>` block and every `<fig>` element). The PubMed copyright API was also queried. All six requested figures are covered by CC BY 4.0. None of the requested figures has a credit line saying "reproduced from", "adapted from", "with permission" or naming another copyright holder.

Notes on the download method:
- Each file was downloaded with curl, using the User-Agent "Mozilla/5.0 (educational figure retrieval)".
- Each file was viewed once to confirm its content.
- No patient-identifying information is visible in any of the six images: no names, IDs, dates or DICOM overlay text. The images carry only labels such as L/AP/T, DWI/ADC/T2, PI-RADS 1-5 and "Radiologist / Fully Automated AI".
- No files were cropped, resized or converted. All are byte-for-byte as served.

---

## 1. Montagne et al. 2021 (Insights into Imaging)

- **Title:** Challenge of prostate MRI segmentation on T2-weighted images: inter-observer variability and impact of prostate morphology
- **Authors (as published):** Sarah Montagne, Dimitri Hamzaoui, Alexandre Allera, Malek Ezziane, Anna Luzurier, Raphaelle Quint, Mehdi Kalai, Nicholas Ayache, Hervé Delingette, Raphaële Renard-Penna
- **Journal:** Insights into Imaging, 2021, vol. 12, article 71 (published online June 2021)
- **DOI:** 10.1186/s13244-021-01010-9
- **Publisher page:** https://insightsimaging.springeropen.com/articles/10.1186/s13244-021-01010-9. The publisher site returned a Springer Nature bot-check page (HTTP 503) to curl, so its licence was verified through PMC instead.
- **PMC:** PMC8179870, https://pmc.ncbi.nlm.nih.gov/articles/PMC8179870/ (PMID 34089410)
- **Copyright line:** "© The Author(s) 2021"
- **Licence text** (identical in the PMC page and the JATS XML; the CC licence URL is https://creativecommons.org/licenses/by/4.0/):
  > Open Access This article is licensed under a Creative Commons Attribution 4.0 International License, which permits use, sharing, adaptation, distribution and reproduction in any medium or format, as long as you give appropriate credit to the original author(s) and the source, provide a link to the Creative Commons licence, and indicate if changes were made. The images or other third party material in this article are included in the article's Creative Commons licence, unless indicated otherwise in a credit line to the material. If material is not included in the article's Creative Commons licence and your intended use is not permitted by statutory regulation or exceeds the permitted use, you will need to obtain permission directly from the copyright holder. To view a copy of this licence, visit http://creativecommons.org/licenses/by/4.0/.
- **Ethics:** IRB approval was obtained, and written informed consent was obtained from all patients.

### Figure 1: REUSABLE (CC BY 4.0, with attribution)
- **Caption (full):** "Example of anatomic zonal segmentation. The central zone (purple) is included in PZ (green contour minus blue contour), and not in TZ (blue) on this slice"
- **Third-party credit line:** none. The figure is covered by the article licence.
- **Content:** a single axial T2-weighted slice with three contours: whole gland (green), transition zone (blue) and central zone (purple, with red control points).
- **Download URL (PMC CDN):** https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7907/8179870/788dc2eed91e/13244_2021_1010_Fig1_HTML.jpg
- **File:** `montagne2021_fig1.jpg`, JPEG, 90,179 bytes, **598 x 510 px**, 300 dpi tag
- **Resolution:** the publisher's full-size image (media.springernature.com/full/...Fig1_HTML.png) was blocked by bot protection (HTTP 503), so the PMC copy is the best one obtained. A larger publisher version may exist if fetched from a normal browser.
- **Patient-identifying information:** none visible.

**Attribution:**
> Montagne S, Hamzaoui D, Allera A, Ezziane M, Luzurier A, Quint R, Kalai M, Ayache N, Delingette H, Renard-Penna R. Challenge of prostate MRI segmentation on T2-weighted images: inter-observer variability and impact of prostate morphology. Insights Imaging. 2021;12:71. https://doi.org/10.1186/s13244-021-01010-9. Figure 1. © The Author(s) 2021. Licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). [Unmodified / or state changes]

---

## 2. Scott et al. 2021 (SA Journal of Radiology)

- **Title:** PI-RADS v2.1: What has changed and how to report
- **Authors (as published):** Robin Scott, Shalendra K. Misser, Dania Cioni, Emanuele Neri
- **Journal:** South African Journal of Radiology (SA J Radiol), 2021, vol. 25, no. 1, article a2062 (publisher OJS date 2021-06-01; publisher AOSIS)
- **DOI:** 10.4102/sajr.v25i1.2062
- **Publisher page:** https://sajr.org.za/index.php/SAJR/article/view/2062
- **PMC:** PMC8252188, https://pmc.ncbi.nlm.nih.gov/articles/PMC8252188/ (PMID 34230862)
- **Copyright lines:**
  - JATS: "© 2021. The Authors"
  - Publisher page: "Copyright (c) 2021 Robin Scott, Shalendra K. Misser, Dania Cioni, Emanuele Neri"
- **Licence text:**
  - JATS/PMC: "Licensee: AOSIS. This work is licensed under the Creative Commons Attribution License." The licence reference is https://creativecommons.org/licenses/by/4.0/.
  - Publisher page: "All articles published in this journal are licensed under the Creative Commons Attribution 4.0 International (CC BY 4.0) license, unless otherwise stated." The article page links to CC BY 4.0.
  - The PubMed copyright API reports "license: null" for this article, which is a metadata gap only. Both the publisher page and the PMC XML state CC BY 4.0.
- **Authorship of the images:** the authors' contributions state that "S.K.M. ... designed and annotated all the images and tables". The data-availability statement says "All patient images used are available on the PACS system of Lake Smit and Partners Inc." So the images are the authors' own clinical images, not third-party.
- **Ethics statement:** "This article followed all ethical standards for research." No explicit patient-consent statement was found. This is a minor point to note; the images are de-identified.

### Figure 3: REUSABLE (CC BY 4.0, with attribution)
- **Caption (full):** "Recommended measurements for calculation of prostate volume at magnetic resonance imaging. Maximum longitudinal (L) diameter and maximum antero-posterior (AP) diameter measured on mid-sagittal T2-weighted imaging (T2WI) (a) and maximum transverse (T) diameter measured on axial T2WI (b)."
- **Context in the text:** the ellipsoid formula, L x AP x T x 0.52.
- **Third-party credit line:** none.
- **Download URL (PMC CDN):** https://cdn.ncbi.nlm.nih.gov/pmc/blobs/202b/8252188/0403433e356d/SAJR-25-2062-g003.jpg
- **File:** `scott2021_fig3.jpg`, JPEG, 90,703 bytes, **787 x 376 px**
- **Resolution:** the publisher HTML galley image (https://sajr.org.za/index.php/sajr/article/viewFile/2062/2941/18535) returned a generic 539 x 514 placeholder PNG, identical for every figure, so it was discarded. The publisher's original TIFFs are referenced in the XML galley but are not served. The PMC copy is the best available.
- **Patient-identifying information:** none visible.

### Figure 4: REUSABLE (CC BY 4.0, with attribution)
- **What it shows:** a 5-row x 3-column table of typical **peripheral-zone PI-RADS v2.1 category 1-5 examples**. The columns are DWI (high b-value), ADC and T2, with arrows marking the lesions.
- **Caption (full):** "Typical peripheral zone Prostate Imaging-Reporting and Data System (PI-RADS) v2.1 lesions. Peripheral zone (PZ) shows PI-RADS assessment categories with diffusion-weighted imaging (DWI) as the dominant sequence. (1) No abnormality (normal) on all sequences. (2) Iso-intense signal of the PZ on the high b-value DW image with an indistinct linear hypointense lesion on the Apparent Diffusion Coefficient (ADC) map (arrow) with corresponding T2W linear hypointense lesion. (3) Mildly hyperintense lesion of the PZ on the high b-value DW image with focal mildly hypointense lesion on the ADC map (arrow) and hyperintense non-circumscribed lesion on the T2W image. (4) Focal markedly hyperintense lesion (arrow) on the high b-value DW image with corresponding markedly hypointense signal intensity lesion on the ADC map. Lesion size < 1.5 cm in greatest dimension. T2W image demonstrates a circumscribed, homogeneous hyperintense mass confined to the prostate. (5) Same as (4) above but size > 1.5 cm in greatest dimension and could have extra-prostatic extension/invasive behaviour."
- **Third-party credit line:** none.
- **Content caution:** the caption describes the PI-RADS 3 and 4 T2 findings as "hyperintense". Under ACR PI-RADS v2.1, suspicious PZ lesions are T2 *hypointense*. This looks like an error in the original caption. If the figure is reused, do not copy this wording; write our own caption checked against ACR PI-RADS v2.1.
- **Download URL (PMC CDN):** https://cdn.ncbi.nlm.nih.gov/pmc/blobs/202b/8252188/9b2b7ee2a5c5/SAJR-25-2062-g004.jpg
- **File:** `scott2021_fig4.jpg`, JPEG, 140,922 bytes, **788 x 932 px**
- **Patient-identifying information:** none visible.

### Figures 6 and 7 (not requested, noted for completeness)
These captions cite reference 10, which is likely the ACR PI-RADS v2.1 schematics. Treat both as UNCLEAR or possibly third-party, and do not use them without further checking.

**Attribution:**
> Scott R, Misser SK, Cioni D, Neri E. PI-RADS v2.1: What has changed and how to report. S Afr J Rad. 2021;25(1):a2062. https://doi.org/10.4102/sajr.v25i1.2062. Figure 3 / Figure 4. © 2021 The Authors. Licensee AOSIS. Licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). [Unmodified / or state changes]

---

## 3. Boellaard et al. 2025 (Diagnostics, MDPI)

- **Title:** Comparing AI and Manual Segmentation of Prostate MRI: Towards AI-Driven 3D-Model-Guided Prostatectomy
- **Authors (as published):** Thierry N. Boellaard, Roy van Erck, Sophia H. van der Graaf, Lisanne de Boer, Henk G. van der Poel, Laura S. Mertens, Pim J. van Leeuwen, Behdad Dashtbozorg
- **Journal:** Diagnostics, 2025, vol. 15, no. 9, article 1141 (published 2025-04-30 per JATS; issue May 2025)
- **DOI:** 10.3390/diagnostics15091141
- **Publisher page:** https://www.mdpi.com/2075-4418/15/9/1141
- **PMC:** PMC12071633, https://pmc.ncbi.nlm.nih.gov/articles/PMC12071633/ (PMID 40361959)
- **Copyright and licence text** (identical on the publisher page and in the JATS XML):
  > © 2025 by the authors. Licensee MDPI, Basel, Switzerland. This article is an open access article distributed under the terms and conditions of the Creative Commons Attribution (CC BY) license (https://creativecommons.org/licenses/by/4.0/).
- **Ethics:** IRB approval was obtained (NKI-AVL, IRBd25-011), and informed consent was obtained from all subjects.
- No figure carries a third-party credit line, and the text contains no "adapted/reproduced from" statements.

### Figure 1: REUSABLE (CC BY 4.0, with attribution)
- **Caption (full):** "From left to right: Boundary segmentation on T2-weighted MRI and segmentation mask, and 3D representation of prostate (in green) and tumor (in red)."
- **Download URL (publisher):** https://www.mdpi.com/diagnostics/diagnostics-15-01141/article_deploy/html/images/diagnostics-15-01141-g001.png
- **File:** `boellaard2025_fig1.png`, PNG, 1,165,853 bytes, **4125 x 1401 px**
- **Patient-identifying information:** none visible.

### Figure 2: REUSABLE (CC BY 4.0, with attribution)
- **Caption (full):** "An example of missed lesion (false negative) by the fully automated AI method, where lesion is annotated by the radiologist (in yellow) on T2 hypointense area in the peripheral zone in the right apex with corresponding high signal on the high-B-value DWI and low signal on the ADC and on the DCE early enhancement."
- **Panels:** T2, DWI, ADC and DCE, with a yellow lesion contour on the T2 panel.
- **Note:** this figure is an AI **false-negative** example, not just a demonstration of the sequences. Our caption should say so.
- **Download URL (publisher):** https://www.mdpi.com/diagnostics/diagnostics-15-01141/article_deploy/html/images/diagnostics-15-01141-g002.png
- **File:** `boellaard2025_fig2.png`, PNG, 901,919 bytes, **4288 x 941 px**
- **Patient-identifying information:** none visible.

### Figure 4: REUSABLE (CC BY 4.0, with attribution)
- **What it shows:** two side-by-side axial T2 images of the same case. One shows the radiologist's manual segmentation (prostate green, tumour yellow). The other shows the fully automated AI segmentation (prostate red, tumour orange).
- **Caption (full):** "An example of prostate segmentation and tumor segmentation by a radiologist on the left, compared to fully automated AI method output on the right. Green: Prostate segmentation by radiologist, Yellow: Tumor segmentation by radiologist, Red: Prostate segmentation by fully automated AI, Orange: Tumor segmentation by fully automated AI."
- **Download URL (publisher):** https://www.mdpi.com/diagnostics/diagnostics-15-01141/article_deploy/html/images/diagnostics-15-01141-g004.png
- **File:** `boellaard2025_fig4.png`, PNG, 829,149 bytes, **3157 x 1313 px**
- **Patient-identifying information:** none visible.

**Attribution:**
> Boellaard TN, van Erck R, van der Graaf SH, de Boer L, van der Poel HG, Mertens LS, van Leeuwen PJ, Dashtbozorg B. Comparing AI and Manual Segmentation of Prostate MRI: Towards AI-Driven 3D-Model-Guided Prostatectomy. Diagnostics. 2025;15(9):1141. https://doi.org/10.3390/diagnostics15091141. Figure 1 / 2 / 4. © 2025 by the authors. Licensee MDPI, Basel, Switzerland. Licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). [Unmodified / or state changes]

---

## Summary table

| File | Figure | Classification | Source | Size (bytes) | Pixels |
|---|---|---|---|---|---|
| montagne2021_fig1.jpg | Montagne 2021 Fig 1 | REUSABLE CC BY 4.0 | PMC CDN | 90,179 | 598 x 510 |
| scott2021_fig3.jpg | Scott 2021 Fig 3 | REUSABLE CC BY 4.0 | PMC CDN | 90,703 | 787 x 376 |
| scott2021_fig4.jpg | Scott 2021 Fig 4 | REUSABLE CC BY 4.0 (caption wording caution) | PMC CDN | 140,922 | 788 x 932 |
| boellaard2025_fig1.png | Boellaard 2025 Fig 1 | REUSABLE CC BY 4.0 | MDPI | 1,165,853 | 4125 x 1401 |
| boellaard2025_fig2.png | Boellaard 2025 Fig 2 | REUSABLE CC BY 4.0 | MDPI | 901,919 | 4288 x 941 |
| boellaard2025_fig4.png | Boellaard 2025 Fig 4 | REUSABLE CC BY 4.0 | MDPI | 829,149 | 3157 x 1313 |

Nothing was cropped from a PDF. All six files are unmodified publisher or PMC images.
