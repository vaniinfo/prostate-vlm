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
| 3B-2 | E1 robustness: 3 seeds; official-fold protocol (5 folds); missing-sequence robustness on `external_secondary` *after* the lock | after review |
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

## 3C: frozen pretrained encoders (linear probe)

**Candidate encoders** (from [MODEL_COMPARISON.md](MODEL_COMPARISON.md) §4,
§7):

| Encoder | Input | Status / blocker |
|---|---|---|
| ProFound (3D, prostate MRI SSL) | 3D native multisequence | weights via a SharePoint link; licence Apache-2.0; check pretraining overlap with PI-CAI and the external dataset |
| ProViCNet (2D, prostate mpMRI) | 9 slices as channels per sequence | MIT; HF `pimed/ProViCNet`; check pretraining overlap |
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
