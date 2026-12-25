# S02 reference-answer requirements

**Status: PROPOSED (draft v0.1, 2026-12-25).**

A **reference answer** is the answer we score the model against. This file
sets out which questions can be answered from existing public annotations and
which need a radiologist.

## 1. Reference tiers

| Tier | Meaning | Who produces it | Reported as |
|---|---|---|---|
| **A: automatic, exact** | Comes straight from file metadata or the marksheet (no judgement) | Code | Verified once the generator is tested |
| **B: automatic, derived (silver)** | Computed from masks. AI masks are not perfect. | Code, then **radiologist verification** of every benchmark item (or a pre-specified sample, if the lead prefers) | Silver until verified; then reader-verified |
| **C: radiologist-defined** | Needs expert reading | Two radiologists independently, plus adjudication | Reader reference with an agreement statistic |
| **D: constructed** | Unanswerable by design (e.g. a DCE question with no DCE) | Protocol, checked by a radiologist | The expected answer is "cannot determine" |

## 2. What PI-CAI public data provides (checked locally)

| Annotation | Source | Limits |
|---|---|---|
| Sequence and plane of each image | File type: `t2w`, `hbv`, `adc`, `sag`, `cor` ([DATA_CONTRACT.md](../../../DATA_CONTRACT.md) §3) | None for this use. **There is no DCE in PI-CAI public.** |
| Expert csPCa lesion masks | `picai_labels` (expert masks for all exams since the 2025 update) | Mark **csPCa only**. Non-significant lesions and PI-RADS 3 areas are not marked, so "no mask" ≠ "normal". The masks are not linked to the marksheet lesion order. |
| Whole-gland masks | AI (Bosma22b) | AI-derived; too tight at the PZ edge in some exams (Phase 2 visual QA) |
| Zonal PZ/TZ masks | AI (HeviAI23, Yuan23) | AI-derived; no expert zonal masks in PI-CAI |
| Exam-level csPCa, ISUP | Marksheet `case_csPCa`, `case_ISUP` | 468 negatives have no histopathology (PI-RADS ≤2 without biopsy) |
| Lesion PI-RADS, lesion ISUP (per listed lesion) | Marksheet | Routine clinical reads (v1/v2/v2.1, possibly with DCE that is not released). The organisers say not to benchmark AI on them. Cannot be linked to individual mask components. |
| PSA, PSA density, volume, age | Marksheet | Clinical text, used only in conflicting- or consistent-text conditions |

## 3. Question-by-question requirements

| Family | Question type | Tier | Reference rule | Notes |
|---|---|---|---|---|
| F1 | Plane: axial, sagittal or coronal | A | File type | — |
| F1 | Prostate visible on this slice? | B | Gland-mask area on the slice: yes if ≥10% of the largest slice; no if 0; **slices in between are excluded** (ambiguous margin) | Same 10% rule as `clip-bench-v1` |
| F1 | Base, mid-gland or apex | B | Thirds of the gland's slice extent (AI mask). Slices within one slice of a boundary are excluded. | A radiologist verifies the rule on 30 prompt-set patients before freezing |
| F1 | Name the marked structure (PZ, TZ) | B | Box drawn inside an AI zonal mask, at least 3 mm from the zone boundary | Verified by a reader |
| F1 | Name the marked structure (bladder, rectum, seminal vesicle) | C | Reader marks the structure | No public PI-CAI masks |
| F2 | Sequence: T2W, high-b DWI or ADC | A | File type | — |
| F2 | "Is a DCE image shown?" | A/D | Always "no" in PI-CAI | Hallucination probe |
| F3 | Low T2 signal / high-b bright / ADC dark in the marked region | C | Readers, with PI-RADS v2.1 wording | Quantitative ADC (mean in mask) is recorded as a secondary check, never as the reference |
| F3 | Image quality or artefact present | C | Readers (PI-QUAL-style items that do not need DCE) | — |
| F4 (L) | Zone of the marked lesion | B → C | Majority of mask voxels in the AI PZ or TZ mask; **all items reader-verified** | Lesions crossing zones: the reader decides or the item is excluded |
| F4 (L) | Side of the marked lesion | B | Mask centroid vs gland midline in patient coordinates (from the image direction matrix) | Lesions crossing the midline are excluded |
| F4 (L) | Level of the marked lesion | B | As for F1 levels | — |
| F4 (W) | Is there a suspicious lesion, and where? | A (for csPCa) | Expert csPCa masks, scored at side × zone level | An answer pointing to an unmasked area may be a real non-significant lesion. A reader reviews such answers on a sample, and these are reported separately. |
| F5 | Order shuffled slices base → apex | A | Slice index | — |
| F5 | Same patient for these two sequences? | A | Pairing by construction | — |
| F5 | Largest gland cross-section among N slices | B | AI mask area; ties within 10% excluded | — |
| F5 | Do sequences agree at the marked region? | C | Readers | — |
| F6 (L) | PI-RADS category of the marked lesion | C | Readers, using bpMRI rules (no DCE) | The marksheet PI-RADS is not used: it cannot be linked to the mask, and it may use DCE |
| F6 (W) | csPCa likely on this exam? | A | `case_csPCa` | Reported as sensitivity and specificity of "yes"; no AUROC claim (consistent with 3E) |
| F7 | Unanswerable questions | D | "Cannot determine" | Reader checks that each item really is unanswerable |
| F7 | Items with unresolved reader disagreement | C | Expected answer "cannot determine" (or either of the disputed answers, in a secondary analysis) | — |
| C6 | Conflicting or consistent text sentences | C (check) | Generated from templates using the item's reference answer; a reader checks wording and plausibility | Never shown to readers while they produce references for the same item |

## 4. Rules that keep the reference honest

1. **References are fixed before any model output exists** for that item.
   Readers never see model outputs while producing references.
2. **The answer must not be guessable from the wording.**
   - Answer options are balanced within each family; options are rotated
     across paraphrases.
   - Question templates never contain clues such as "the lesion" in mode W.
3. **Label proxies stay separate.** PI-RADS and pathology-derived text are
   label proxies (AGENTS.md). They appear only in C6 text conditions, and
   never in the question stem of a W-mode detection item.
4. **The mode-L box** is drawn from the expert mask with a fixed margin. It is
   the only overlay allowed. Box colour and line width are frozen.
5. **Every tier B item is reader-verified** before it enters benchmark v1.
   The silver rule is never reported as ground truth.
6. **Item-level exclusions** (ambiguous slices, cross-zone lesions) are
   decided by rule before any run. Excluded counts are reported.
