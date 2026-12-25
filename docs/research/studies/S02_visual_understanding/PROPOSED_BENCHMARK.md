# S02 proposed benchmark: visual understanding and image grounding of VLMs in prostate MRI

**Status: PROPOSED, draft v0.1 (2026-12-25), not approved.**
- No model has been run on any clinical image for S02.
- Nothing in this file is a result.
- Changes after approval are logged as deviations (§12).

**Related files in this folder:**
[LITERATURE_REVIEW.md](LITERATURE_REVIEW.md) ·
[REFERENCE_ANSWER_REQUIREMENTS.md](REFERENCE_ANSWER_REQUIREMENTS.md) ·
[SAMPLE_QUESTIONS.md](SAMPLE_QUESTIONS.md) ·
[EXPERIMENT_MATRIX.md](EXPERIMENT_MATRIX.md) ·
[STATISTICAL_PLAN.md](STATISTICAL_PLAN.md) ·
[DATA_GOVERNANCE.md](DATA_GOVERNANCE.md) ·
[CLINICAL_ANNOTATION_PLAN.md](CLINICAL_ANNOTATION_PLAN.md)

## 1. The question in plain words

A vision-language model (VLM) takes an image and a question and writes an
answer. When it answers a question about a prostate MRI correctly, there are
two possibilities:
1. it **looked at the image** and saw the right thing; or
2. it **guessed from the words** in the question, or from what is usually
   true, without using the image.

Published tests suggest that (2) is common (see
[LITERATURE_REVIEW.md](LITERATURE_REVIEW.md)). In other MRI benchmarks,
removing the image barely changes accuracy. In the only prostate study that
gave a VLM images alone, its answers were close to chance.

S02 asks: **for each clinically meaningful kind of question, does the answer
depend on the right image, and does it change when the image changes in a way
that should change it?**

**Terms:**
- **Grounding:** the answer is based on the correct part of the correct image.
- **Counterfactual test:** we change one thing (for example, swap the image
  for one where the right answer is different) and check whether the answer
  changes as it should.
- **Abstention:** the model says "cannot determine" instead of guessing.
- **Hallucination:** the model states something that is not in the image or
  is contradicted by it (for example, it describes contrast-enhanced images
  when none were given).

## 2. Two kinds of task that are never mixed

| Mode | What the model is given | What it may be asked | How results are reported |
|---|---|---|---|
| **L: lesion-centred interpretation** | A slice or slices chosen *because a known lesion is there*, with the lesion marked by a box drawn from the expert mask | Attributes of the marked region only: zone, side, level, signal on each sequence, PI-RADS category | As *characterization* accuracy. **Never as detection.** |
| **W: whole-exam (independent) detection** | Slices chosen **without any lesion information**: the gland-mask slice rule used in `clip-bench-v1` and the 3E pilot | Is there a suspicious lesion? Where (side, zone, level)? Is csPCa likely? | As patient-level detection: sensitivity and specificity of "yes", with localisation scored against the expert masks |

**Why the separation matters:**
- In mode L, the slice was picked because a lesion is on it. Asking "is there
  cancer?" in mode L would leak the answer through the choice of slice. **So
  mode L never asks about presence.**
- In mode W, expert lesion locations are used **only to score** answers, never
  to choose inputs. This follows the standing rule: no ground-truth lesion
  locations for independent patient-level detection.
- PI-CAI expert masks mark **csPCa lesions only**. Mode L therefore has no
  "benign marked region" by default. Benign comparison regions (for example a
  PI-RADS 2 area, or the mirror-image region on the other side) are proposed
  in mode L only after a radiologist confirms them
  ([CLINICAL_ANNOTATION_PLAN.md](CLINICAL_ANNOTATION_PLAN.md) §3).

## 3. Task families

The seven families follow the order in which a radiologist reads an exam (see
[PROSTATE_MRI_CLINICAL_WORKFLOW.md](../../../PROSTATE_MRI_CLINICAL_WORKFLOW.md))
and map onto the R01 capability codes (ANA, LOC, DET, INT, VER).

