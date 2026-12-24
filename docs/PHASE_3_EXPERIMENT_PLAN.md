# Phase 3 experiment plan

Status: authorized 2026-12-21. Phase 3A (evaluation framework) and the first
part of 3B (E1 CNN baseline) are done. Everything from 3B-2 onward waits for
the checkpoint review.

The rules that govern every experiment below are in
[EVALUATION_PROTOCOL.md](EVALUATION_PROTOCOL.md).
- Development-only selection.
- Identical cohorts for compared experiments.
- Patient-level units.
- Lesion metrics only for lesion outputs.
- The external protocol is locked before the external evaluation.

## Sequence and checkpoints

| Step | Content | Status |
|---|---|---|
| Phase 2 follow-ups | excluded exam, crop coverage, official folds, external cohort reconciliation and windows, annotation-text analysis | done |
| 3A | evaluation framework + tests | done |
| 3B-1 | E1: 3D ResNet-18, input variants T2W+HBV+ADC / T2W / ADC / HBV, research split | done (single seed) |
| **Checkpoint** | report to the project lead: results, runtime, issues, next steps | **now** |
| 3B-2 | E1 robustness under protocol v2 (5-fold CV, 3 seeds, all 4 inputs); official-fold protocol; missing-sequence robustness on `external_secondary` only *after* the lock | in progress (authorized 2026-12-22) |
| 3C | frozen pretrained encoders + linear probe | after review |
| 3D | CLIP models: zero-shot, prompt sensitivity, probes, retrieval, concept alignment | after review |
| 3E | Gemma vs MedGemma VQA pilot (50 patients) | after review + licence acceptance |
| External | lock, then one external evaluation of the selected configurations | after the development work is frozen |
| Phase 4 | contrastive training (Study 2) | **not authorized**; needs review |

## 3B: supervised CNN baselines

| ID | Model | Inputs | Protocol | Purpose |
|---|---|---|---|---|
| E1-a | ResNet-18 3D, random init | T2W + HBV + ADC | research | primary CNN comparator |
| E1-b/c/d | same | T2W / ADC / HBV | research | value of each sequence |
| E1-s | E1-a × 3 seeds | | research | training variance |
| E1-f | E1-a | | official folds 0–4 (train on 4, evaluate on 1) | public-split comparability (never pooled with research results) |
| E1-x | E1-a, locked | T2W + HBV + ADC | external primary + secondary, 90/180/365 days | generalization (after lock) |

**Pre-declared primary comparison.** E1-a vs each single-sequence variant on
`picai_research_test`, compared with a DeLong test. These are 3 tests,
reported with their count. No correction is applied, because they are
descriptive.

### 3B-2: protocol v2 (pre-declared 2026-12-22, before any v2 run)

**Selection runs.** Inputs T2W + HBV + ADC, ADC, T2W and HBV, each with seeds
42, 43 and 44, run through 5-fold CV on the development pool. That is 12 CV
runs, all on the same folds. T2W and HBV are repeated too, because a fair
sequence comparison needs the same protocol and number of seeds for every
input.

**Primary CV comparison** (descriptive, 3 comparisons):
- the full bpMRI set against each single sequence;
- measured as the difference in mean per-fold AUROC, averaged over seeds;
- shown with the seed SD and with the per-fold paired differences.

**Final refits and test.**
- Each of the 12 configurations is refitted on the development pool.
- Each refit is evaluated once on `picai_research_test`, which has already
  been observed (see the evaluation protocol §4.5).
- Test results are reported for all 12. They are not used to choose between
  them.

**Exploratory analysis of why fusion does not help (no extra training).**
- **Late fusion:** the mean of the three single-sequence OOF logits, compared
  with early fusion on the same folds.
- **A sample-size check:** the learning curve across epochs.

**Hypotheses that need new training** are written down and proposed, not run
at this checkpoint:
- sequence-specific stems;
- registration of DWI to T2W;
- normalization variants.

**No hyperparameter search.**

**Reference-standard analyses** (pre-declared 2026-12-22, before any v2 test
evaluation; descriptive, never used for selection).
- **Biopsy-verified subset.** In PI-CAI, 468 of 1,075 negatives (43.5%) were
  never biopsied. They are negative because the MRI read was PI-RADS ≤ 2, so
  part of the reference standard is the radiologist's MRI read (see
  [TRACK_B_FEASIBILITY_REVIEW.md](TRACK_B_FEASIBILITY_REVIEW.md)). Every
  CV-OOF and test result is therefore also reported on the subset with
  `label_provenance = histopathology`. The subset is defined by how the label
  was obtained, not by any model output.
- **Radiologist comparator.** On the same cohorts, report the AUROC of the
  highest radiologist PI-RADS score. It is not an image-only model and needs a
  radiologist's read. It is a context reference, not a competitor.

**Gland-volume comparator** (pre-declared 2026-12-22, after a post-hoc
finding on v1 and CLIP results; before any v2 test evaluation).
- **Why.** The AI gland volume alone (Bosma22b mask; smaller gland = higher
  risk, with the direction fixed on development data) reached test AUROC
  0.688. That was no different from the v1 CNNs or the CLIP probes.
- **What is reported for every v2 final model and every encoder probe:**
  1. a DeLong comparison against gland volume alone on the same patients;
  2. AUROC within gland-volume tertiles, with tertile cut points taken from
     the development pool;
  3. incremental value: development-CV OOF AUROC of logistic regression on
     [gland volume] vs [gland volume + model score].
