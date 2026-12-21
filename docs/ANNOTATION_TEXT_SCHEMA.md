# Annotation-derived clinical text: schema `b1-0.1`

Status: schema and generator implemented in Phase 2 (2026-12-21):
[`text.py`](../src/prostate_vlm/data/text.py).
**No contrastive training has been started.** That is Phase 4, after review.

**Naming.** This material is called **annotation-derived clinical text** (Track
B1). It is generated from structured dataset annotations. It is **not** an
authentic radiology report. Retrieval or matching on it is **not** evidence
that a model understands real reports (see [RESEARCH_QUESTIONS.md](RESEARCH_QUESTIONS.md),
RQ3).

## 1. Guarantees

1. **Verified sources only.** Text is generated from contract fields
   ([DATA_CONTRACT.md](DATA_CONTRACT.md)), which come from the dataset files.
2. **Traceability.** Every sentence is a `Statement` recording:
   - its `concept`;
   - its structured `value`;
   - the `source_fields` it was generated from (e.g. `lesions[1].pirads`);
   - the kind of evidence: `radiology`, `pathology`, `clinical`, `expert_mask`
     or `acquisition`.
3. **No invented imaging features.** Concepts the datasets do not annotate are
   never produced (§3). A test checks for forbidden words in every variant.
4. **Missing ≠ negative.**
   - A missing value becomes "PSA density not available", never "normal".
   - An MRI-negative exam without biopsy says "no histopathology". It never
     says "benign".
5. **PI-RADS and pathology stay separate.**
   - They are always different sentences with different evidence types.
   - Suspicion scores on other scales are named ("UCLA … suspicion score") and
     never converted to PI-RADS.
6. **Equivalence is explicit.**
   - Paraphrase templates give different wordings of the same facts.
   - All wordings share one `canonical_key`, a hash of the sorted
     (concept, value) pairs.

## 2. Concepts that can be represented

| Concept | Evidence | PI-CAI | Prostate-MRI-US-Biopsy |
|---|---|---|---|
| `sequences_available` | acquisition | ✔ | ✔ |
| `n_mri_lesions` | radiology | ✔ (lesions with a reported PI-RADS) | ✔ (UCLA targets) |
| `max_pirads`, `lesion_pirads` | radiology | ✔ (routine PI-RADS v1/v2/v2.1) | ✘ (no PI-RADS) |
| `lesion_other_score` | radiology | — | ✔ (UCLA 1–5, named as such) |
| `lesion_histopathology_only` | pathology | ✔ (PI-RADS `N/A` lesions) | — |
| `histopath_type` | pathology | ✔ | ✔ (SysBx / FusionBx) |
| `case_isup`, `cspca` | pathology | ✔ | ✔ (derived, see DATA_CONTRACT §4) |
| `n_mask_lesions`, `mask_lesion_volume` | expert_mask | ✔ (csPCa lesions only) | (target ROIs, not csPCa: not generated as csPCa statements) |
| `psa`, `psad`, `prostate_volume`, `age` | clinical | ✔ (as stated in the source) | PSA, volume ✔; PSAD, age ✘ |

## 3. Concepts that cannot be represented (`NOT_REPRESENTABLE`)

| Concept | Why not |
|---|---|
| T2 signal (hypo/hyperintensity) | Not annotated in either dataset |
| Restricted diffusion / ADC judgement | Not annotated |
| Enhancement | No DCE in PI-CAI; not annotated |
| Extraprostatic extension, seminal vesicle invasion | Not annotated |
| Lesion zone (PZ/TZ) | No expert zone label per lesion. Only AI zonal masks exist; using them would make the text partly AI-derived (possible later, with `ai_model` provenance). |
| PI-RADS sector, side or level | Sector maps not provided. Could be derived from mask centroids plus a gland mask, but that is a derivation, not an annotation. |
| Reported lesion diameter | Not provided (mask volume is *measured*, not reported) |
| Which mask component is which table lesion | Not linked in the sources (DATA_CONTRACT §1) |

## 4. Variants (leakage control)

| Variant | Design name ([EXPERIMENTAL_DESIGN.md](EXPERIMENTAL_DESIGN.md) §3.1) | Removes | Use |
|---|---|---|---|
| `full` | B1-full | nothing | Upper bound that demonstrates leakage only |
| `target_free` | **B1-noTarget** | csPCa, ISUP, sampling type, histopathology-only lesions, expert csPCa masks, **PI-RADS and UCLA scores** | Main Study 2 condition |
| `radiology_only` | (extra) | everything except acquisition and the MRI lesion list with suspicion scores | "Radiology text" comparison. Contains PI-RADS, so it is strongly label-correlated. |
| B1-shuffled | B1-shuffled | (pairing, not text) | Negative control. Texts are re-paired across patients at training time (Phase 4). |

## 5. Examples

These texts come from the **synthetic phantom** dataset
(`prostate_vlm.data.synthetic`), not from patients. Templates use
`template_seed = 0`.