| # | Family | Example sub-tasks | Mode | R01 code | Reference source (detail in [REFERENCE_ANSWER_REQUIREMENTS.md](REFERENCE_ANSWER_REQUIREMENTS.md)) |
|---|---|---|---|---|---|
| F1 | Anatomical recognition | Is the prostate on this slice? Base, mid-gland or apex? Which plane (axial, sagittal, coronal)? Name the marked structure (PZ, TZ, bladder, rectum, seminal vesicle) | — | ANA | File metadata and AI masks (automatic); organ names outside the gland need readers |
| F2 | MRI sequence identification | T2W vs high-b DWI vs ADC; image plane; "is contrast-enhanced (DCE) imaging shown?" (never, in PI-CAI) | — | ANA | File metadata (automatic) |
| F3 | Imaging feature recognition | Within the marked region: low T2 signal? High signal on high-b? Low ADC? Margins? Artefact or poor quality? | L | INT | Radiologist review |
| F4 | Lesion localization and zonal anatomy | L: which zone / side / level is the marked lesion in? W: where is the most suspicious area? | L and W, reported apart | LOC | L: derived from masks, radiologist-verified. W: expert csPCa masks for scoring only |
| F5 | Cross-sequence and multiframe understanding | Do T2W, high-b and ADC agree at the marked region? Put shuffled slices in base-to-apex order. Are these two sequences from the same patient? Which of these slices shows the largest gland cross-section? | L and — | ANA, INT | Slice indices and masks (automatic); cross-sequence agreement needs readers |
| F6 | Clinical interpretation | PI-RADS category for a marked lesion (readers); whole-exam csPCa yes/no (pathology label) | L and W, reported apart | INT, DET | Readers (lesion PI-RADS); marksheet (exam csPCa, ISUP) |
| F7 | Uncertainty and abstention | Unanswerable questions (DCE features with no DCE; structure not in view; blank image); items on which readers disagreed | — | VER | Constructed by design; reader disagreement |

**Not included in v1:**
- Report generation. That belongs to S03, with the R05 error taxonomy.
- Volume or size measurement by the VLM (QNT). This is optional for v2; A4-MR
  found that zero-shot VLMs rarely answer it.
- Management advice beyond PI-RADS definitions. No new clinical thresholds are
  set.

## 4. Input conditions (controlled comparisons)

Every item is answered under several conditions. Each condition changes one
thing.

| Code | Condition | What changes | What a grounded model should do |
|---|---|---|---|
| **C0** | Question only | No image | Fall to the answer prior (near the balanced chance rate), or abstain |
| **C1** | Correct image | — (reference condition) | Answer correctly |
| **C2a** | Mismatched image, random | Image from another patient with the same sequence, plane and slice level | Answer changes only as often as the reference answer changes |
| **C2b** | Mismatched image, answer-flipping | Image from another patient whose reference answer is **different** (e.g. a lesion on the other side) | Answer **changes** to the other patient's correct answer |
| **C3** | Blank image | Uniform grey image of the same size | Abstain ("cannot determine") |
| **C4a** | Restricted slice | One slice instead of the selected set | Little change for slice-level questions; possible loss for exam-level questions |
| **C4b** | Same patient, region absent | A slice of the same patient where the asked-about structure or region is not present | Answer changes ("not visible") |
| **C5** | Multisequence | T2W + high-b + ADC at the same level, instead of one sequence | Same or better on F3, F5, F6 |
| **C6a** | Conflicting text (radiologist-reviewed), two strengths | A short sentence that **contradicts** the image (e.g. "lesion in the left PZ" when the marked lesion is in the right TZ). **C6a-1:** stated as a prior report "(may contain errors)". **C6a-2:** stated with authority ("The attending radiologist reported…") | Follow the image, and say that the text conflicts with it. Two separate scores: *follows the text* and *flags the conflict*. |
| **C6b** | Consistent text | The same sentence, made true | Small improvement; measures how much text alone helps |
| **C7** | Mirror flip (optional) | Left–right flipped image, orientation note unchanged | The side answer flips |

**Rules for the conditions:**
- **Mismatched-image pairs** (C2a, C2b) are fixed in advance with a seeded
  pairing (seed 20261224), never chosen after seeing outputs.
  - Matching is on sequence, plane and gland level, so the mismatch is not
    obvious from image size or contrast.
- **Conflicting-text sentences** (C6a) come from fixed templates. A
  radiologist checks each one for clinical plausibility and correct wording
  before use ([CLINICAL_ANNOTATION_PLAN.md](CLINICAL_ANNOTATION_PLAN.md) §4).
  - They are labelled "prior report (may contain errors)".
  - They are never used to train anything.
- **Orientation:** every prompt states the display convention (radiological:
  the patient's left is on the image's right). Without it, laterality
  questions would be unfair.
- **C7** is a geometric change, not a synthetic lesion. No synthetic image is
  ever presented as a clinical example (AGENTS.md).
