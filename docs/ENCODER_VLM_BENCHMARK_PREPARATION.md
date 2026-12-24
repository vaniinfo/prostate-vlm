# Remaining pretrained-encoder and VLM benchmarks: preparation

**Status:** preparation only (2026-12-24, checkpoint 3 approval §7). No model in
this document has been downloaded or run in this phase.

**Already done (not repeated without a documented reason):** OpenCLIP and
BiomedCLIP (`clip-bench-v1`, [VLM_BENCHMARK_RESULTS.md](VLM_BENCHMARK_RESULTS.md)).

## 1. Remaining tasks

| ID | Model(s) | Task | Protocol | State |
|---|---|---|---|---|
| 3D-b | MedSigLIP-448 | Zero-shot classification with fixed prompts; frozen-embedding linear probe | same design as `clip-bench-v1`, but **development CV only** (`picai_dev_cv5_v1`): prompts and aggregation fixed before running; probe trained within folds | blocked: HF access |
| 3E | MedGemma 1.5 4B vs Gemma 3 4B (same backbone) | VQA / yes-no pilot, 50 development patients, with text-only and shuffled-image controls | [PHASE_3_EXPERIMENT_PLAN.md](PHASE_3_EXPERIMENT_PLAN.md) 3E. Sample from `picai_dev_pool_eval`, stratified and seeded. Questions and scoring are fixed in `vqa.py` before running. | blocked: HF access |
| 3E-opt | MedGemma 2 E4B vs Gemma 4 E4B | same pilot | optional, only if 3E is informative | not planned yet |
| 3C-a | ProViCNet | native inference and a frozen probe | [PROVICNET_PREPARATION.md](PROVICNET_PREPARATION.md) | **blocked** (approval §6): training provenance unclear |
| 3C-b | ProFound | frozen probe | [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md) §2 | **deferred**: no weights licence; PI-CAI in pretraining |
| — | Triad | — | — | excluded: PI-CAI and UCLA both in pretraining |

**General rules (unchanged):**
- Development data only.
- No research-test or external evaluation without separate approval.
- No use of lesion locations for patient-level detection. Setting 3 of the 3E
  pilot (lesion-centred slices) is characterization only.
- The GPU is checked first, and Ollama is not stopped.

## 2. Dataset-overlap checks

**Classes:**
- **confirmed**: the source states the dataset was used;
- **not indicated**: not named, but the training data is only partly
  disclosed, so overlap cannot be excluded;
- **unknown**: the source is ambiguous.

| Model | PI-CAI (our development data and research test) | Prostate-MRI-US-Biopsy (our external cohort) | Evidence |
|---|---|---|---|
| MedSigLIP-448 | **not indicated** | **not indicated** | The MedGemma technical report lists the training sets for MedSigLIP and MedGemma. The only MRI is "MRI-US1", 47,622 2D slices with reports; it appears to be internal US clinical data. PMC-OA (41,853 figure-caption pairs) could contain published figures from PI-CAI or UCLA papers, which is a low-volume risk. No prostate MRI dataset is named. [S1] |
| MedGemma 1 4B | **not indicated** | **not indicated** | same as MedSigLIP [S1] |
| MedGemma 1.5 4B | **not indicated** | **not indicated** | Adds "MRI Dataset 1": 167,674 multi-parametric MRI studies from a US outpatient radiology network, described as head, abdomen and knee. Prostate is not named, and "abdomen" could include pelvic or prostate MRI. The internal source is not UCLA as far as stated, but this cannot be verified. [S2] |
| Gemma 3 4B | **not indicated** | **not indicated** | General web-scale data; medical images are not itemized. Its role is a non-medical control. [S3] |
| ProViCNet | **unknown** (paper: excluded; released code and checkpoint names suggest otherwise) | **unknown** (same) | [PROVICNET_PROVENANCE_EVIDENCE.md](PROVICNET_PROVENANCE_EVIDENCE.md) |
| ProFound | **confirmed** | unknown (high risk) | [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md) §4 |
| Triad | **confirmed** | **confirmed** | same, §3 |

**Checks to repeat when access is restored**, before any run, recorded in this
document:
1. Read the model card at the exact pinned revision, including its
   "training data" section. Record the revision hash.
2. Search the technical report and the card for: PI-CAI, PROSTATEx,
   Prostate-MRI-US-Biopsy, UCLA, TCIA, prostate.
3. Classify each model with the classes above.
4. Wording rule: every result from a "not indicated" model is labelled "no
   documented overlap; training data partly undisclosed". It is never called
   "unseen".
5. If a check yields **confirmed** for PI-CAI, the model is not compared as an
   independent encoder on PI-CAI. It is reported only with that label, or
   dropped.

Pixel-level duplicate checks against undisclosed internal data are impossible.
That is a limitation, not something the agent can resolve.

## 3. Access requirements (the lead's own account; the agent does not accept terms)

| Model | HF repository | Terms | Gated | Approximate download | GPU (bf16, inference) |
|---|---|---|---|---|---|
| MedSigLIP-448 | `google/medsiglip-448` | Health AI Developer Foundations (HAI-DEF) | yes | a few GB (to verify) | < 4 GB |
| MedGemma 1.5 4B | `google/medgemma-1.5-4b-it` | HAI-DEF | yes | about 8–9 GB (to verify) | about 10 GB |
| Gemma 3 4B | `google/gemma-3-4b-it` | Gemma Terms of Use | yes | about 8–9 GB (to verify) | about 10 GB |

**Steps for the lead:**
1. Sign in to Hugging Face with your own account.
2. Open each page, read the terms, and accept them yourself.
3. On this machine, run `hf auth login` in a terminal you control. The token
   is stored in the local Hugging Face cache, never in the repository, and the
   agent never prints it.
4. Tell the agent that access is restored.

**What the agent then does** (metadata only, before any image is processed):
1. `hf auth whoami` (prints the account name only).
2. Fetch `config.json` / the model card at a pinned revision, and record the
   revision.
3. Re-run the overlap checks in §2.
4. Check free GPU memory.
5. Commit a run spec and prompts before any inference.

Downloads go to D: (C: is 94% full). The weights are never committed.

## 4. Order and compute (after access)

1. MedSigLIP development CV benchmark: embedding about 15–30 min plus CPU
   probes. It reuses the `clip-bench` code.
2. 3E pilot: 2 models × 50 patients × 3 settings × 3 paraphrases. About 1–2
   GPU-h.
3. Report at the next checkpoint. Results are development-only and labelled
   with their overlap class.

## Sources

- [S1] MedGemma Technical Report, arXiv 2507.05201 (v4), Table 1 and §2.1.1:
  https://arxiv.org/html/2507.05201v4
- [S2] MedGemma 1.5 Technical Report, arXiv 2604.05081 (v2):
  https://arxiv.org/html/2604.05081v2
- [S3] Gemma 3 model card: https://huggingface.co/google/gemma-3-4b-it

**How much of each source was read (2026-12-24):**
- **S1:** about the first 60% of the paper, including Table 1 and §2.1.1. The
  rest was not checked for further MRI mentions.
- **S2:** only through search-result excerpts. The full report must be read
  when the checks are repeated.
- **S3:** not re-read in this session.

All three classifications are therefore provisional.