- Gland volume is an image-derived, label-independent feature that is
  available at inference. It counts as a legitimate baseline, not leakage.

**Official folds (E1-f).**
- The recipe is the same. The epoch is fixed to the **median of the CV-selected
  epochs over the 3 seeds** of the same configuration in the research
  protocol. Nothing is tuned on official folds.
- Only threshold-free metrics are reported: AUROC and AUPRC per fold, the mean
  and SD over folds, and a descriptive pooled AUROC.
- Code: `scripts/train_cnn_cv.py official --epoch <e>`.
- Each official fold is trained on the other four. Results are reported
  separately and never pooled with research-protocol results.
- Official-fold validation patients include research-test patients, so this
  protocol says nothing about the research test.

## 3C: frozen pretrained encoders (linear probe)

**Candidate encoders** (from [MODEL_COMPARISON.md](MODEL_COMPARISON.md) §4,
§7):

| Encoder | Input | Status / blocker |
|---|---|---|
| ProFound (3D, prostate MRI SSL) | 3D native multisequence | weights via a SharePoint link; licence Apache-2.0; check pretraining overlap with PI-CAI and the external dataset |
| ProViCNet (2D, prostate mpMRI) | 3 consecutive axial slices per sequence, 448 px, gland z-score (see [PROVICNET_PREPARATION.md](PROVICNET_PREPARATION.md); corrected 2026-12-24) | Code MIT, weights MIT via model card only. **Not run:** PI-CAI/UCLA training overlap UNKNOWN (paper says excluded; released code and checkpoint names suggest PI-CAI `inner_train` and UCLA `train` were included). Awaiting the lead's decision. |
| Triad (3D MRI) | 3D | **pretrained on most public prostate sets**: not usable for the external dataset if it was included; overlap must be checked first |
| MedSigLIP-448, BiomedCLIP (2D) | RGB-mapped slices, slice embeddings pooled | MedSigLIP is gated (HAI-DEF) |

**Protocol.**
- Embeddings are extracted once per cohort.
- `LinearProbe` standardizes features on train and chooses the L2 strength
  on val AUROC. It uses class-balanced weights.
- Results are compared with E1-a on the identical test cohort.

**Pretraining overlap rule.** If an encoder's pretraining data includes our
test patients, that encoder's results on that cohort are not reported as
held-out.

## 3D: CLIP models

- **Models:** OpenCLIP (ViT-B/16, LAION), BiomedCLIP, and MedSigLIP-448
  (gated).
- **Tasks:**
  1. **Zero-shot.**
     - The prompt set is fixed before evaluation: positive and negative
       csPCa phrasings.
     - Prompt sensitivity is reported for every prompt.
     - The ensemble is chosen on validation.
  2. **Slice-to-exam aggregation.** The aggregation method (max or mean over
     gland slices) is chosen on validation. Slices are selected with the AI
     gland mask, never with lesion masks.
  3. **Linear probes** on image embeddings, as in 3C.
  4. **Concept alignment.** Similarity to concept prompts (PI-RADS level,
     lesion count) versus the structured annotations. This is descriptive.
  5. **Retrieval** on canonical text groups, always with the chance level.
- **Inputs:** RGB-mapped (T2W, HBV, ADC → R, G, B) and T2W-only grey. Both
  are labelled as adaptations, not native multisequence input.

## 3E: Gemma vs MedGemma pilot (50 patients)

- **Models:** MedGemma 1.5 4B vs Gemma 3 4B (same backbone). Optionally
  MedGemma 2 E4B vs Gemma 4 E4B.
- **Sample:**
  - 50 patients from `picai_research_val`, stratified by csPCa;
  - fixed with a seed and recorded;
  - development data only.
- **Before running:**
  - verify image support from each model card and processor (number of
    images, resolution);
  - predefine the questions, answer format, references and scoring rules
    (`vqa.py`);
  - set 1 is the primary setting.
- **Settings, reported separately:**
  1. gland-mask-selected slices;
  2. the whole volume as a slice sequence;
  3. lesion-centred slices (characterization only, never detection).
- **Outcomes:**
  - correct, incorrect, abstain and invalid;
  - unsupported findings;
  - prompt sensitivity across 3 paraphrases.

  An LLM judge is used only as a secondary check.
- **GPU:** about 10 GB in bf16 for each 4B model. Free memory is checked
  first. Ollama and other services are not stopped.

## Licence and access gates (need the project lead's own account)

None of these licences have been accepted. Each must be accepted by the
project lead on Hugging Face with their own account:

| Model | Page | Terms |
|---|---|---|
| MedGemma 1.5 4B | https://huggingface.co/google/medgemma-1.5-4b-it | Health AI Developer Foundations terms |
| MedSigLIP-448 | https://huggingface.co/google/medsiglip-448 | Health AI Developer Foundations terms |
| Gemma 3 4B | https://huggingface.co/google/gemma-3-4b-it | Gemma Terms of Use |

**Steps:**
1. Sign in to Hugging Face.
2. Open the page and read the terms.
3. Click "Agree and access repository".
4. Create a read token at https://huggingface.co/settings/tokens.
5. Store it locally (`huggingface-cli login`), never in the repository.

## Recorded per experiment

All of the following go in [EXPERIMENT_REGISTRY.md](EXPERIMENT_REGISTRY.md)
and the local run directory:
- ID;
- git commit;
- model and checkpoint;
- dataset and preprocessing version;
- cohort names and hashes;
- config hash;
- seed;
- hardware;
- train and inference time;
- peak GPU memory;
- metrics with CIs;
- limitations.