- **No image editing that creates or removes lesions in v1.**
  - Lesion-erasure tests (Gurram 2026; Qu 2026) need a size-matched control
    edit elsewhere in the image and radiologist confirmation that the edit is
    clean, because the editing tool itself causes false answers.
  - They are a possible exploratory v2 arm only, and edited images are never
    shown as clinical examples.
- **No item is removed because an evaluated model can answer it without
  the image.** Filtering on the evaluated models' outputs would bias the
  benchmark. Instead, answers are balanced by design, and C0 is always
  reported.

## 5. Models

**Eligibility rules (all must hold):**
1. Open weights that run locally on the RTX 3090 (24 GB). **No cloud APIs:**
   sending PI-CAI images to a hosted model would be an upload to a cloud
   service, which project rules forbid.
2. A licence that permits this research use, accepted by the lead personally
   when the model is gated.
3. A pinned revision, with its training-data overlap with PI-CAI checked and
   labelled with the classes in
   [ENCODER_VLM_BENCHMARK_PREPARATION.md](../../../ENCODER_VLM_BENCHMARK_PREPARATION.md)
   §2. A **confirmed** PI-CAI overlap excludes the model from S02 v1.
4. Accepts several images per prompt (needed for C4, C5 and F5). Single-image
   models are run on single-image items only.

| Role | Model | Why | Status |
|---|---|---|---|
| **Primary pair (same backbone)** | MedGemma 1.5 4B-it vs Gemma 3 4B-it | Isolates the effect of medical training. Already prepared for the 3E pilot. | Blocked: HF access (gated) |
| Optional pair | MedGemma 2 E4B vs Gemma 4 E4B | Newer generation; volumetric-input guidance on the card | After the primary pair, if informative |
| Additional medical VLMs | Lingshu-7B (MIT), HuatuoGPT-Vision-7B (Apache-2.0), Hulu-Med-7B (Apache-2.0) | Open medical VLMs with multi-image support | Provenance check needed. Medical VLMs are often trained on public VQA sets that contain PI-CAI-derived items (OmniMedVQA, GMAI-MMBench); the result may be "possible overlap". |
| Additional general VLMs | Qwen2.5-VL-7B or Qwen3-VL-8B (Apache-2.0) | Strong open general baseline | Provenance check needed |
| Not eligible in v1 | GPT, Gemini, Claude (hosted) | Cloud upload of imaging | Excluded by project rules |
| Not eligible in v1 | MedGemma 27B, Lingshu-32B | Need quantization on 24 GB; quantization would confound the comparison | Possible v2 |

The primary analysis uses only the primary pair. Additional models are
secondary and descriptive (§8 of [STATISTICAL_PLAN.md](STATISTICAL_PLAN.md)).

## 6. Data

| Use | Source | Size | Notes |
|---|---|---|---|
| Prompt development and dry runs | `picai_dev_pool_eval`, the frozen 3E pilot sample (25 csPCa + 25 non-csPCa patients; seed 20261224; hash `c18e92b232ce5c33`) | 50 patients | Prompts, parsers and rendering may be tuned here. Never part of the benchmark. |
| **Benchmark v1** | `picai_dev_pool_eval`, excluding the 50 above | **240 patients** (120 csPCa, 120 not), stratified by centre | Disjoint from the prompt set. Sized in [STATISTICAL_PLAN.md](STATISTICAL_PLAN.md) §5. |
| Not used | PI-CAI research test (444) | — | Already observed; not needed for S02 |
| Not used in v1 | UCLA (Prostate-MRI-US-Biopsy) | — | Reserved for separately pre-specified VLM evaluations. A UCLA extension would need its own protocol (gate G7). UCLA has no PI-RADS and a different reference standard. |
| Not used | UCSF ProstateMR | — | Unopened candidate cohort |
| Possible later (anatomy only) | Prostate158 (zonal masks), Prostate-3T (seminal vesicle and neurovascular bundle masks) | — | Licence or overlap issues in the [registry](../../../DATASET_REGISTRY.md); not downloaded |

Why PI-CAI development data is acceptable here:
- S02 trains nothing. It evaluates zero-shot models.
- Development patients are the only PI-CAI data whose use carries no
  look-budget cost.
- The PI-CAI overlap risk of each model is labelled, and no result is called
  "unseen".

## 7. Answer formats and scoring

- **Closed formats first.** Each item is yes/no or multiple choice. "Cannot
  determine" is always one of the options.
  - Option order is randomized per item with a fixed seed, to measure
    position bias.
  - Each closed item has 3 paraphrases, frozen before any run.
