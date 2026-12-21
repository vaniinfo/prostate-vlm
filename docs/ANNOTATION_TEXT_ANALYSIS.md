# Annotation-derived clinical text: content analysis

Status: Phase 3 follow-up to Phase 2 (2026-12-21). This analysis does not
finalize the Phase 4 approach. Study 2 stays active.

- **Generator:** `src/prostate_vlm/data/text.py` (schema `b1-0.1`).
- **Analysis script:** `scripts/annotation_text_analysis.py`. It writes the
  aggregate report `outputs/reports/annotation_text_analysis.json` (not
  committed; regenerate it with the script).
- **Terminology:** this text is *annotation-derived clinical text*, built from
  structured dataset fields. It is not a radiology report.

> **Correction to Phase 2.** Phase 2 reported 7 distinct label-free PI-CAI
> texts and 101 `radiology_only` texts. Those numbers came from a report
> generated before pathology-derived statements (for example "lesion found on
> histopathology but not on MRI") were reclassified as target concepts, so they
> contained label leakage. The correct, leakage-free numbers are **4** and
> **73**. [ANNOTATION_TEXT_SCHEMA.md](ANNOTATION_TEXT_SCHEMA.md),
> [EXPERIMENTAL_DESIGN.md](EXPERIMENTAL_DESIGN.md) and
> [PHASE_2_SUMMARY.md](PHASE_2_SUMMARY.md) have been corrected. The conclusion
> is unchanged, but stronger: label-free PI-CAI text is almost uninformative.

## 1. Templates and source fields

Each fact (*concept*) has one or two wordings (templates). Wordings of the
same fact share a `canonical_key`, so they count as one description.

| Concept | Templates | Source field(s) | Evidence | In `target_free`? | In `radiology_only`? |
|---|---|---|---|---|---|
| `sequences_available` | 2 | `sequences` | acquisition | yes | yes |
| `n_mri_lesions` (incl. "none listed") | 2 + 2 | `lesions` | radiology | yes | yes |
| `max_pirads` | 2 | `max_pirads` | radiology | no (target) | yes |
| `lesion_pirads` | 2 | `lesions[i].pirads` | radiology | no (target) | yes |
| `lesion_other_score` (e.g. UCLA) | 2 | `lesions[i].other_score` | radiology | no (target) | yes |
| `lesion_histopathology_only` | 1 | `lesions[i].pirads_status` | pathology | no (target) | no |
| `histopath_type` (incl. "none") | 2 + 2 | `histopath_type` | pathology | no (target) | no |
| `case_isup` (incl. benign) | 2 + 2 | `case_isup` | pathology | no (target) | no |
| `cspca` (3 forms) | 2 each | `case_cspca`, `label_provenance` | pathology | no (target) | no |
| `n_mask_lesions` | 2 | `mask_lesions` | expert mask | no (target) | no |
| `mask_lesion_volume` | 1 | `mask_lesions[i].volume_ml` | expert mask | no (target) | no |
| `psa`, `psad`, `prostate_volume`, `age` | 2 each | same-named fields | clinical | only "with numbers" | no |
| `not_available` | 1 | `*_status` | clinical | only "with numbers" | no |

Concepts the datasets do not annotate are never generated. These are T2
signal, diffusion restriction, enhancement, extraprostatic extension, seminal
vesicle invasion, lesion zone, sector, reported size, and the link between a
mask and a table lesion (`NOT_REPRESENTABLE` in `text.py`).

## 2. Frequencies, unique concepts and equivalent descriptions

**How to read the tables.**
- "Distinct texts" counts canonical groups: identical facts, whatever the
  wording.
- "Concepts / values" counts distinct concept types and distinct concept=value
  pairs.
- "Label-mixed" counts exams whose identical-text group contains both
  csPCa-positive and csPCa-negative exams.

**PI-CAI** (1,500 exams, full data-contract records including masks):

| Variant | Numbers | Distinct texts | Largest group | Exams sharing a text | Concepts / values | Label-mixed exams |
|---|---|---|---|---|---|---|
| `full` | yes | 1,500 | 1 | 0% | 14 / 1,091 | 0 |
| `full` | no | 542 | 355 | 69% | 10 / 354 | 0 |
| `target_free` | yes | 1,500 | 1 | 0% | 6 / 742 | 0 |
| `target_free` | **no** | **4** | **1,095** | **100%** | **2 / 5** | **1,500** |
| `radiology_only` | either | 73 | 405 | 98% | 4 / 28 | 1,305 |

The four label-free PI-CAI texts are listed below. All four say "Biparametric
MRI with axial T2-weighted, high b-value DWI, ADC map." followed by the lesion
count shown.

| Text ends with | Exams | csPCa rate |
|---|---|---|
| "1 lesion(s) listed on MRI." | 1,095 | 0.248 |
| "2 lesion(s) listed on MRI." | 330 | 0.355 |
| "3 lesion(s) listed on MRI." | 67 | 0.493 |
| "4 lesion(s) listed on MRI." | 8 | 0.375 |

**Prostate-MRI-US-Biopsy** (1,037 exams):

| Variant | Numbers | Distinct texts | Largest group | Exams sharing a text | Concepts / values | Label-mixed exams |
|---|---|---|---|---|---|---|
| `full` | yes | 974 | 21 | 7% | 9 / 1,261 | 0 |
| `full` | no | 210 | 92 | 88% | 6 / 46 | 0 |
| `target_free` | yes | 961 | 39 | 8% | 5 / 1,228 | 0 |
| `target_free` | **no** | **15** | **728** | **100%** | **2 / 13** | **941** |
| `radiology_only` | either | 68 | 288 | 97% | 3 / 35 | 895 |

External label-free texts have more values (15) only because sequence
availability varies: some exams lack T2W or DWI. The lesion counts are 0–5.

**Equivalent descriptions.**
- Paraphrase templates never create new canonical groups: they are collapsed
  by `canonical_key`.
- All the "distinct text" counts above are therefore counts of distinct
  *facts*, not of wordings.
- With `template_seed` varied, the number of *surface strings* grows, but the
  information does not.

## 3. Missing information

Missing clinical values are written as "X not available". They are never
turned into a negative finding. Numbers of exams with a "not available"
statement:

| Field | PI-CAI | Prostate-MRI-US-Biopsy |
|---|---|---|
| PSA density | 451 | 1,037 (field absent from the dataset) |
| PSA | 40 | 89 |
| Prostate volume | 27 | 85 |

Missingness itself can carry information, for example about the centre or the
workflow. Any text model that sees "not available" can learn it.

## 4. PI-CAI vs external differences

1. **Suspicion scale.**
   - PI-CAI uses PI-RADS.
   - The external dataset uses the UCLA score. It is written with the scale
     named ("UCLA suspicion score") and never converted to PI-RADS.
   - `radiology_only` text therefore has different vocabularies in the two
     datasets. A text encoder trained on PI-CAI wording sees out-of-vocabulary
     phrasing externally.
2. **PSA density** is absent from every external exam.
3. **Sequence availability** varies in the external dataset (some exams lack
   T2W or DWI). In PI-CAI it is constant.
4. **What "lesion listed" means.**
   - The PI-CAI marksheet lists at least one `lesion_PIRADS` entry for every
     exam, including PI-RADS 1–2 entries for MRI-negative exams. "1 lesion(s)
     listed on MRI" therefore often means "one PI-RADS ≤2 entry", not a
     suspicious lesion.
   - In the external dataset, listed targets are UCLA-scored MRI targets.
   - So the same sentence has different meaning in the two datasets.
   - **Open item for the Phase 4 review:** reword this as "N MRI findings
     listed (any score)", or treat the concept as dataset-specific. The
     generator has not been changed silently.
5. **Prevalence within the same text differs.** For "1 lesion(s) listed on
   MRI", the csPCa rate is 0.25 in PI-CAI but 0.49 externally. The same text
   therefore maps to different label rates.

## 5. Target-label leakage

**Method.** This is a text-only "lookup" classifier:
- each research-test exam's score is the csPCa rate of its exact canonical
  text in the research-train cohort;
- unseen texts get the training prior;
- AUROC is computed on `picai_research_test` (444 exams) with a 1,000-sample
  bootstrap 95% CI.

| Variant (PI-CAI) | Test texts unseen in train | Text-only AUROC (95% CI) | Interpretation |
|---|---|---|---|
| `full`, no numbers | 152 / 444 | 0.953 (0.936–0.968) | contains the outcome (ISUP, csPCa, masks): leakage upper bound by design |
| `radiology_only` | 12 / 444 | 0.825 (0.784–0.866) | PI-RADS is a strong proxy for the label |
| `target_free`, no numbers | 0 / 444 | 0.554 (0.510–0.609) | lesion count is only weakly related to the label |
| `target_free`, with numbers | 444 / 444 | 0.500 | every text is unique, so lookup fails; **not** evidence of no information (PSA density is a known predictor) |

**Conclusions.**
- `full` must never be used as a training text for a model evaluated on
  csPCa.
- `radiology_only` is acceptable only as an explicit "radiologist-input"
  comparison, never as a label-free condition.
- `target_free` without numbers is free of target leakage, but it is also
  almost free of information.

## 6. Implications for CLIP training and retrieval

1. **False negatives under InfoNCE.**
   - With 4 label-free texts, about 58% of random image–text pairs in PI-CAI
     share the same text. Expected share = Σ nᵢ² / N² = 0.583.
   - In a batch of 32, almost every row therefore has many "negatives" that
     are actually the same description.
   - Plain InfoNCE would push apart images whose texts are identical. That is
     noise, not signal.
2. **Retrieval is trivial or meaningless at the text level.**
   - Text→image retrieval with multi-positive scoring has a chance recall@1
     of about 0.58 for `target_free` PI-CAI texts.
   - Retrieval metrics must always be reported together with their chance
     level (`retrieval_recall_at_k` returns it) and on canonical groups, not
     on strings.
3. **Text with numbers is unique only because of patient covariates.**
   - A contrastive model would mostly learn to read PSA, volume and age from
     the image. Prostate volume is partly image-visible; PSA is not.
   - CLIP tokenizers also handle numbers poorly. Clinical numbers are better
     used as tabular inputs than as text tokens.
4. **No paraphrase inflation.**
   - Generating more wordings of the same facts adds surface variety but no
     clinical semantic diversity.
   - It would make the text look richer than the annotations are. We do not
     do this. Template variation is kept only for robustness testing, and it
     is always collapsed by `canonical_key` in evaluation.

## 7. Supervision alternatives for Study 2 (to be decided at Phase 4 review)

| Option | How it handles repeated texts | What it really learns here | Cost / risk |
|---|---|---|---|
| InfoNCE (CLIP) | treats identical texts as negatives | noisy; fights its own targets | simplest; worst fit for 4–73 texts |
| Multi-positive contrastive (soft targets over `canonical_key` groups) | all same-group pairs are positives | image ↔ text-group alignment | small change to the loss; keeps the text encoder in the loop |
| Supervised contrastive (SupCon) on groups | groups act as classes | equivalent to classifying the text group (for example lesion count) | no text encoder needed; close to E3 |
| Structured-label supervision (E3: multi-task heads on concept values) | each concept is its own target | the same information, directly and transparently | strong, interpretable baseline; no zero-shot |

**Recommendation for the review (not a decision).**
- Compare multi-positive contrastive (E4) with structured-label supervision
  (E3) on identical cohorts.
- Keep plain InfoNCE only as a documented negative control.
- With label-free PI-CAI text this small, E3 and SupCon are expected to match
  or beat E4. If they do, that is itself an important finding for Study 2.
- Adding label-free, image-derived concepts is a separate Phase 4 decision,
  with explicit AI provenance. Examples: gland and zonal volumes from AI
  masks.

## 8. Reproduce

```bash
python scripts/annotation_text_analysis.py
```

The script needs the local data-contract records and
`data/splits/eval_cohorts_v1.json`. Both are local only and never committed.
