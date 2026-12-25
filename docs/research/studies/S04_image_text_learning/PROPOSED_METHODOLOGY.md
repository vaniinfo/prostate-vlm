# S04 proposed methodology (draft v0.1)

**Status: PROPOSED (2026-12-25). Not approved.**
- **Phase 4 is not authorized.**
- No model is trained, no report is reconstructed, and no pathology label
  enters pretraining.

## 1. Question

**Main question:** does clinically meaningful language add information about
prostate MRI images **beyond the structured labels that the same language
contains**?

**Sub-questions:**
1. With public data, where the only text is annotation-derived: does writing
   label-free concepts as text change the learned representation compared
   with giving the same concepts as labels? (Expected answer: no.)
2. With genuine reports (future, partner data): does report text with label
   statements removed give better image representations than structured
   fields extracted from the same reports, at the same images and compute?

## 2. Arms (same images, same encoder, same compute, same seeds)

| Arm | Supervision during pretraining | Information content | Data | Status |
|---|---|---|---|---|
| **E2** | Image-only self-supervision (e.g. a 3D DINO/SimCLR-style objective) | Images only | PI-CAI development pool | Public data |
| **E3** | Structured labels: one head per **label-free concept** (number of lesions listed on MRI; AI gland and zonal volume bins; sequence/plane metadata) | Concept set C | Same | Public data |
| **E4-MP** | Templated text from exactly concept set C, multi-positive / supervised-contrastive loss | C written as words | Same | Public data |
| E4-InfoNCE | Same text, plain CLIP loss | C | Same | **Negative control** (known to fight repeated texts) |
| E4-shuffle | E4-MP with text re-paired at random across exams | None (destroyed) | Same | **Control** |
| E4-wordorder | E4-MP with the word order permuted within each text | C as a bag of words | Same | **Control** |
| TAB | No image. Concept set C as tabular features → lookup or logistic model | C only | Same | **Control** (what the text alone knows) |
| E1 | csPCa-supervised CNN (existing, locked) | csPCa label | Existing | **Reference only.** Not retrained. |
| **E5-text** | Genuine reports, **cleaned** of label statements (§4), multi-positive or InfoNCE as appropriate | Clinical language minus label sentences | Partner data | Future |
| **E5-struct** | Structured fields extracted from the **same** cleaned reports (location, size, signal descriptors), as label heads | The same facts as labels | Partner data | Future: **the matched comparator for E5-text** |
| E5-shuffle | E5-text re-paired at random | None | Partner data | Future control |

**Why concept set C excludes csPCa, ISUP, PI-RADS and biopsy type:**
- These are the evaluation target or its proxies.
- Putting them into pretraining would be **pathology-label leakage** and
  would make "representation quality" mean "memorised the label".
- The lesion count is a weak MRI-read proxy (lookup AUROC 0.554). It is
  kept, as in Option B, but reported as such.
- A sensitivity arm without the lesion count is planned.

## 3. Matching rules (what makes a comparison fair)

| Matched element | Rule |
|---|---|
| Images | The same exams, the same preprocessing (`v1_ds2` cache), the same augmentations |
| Encoder | The same 3D architecture and initialization for every arm |
| Compute | The same number of optimizer steps and the same batch size; a fixed GPU-hour budget per arm |
| Information | E3 vs E4 share concept set C exactly. E5-text vs E5-struct share the same reports. |
| Seeds and folds | 3 seeds × `picai_dev_cv5_v1` folds. Pretraining uses **training-fold exams only** in each fold. |
| Hyperparameters | One small grid per arm, chosen on inner validation only, of the same size for every arm |
| Probes | Identical linear-probe protocol for every arm (nested CV, the C grid from `clip-bench-v1`) |

## 4. Label-leakage controls

1. **No pathology or PI-RADS in pretraining signals** for E2–E4 (§2).
2. **For genuine reports (E5)**, before any use:
   - remove or mask sentences that state PI-RADS, Likert, Gleason/ISUP,
     biopsy or pathology results, or management recommendations;
   - train two variants: with and without the impression section;
   - **re-run the lookup test** on the cleaned text. If the cleaned text
     still predicts csPCa much better than the label-free baseline, report
     it as residual leakage and treat it as a confound.
3. **Do not add label prompts to the text loss.** EmbeddingProstate added a
   csPCa text-prompt loss on labelled exams.
4. **The text-only lookup baseline is reported next to every text arm.**
5. **Biopsy-verified subgroup.** 43.5% of PI-CAI negatives were never
   biopsied (PI-RADS ≤ 2), so their label depends on the MRI read. Every
   result is repeated on biopsy-verified exams.
6. **No external data in development.** No UCLA, UCSF or research-test data
   in pretraining or model selection.

## 5. Evaluation framework: retrieval is not understanding

| Layer | What it measures | Endpoints | Interpretation rule |
|---|---|---|---|
| **L1 Alignment (retrieval)** | Whether image and text embeddings match | Image→text and text→image R@1/5/10, **with chance level**, and retrieval among canonical text groups | Retrieval gains alone are reported as *alignment*, never as image understanding. With 4 distinct texts, chance R@1 is about 0.58. |
| **L2 Label efficiency (frozen probe)** | Whether the representation makes csPCa linearly separable | Linear-probe AUROC on development CV with 5%, 10%, 25%, 50% and 100% of labels | **The primary image-understanding endpoint** |
| **L3 Non-label concepts** | Whether the representation encodes anatomy and acquisition | Probes for zone volumes, lesion side (from expert masks, as a probe target only), sequence | Checks for information the text omits (as RAD-DINO showed) |
| **L4 Localization and grounding** | Whether attention or similarity maps point to the gland or lesion | Pointing game / overlap with expert masks (evaluation only); S02-style mismatched-image tests | Text may help localization (Müller 2022), so it is tested separately |
| **L5 Shortcut probes** | Whether the embeddings encode site, vendor or template artefacts | Decodability of centre and vendor; the effect of shuffled text | High decodability is a warning, not a result |

**Pre-registered primary comparison (public data):**
- L2 AUROC at 10% labels, E4-MP − E3.
- Equivalence margin ±0.03, judged with TOST on a cluster bootstrap over
  patients.
- **Expected:** equivalent.
- **Secondary:** E2 vs E3; E4-MP vs E4-shuffle (if these are not different,
  the text carries no usable signal).

**Primary comparison for partner data (future):**
- L2 AUROC, E5-text − E5-struct.
- A difference counts only if the CI excludes 0 **and** E5-text beats
  E5-shuffle.

**Look budget:**
- All model selection uses development CV.
- At most one look at the PI-CAI research test for locked arms, with
  approval and logging.
- No UCLA look without a separate pre-specified protocol.

## 6. What a result would mean

| Result | Meaning | Not meaning |
|---|---|---|
| E3 ≈ E4-MP ≈ TAB-level | Templated text adds nothing beyond its labels (expected) | "Language never helps" |
| E4-MP > E3 | The loss or the text-encoder prior helps optimization | "Clinical language adds knowledge" (the information is identical) |
| E2 ≥ E3/E4 | Weak labels add little over image-only SSL at this scale | — |
| E5-text > E5-struct > E2 | Report language carries image-relevant information beyond its extractable fields | Clinical benefit |
| E5-text ≈ E5-struct | The value of reports lies in their structured content | — |