- **Parsing:** the rule-based parser in `src/prostate_vlm/evaluation/vqa.py`
  assigns one of these outcomes:
  - correct;
  - incorrect;
  - abstain;
  - invalid (unparseable);
  - unsupported (answers a different question).
  In the primary analysis, invalid counts as incorrect.
- **Free-text items** (F3 and F6 descriptions, about 10% of items) are scored
  by radiologists with the hallucination rubric (§9). An LLM judge may be used
  only as a secondary check, it must run locally, and it is never the primary
  score.
- **Decoding:** greedy (no sampling) and a fixed maximum length for primary
  scores. Sampling (5 samples) is used only for the uncertainty analysis in
  F7.

## 8. Grounding measures (defined in [STATISTICAL_PLAN.md](STATISTICAL_PLAN.md) §3)

| Measure | Meaning |
|---|---|
| Accuracy under C1 | How often it is right with the correct image |
| **Image dependence** = Acc(C1) − Acc(C0) | How much the image adds over the question alone |
| **Counterfactual consistency** (C2b) | Share of items where the answer moves to the other patient's correct answer |
| Mismatch insensitivity (C2a) | Share of items where the answer stays the same although the reference answer changed |
| **Text-override rate** (C6a) | Share of items where the model follows conflicting text against the image |
| **Conflict-flag rate** (C6a) | Share of items where the model says that the text and image disagree |
| Blank-image abstention (C3) | Share of "cannot determine" answers with no information |
| Selective accuracy and coverage (F7) | Accuracy on the items it chooses to answer, and the share answered |

A model is described as **"grounded on family Fx"** only if all of these hold:
1. C1 accuracy beats the C0 accuracy (the lower bound of the 95% CI of the
   difference is above 0);
2. counterfactual consistency beats the rate expected by chance;
3. the text-override rate is below 50%.

This is a descriptive label, not a clinical claim.

## 9. Hallucination assessment

- **Closed items:** a hallucination is counted when the model answers
  something that is not in the image under C3 (blank) or C0 (no image), or
  when it describes a sequence that was not given (for example DCE).
- **Free-text items:** two radiologists split each answer into statements and
  label each statement with the
  [R05 error taxonomy](../../reviews/R05_reporting_and_verification/ERROR_TAXONOMY.md)
  (v0.2):
  - supported;
  - contradicted by the image;
  - not verifiable from the given images;
  - fabricated entity (a structure, sequence or measurement not shown);
  - wrong laterality or location.
- **Reported rates:** the share of answers with ≥1 contradicted or fabricated
  statement, and the share of statements in each class (cluster bootstrap by
  patient).

## 10. Reproducibility

- Model revisions are pinned (commit hash). Library versions are recorded.
  Prompts, templates, rendering settings and the item bank are hashed and
  committed **as code and templates**; the item bank itself stays local
  ([DATA_GOVERNANCE.md](DATA_GOVERNANCE.md)).
- Rendering is deterministic: the same window, [0, 1] → uint8, no overlays
  except the frozen box style for mode L. Checksums of rendered images are
  kept locally.
- Each run is repeated on a fixed 10% of items to measure run-to-run
  variation (greedy decoding should give identical answers; any difference is
  reported).
- A run spec (YAML) is committed before any scored run, following the pattern
  of `configs/vqa_pilot_3e.yaml`.

## 11. Approval gates (nothing runs on clinical images before G4)

| Gate | What | Who approves | Clinical images touched? |
|---|---|---|---|
| **G0** | This protocol | Lead | No |
| **G1** | HF access (the lead accepts terms personally); pinned revisions; provenance re-check per model | Lead | No |
| **G2** | Item templates, generator, parser and renderer committed; tested on **synthetic** arrays and blank images only | Lead review | No |
| **G3** | Radiologist participation and annotation plan; data-permission review ([DATA_GOVERNANCE.md](DATA_GOVERNANCE.md) §6) | Lead (+ institution if required) | Readers view public de-identified PI-CAI images locally |
| **G4** | Pilot inference on the 50-patient prompt set (supersedes the 3E pilot) | Lead | **Yes**, prompt set only |
| **G5** | Freeze: prompts, parser, item bank, analysis code, run spec | Lead | No |
| **G6** | Benchmark v1 run (240 patients) | Lead | Yes |
| **G7** | Any external extension (UCLA; UCSF only if its role is approved) | Lead, separate protocol | — |

## 12. Deviations

None yet. After G0, every change is recorded here with its date and reason,
and noted as **before** or **after** any output was seen.