> **csPCa-positive exam, `full`.** Biparametric MRI with axial T2-weighted,
> high b-value DWI, ADC map. 1 lesion(s) listed on MRI. Highest PI-RADS score:
> 5\. MRI lesion 1: PI-RADS 5. Lesion 2 was found on histopathology but was not
> identified on MRI. Tissue was obtained by systematic and MRI-targeted biopsy.
> Highest ISUP grade group on histopathology: 3. Clinically significant
> prostate cancer present (ISUP 2 or higher). 1 expert-delineated csPCa
> lesion(s). Delineated lesion 1 volume: 0.37 mL. PSA 8.1 ng/mL. PSA density
> 0.15 ng/mL/mL. Prostate volume 54 mL. Age 65 years.
>
> **Same exam, `target_free`.** Biparametric MRI with axial T2-weighted, high
> b-value DWI, ADC map. 1 lesion(s) listed on MRI. PSA 8.1 ng/mL. PSA density
> 0.15 ng/mL/mL. Prostate volume 54 mL. Age 65 years.
>
> **Same exam, `radiology_only`.** Biparametric MRI with axial T2-weighted, high
> b-value DWI, ADC map. 1 lesion(s) listed on MRI. Highest PI-RADS score: 5.
> MRI lesion 1: PI-RADS 5.
>
> **MRI-negative exam without biopsy, `full`, `template_seed = 1`.** Available
> sequences: axial T2-weighted, high b-value DWI, ADC map. The MRI assessment
> listed no suspicious lesion. No biopsy or prostatectomy was recorded. csPCa:
> absent (MRI-negative, not biopsied). Expert annotation outlines 0 csPCa
> lesion(s). Serum PSA: 8.1 ng/mL. PSA density: 0.15. Gland volume: 54 mL.
> Patient age: 65.

Each text is stored as JSON with its statements. Real-data texts are written
to `<data_root>/interim/<dataset>/<tag>/annotation_text.jsonl` (git-ignored):

```json
{"exam_key": "...", "variant": "full", "schema_version": "b1-0.1",
 "label": "annotation-derived clinical text", "canonical_key": "b3e311b2fc97f9c7",
 "statements": [{"concept": "max_pirads", "value": 5, "text": "Highest PI-RADS score: 5.",
                 "evidence": "radiology", "source_fields": ["max_pirads"], "status": "reported"}, ...]}
```

## 6. Duplicates and clinically equivalent descriptions (measured)

**Method.** Text was generated for all 1,500 PI-CAI exams from the full
data-contract records (clinical table plus expert masks), with the current
generator. Reproduced by `scripts/annotation_text_analysis.py`; the full
analysis is in [ANNOTATION_TEXT_ANALYSIS.md](ANNOTATION_TEXT_ANALYSIS.md).

> **Correction (Phase 3).** An earlier version of this table reported 7
> distinct `target_free` texts and 101 `radiology_only` texts for PI-CAI. Those
> numbers came from a report generated *before* pathology-derived statements
> (for example "lesion found on histopathology but not on MRI") were moved to
> the target concepts. They therefore included label leakage. The current,
> leakage-free generator gives **4** and **73**. The PI-CAI `full` row also
> changed (338 → 542) because the count now includes mask-derived statements.
> The Prostate-MRI-US-Biopsy numbers were already correct.

**How to read the table.**
- "Canonical groups" counts distinct sets of facts.
- "Exams in label-mixed groups" counts exams whose identical-fact group
  contains both csPCa-positive and csPCa-negative exams.

| Variant | Clinical numbers included | Distinct texts (= canonical groups) | Largest group | Exams in groups > 1 | Exams in label-mixed groups |
|---|---|---|---|---|---|
| `full` | yes | 1,500 | 1 | 0% | 0 |
| `full` | no | 542 | 355 | 69% | 0 |
| `target_free` | yes | 1,500 | 1 | 0% | 0 |
| `target_free` | **no** | **4** | **1,095** | **100%** | **1,500** |
| `radiology_only` | either | 73 | 405 | 98% | 1,305 |

**Prostate-MRI-US-Biopsy** (all 1,037 exams, from the full data-contract
records):

| Variant | Clinical numbers included | Distinct texts | Largest group | Exams in groups > 1 | Exams in label-mixed groups |
|---|---|---|---|---|---|
| `full` | yes | 974 | 21 | 7% | 0 |
| `full` | no | 210 | 92 | 88% | 0 |
| `target_free` | yes | 961 | 39 | 8% | 0 |
| `target_free` | **no** | **15** | **728** | **100%** | **1,003** |
| `radiology_only` | either | 68 | 288 | 97% | 950 |

The pattern is the same as in PI-CAI: without numbers, label-free text
collapses to a handful of templates.

**What this means for Study 2.** These are findings that must shape the Phase 4
design.

1. **Label-free annotation text carries almost no image-grounded information
   in PI-CAI.**
   - Without clinical numbers, B1-noTarget text takes only 4 values ("N
     lesion(s) listed on MRI", N = 1–4).
   - With clinical numbers, every text is unique, but only because of PSA, age
     and volume. Those are patient-level covariates, not image content.
   - A contrastive model trained on B1-noTarget would mostly learn to predict
     the PSA, PSA density, prostate volume and age written in the text, plus
     the lesion count.
   - Comparisons E3 (structured labels) and E2 (image-only SSL) are therefore
     essential baselines for E4.
2. **Mask-derived statements leak the label.** PI-CAI expert masks exist only
   for csPCa lesions, so "N delineated lesions" and lesion volumes reveal the
   outcome. They are excluded from B1-noTarget.
3. **False negatives are pervasive** in every low-information variant. Plain
   InfoNCE would treat exams with identical texts as negatives of each other.
   Multi-positive or supervised-contrastive objectives that use
   `canonical_key` groups (`find_equivalence_groups`) are required, not
   optional.
4. **Image-grounded, label-free concepts** that could make B1 text more
   informative without leakage would require AI-derived or geometric
   derivations, with explicit `ai_model` provenance. Examples: gland volume
   from the gland mask, or zonal volumes. That is a design decision for the
   Phase 4 review, not something to add silently.

Duplicate statistics for each pilot subset are also written to every
inspection report (`dataset_report.json → annotation_text`).
