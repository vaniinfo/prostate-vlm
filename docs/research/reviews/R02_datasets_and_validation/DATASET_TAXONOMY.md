# R02 dataset taxonomy (draft v0.1, for review)

**Source:** every fact comes from the authoritative
[dataset registry](../../../DATASET_REGISTRY.md) (verified 2026-12-25).
- **Publisher-reported** numbers are marked (P).
- **Our own measurements** are marked (M). They exist only for PI-CAI public
  and Prostate-MRI-US-Biopsy.
- Published-literature findings are kept in a separate file:
  [LITERATURE_INVENTORY.md](LITERATURE_INVENTORY.md).

## 1. Counting rule: collections are not cohorts

The registry has 33 records but only **23 independent collections** (updated
2026-12-25 after the R02 literature search added 6 records). The other 10 are
derivatives, subsets, unreleased parts of another collection, or have unverified
provenance.
Even some "independent" collections share patients:

```mermaid
flowchart TB
    PX["PROSTATEx (TCIA)<br/>346 subjects (P)"] --> PX2["PROSTATEx-2"]
    PX --> PXM["PROSTATEx_masks"]
    PX --> PXH["Seg-HiRes"]
    PX --> PXZ["Seg-Zones"]
    PX -->|"328 of its exams inside (M, P: picai_labels;<br/>corroborated by Murugesan 2024)"| PC["PI-CAI public<br/>1,500 exams (P, M)"]
    PC --> MR["MedRationale (derived,<br/>data not released)"]
    PC -.->|"same study, unreleased"| PCH["PI-CAI hidden cohorts"]
    PCI["ProCAncer-I"] -.->|"'first dataset released<br/>to PI-CAI' (P): possible"| PC
    PD["PROSTATE-DIAGNOSIS"] --> NCI["NCI-ISBI 2013"]
    P3T["PROSTATE-3T"] --> NCI
    PX --> CN["Cancer-Net PCa-Data<br/>(synthetic, derived)"]
    P3T -.->|"claimed by Sunoqrot 2022;<br/>doubtful (dates differ)"| PC
```
*Original diagram. Solid arrow = documented containment or derivation.
Dashed = possible or unreleased.*

**Collections from the same institution may share patients without any
public mapping.** These overlaps are possible but undocumented:
- **Radboudumc:** PI-CAI, PROSTATEx, PROMISE12 (RUNMC part), PROSTATE-3T,
  MSD Task05.
- **UCL:** PROMIS, μ-RegPro, PROMISE12 (UCL part).

## 2. Taxonomy by primary purpose

| Class | Collections (registry ids) | What they can test |
|---|---|---|
| **D: diagnostic cohorts with histopathology** | `picai_public`, `prostate_mri_us_biopsy` (UCLA), `ucsf_prostatemr`, `prostatex`, `prostate158`, `promis`, `bimcv_prostate`, `procancer_i` | csPCa detection and classification (DET); some LOC and INT |
| **S: segmentation and anatomy** | `promise12`, `prostate_3t`, `nci_isbi_2013`, `msd_task05`, PROSTATEx-derived masks, `qin_prostate_repeatability` | ANA, QNT (volume) |
| **R: radiology–pathology correlation** | `prostate_mri_tcia`, `fused_mri_pathology` | LOC against whole-mount histology (small) |
| **A: acquisition and reconstruction** | `fastmri_prostate` (raw k-space; PI-RADS without pathology) | Image formation; reader-score tasks only |
| **G: registration and guidance** | `mu_regpro` | MR–ultrasound registration |
| **T: therapy and other** | `lund_probe` (radiotherapy), `cmb_pca` (multimodal metastatic) | Outside diagnostic MRI AI |
| **X: older or limited** | `prostate_diagnosis` (1.5 T, 2008-era), `qin_prostate` (retired) | Historical; small |

(Capability codes follow the R01
[capability taxonomy](../R01_foundation_models/CAPABILITY_TAXONOMY.md).)

## 3. Taxonomy by text availability (decides VLM suitability)

| Text type | Collections | Notes |
|---|---|---|
| **Genuine clinical radiology reports, public** | **None found** | The central gap for vision–language evaluation |
| Clinical report content, not inspected | `prostate_diagnosis` (MRI report "for most subjects" in XLS); `promis` (MRI report **forms**, PDF, Likert proforma; application needed) | Content and quality unknown (P) |
| Research reports written for a study | `medrationale` (research PI-RADS reports; **not released**) | Not clinical-care text |
| Structured measurements | `qin_prostate_repeatability` (DICOM SR) | Not narrative |
| Structured labels only | All others | Text can only be **templated** from labels. That creates leakage risk (see our observations). |

## 4. Taxonomy by reference standard for "negative"

This is the axis that most changes what an AUROC means. Details:
[REFERENCE_STANDARD_COMPARISON.md](REFERENCE_STANDARD_COMPARISON.md).

| Negative type | Collections |
|---|---|
| N1: MRI-negative, **not biopsied** (imaging-only negative) | `picai_public` (PI-RADS ≤ 2 without biopsy) |
| N2: biopsied, benign or low-grade | `prostate_mri_us_biopsy`, `ucsf_prostatemr`, `prostatex` (biopsied findings) |
| N3: template-mapping biopsy in **every** man (including MRI-negatives) | `promis` |
| N4: prostatectomy (whole-mount) | `prostate_mri_tcia`, `fused_mri_pathology` (small; positives selected) |
| N5: no pathology (reader score only) | `fastmri_prostate` |
| Unclear | `bimcv_prostate` (label provenance unclear), `prostate158` (csPCa defined as GG ≥ 1 by the authors) |

## 5. Taxonomy by known model-pretraining exposure

These are documented uses, taken from the model papers via the registry. The
details are in the R01 evidence and the
[UCSF overlap review](../../../UCSF_DATASET_FEASIBILITY.md#4-foundation-model-overlap-ucsf).

| Collection | Known use in foundation-model pretraining or training |
|---|---|
| PI-CAI public | Pretraining of Triad and ProFound (1,500 PI-CAI cases), among others. ProViCNet's paper uses PI-CAI as an external test, but its released code and checkpoint names conflict with that; this is unresolved ([PROVICNET_PROVENANCE_EVIDENCE.md](../../../PROVICNET_PROVENANCE_EVIDENCE.md)). |
| Prostate-MRI-US-Biopsy | Triad, VoxForge pretraining. **PI-CAI-2B (SCARLET-1) training** (UCLA Medical Center). ProViCNet uses it as an external test. Fine-tuned on in arXiv 2611.04155. |
| UCSF ProstateMR | **PI-CAI-2B training**; Park et al. fine-tuning; possibly EmbeddingProstate |
| PROSTATE-MRI, Fused-MRI-Pathology, fastMRI prostate, BIMCV | Triad pretraining |

**Consequence:** "external" is a property of a **model–dataset pair**, not of
a dataset alone.
