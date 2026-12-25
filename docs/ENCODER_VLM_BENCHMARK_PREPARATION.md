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

## 2. Dataset-overlap checks (full-text review, 2026-12-24)

**Classes** (lead instruction: separate real absence from missing information):
- **confirmed in training**: a source names the dataset as training data;
- **confirmed absent**: the training data is fully enumerated and the dataset
  is not in it;
- **not named, insufficient disclosure**: the dataset is not named, but part
  of the training data is internal or undescribed. Overlap **cannot be
  excluded**. This is not evidence of absence.

**Method.**
- The full HTML of all three technical reports was converted to text and read
  end to end, including appendices and references: S1 (154k characters), S2
  (67k) and S4 (79k).
- Each was searched for PI-CAI, PICAI, PROSTATEx, Prostate-MRI-US-Biopsy,
  UCLA, TCIA, "Cancer Imaging Archive", IDC, prostate and pelvis.
- Every dataset table was read. The model cards were read too.
- **Not done:** figures were not inspected, and the Med-Gemini training list
  that MedGemma "largely followed" was not read. Neither could turn the result
  into "confirmed absent".

| Model | PI-CAI / PROSTATEx | Prostate-MRI-US-Biopsy (UCLA) | Why |
|---|---|---|---|
| MedSigLIP-448 | **not named, insufficient disclosure** | **not named, insufficient disclosure** | The model card lists "Radiology dataset 1: … CT and MRI studies across body parts from a US-based radiology outpatient diagnostic center network", with no body-part list. Training also includes PMC-OA figures and WebLI web images (undescribed). [S1, S3] |
| MedGemma 1 4B | **not named, insufficient disclosure** | **not named, insufficient disclosure** | Table 1 lists "MRI-US1 · 47,622 · 2D MRI slices & free-form reports" (internal; regions never stated). The data "largely followed" Med-Gemini, so Table 1 is not complete: the cards add TCGA, CAMELYON and SCIN. It also includes PMC-OA and the Gemma 3 mixture. [S1] |
| MedGemma 1.5 4B | **not named, insufficient disclosure** | **not named, insufficient disclosure** | It inherits all of MedGemma 1's data (S2 Table 1 is "additional" data). It adds "MRI Dataset 1" (167,674 multi-parametric MRI studies of head, abdomen and knee from a US outpatient network). Listed sequences: T1w, T2w, GRE and SWI; DWI is not listed. Whether "abdomen" includes the pelvis is undisclosed. [S2, S3] |
| Gemma 3 4B | **not named, insufficient disclosure** | **not named, insufficient disclosure** | Images are described only as "a wide range of images". The report itemizes no image datasets. [S4, S5] |
| ProViCNet | unknown (paper: excluded; code and checkpoint names suggest included) | unknown | [PROVICNET_PROVENANCE_EVIDENCE.md](PROVICNET_PROVENANCE_EVIDENCE.md); stays **blocked** |
| ProFound | **confirmed in training** | unknown (high risk) | [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md) §4 |
| Triad | **confirmed in training** | **confirmed in training** | same, §3 |

**No model is "confirmed absent".**

**Weak evidence against overlap** (supportive only, not exclusion):
- The internal MRI sources are a "US-based radiology outpatient diagnostic
  center network". PI-CAI is Dutch and Norwegian, and UCLA is an academic
  centre, so neither matches that description.
- SLAKE's pelvic images are CT, not MRI.
- VQA-RAD (MedPix) predates PI-CAI.

**Residual risk.** PMC-OA could contain published example figures from
PI-CAI, PROSTATEx or UCLA papers, as rendered figure crops. This cannot be
checked from what is disclosed.

**Wording rule for results.** Every result from these four models is labelled
"no documented overlap; training data only partly disclosed". It is never
called "unseen" or "independent".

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

## 5. Prepared artifacts (2026-12-24; nothing run on these models)

| Artifact | Purpose | State |
|---|---|---|
| `configs/clip_benchmark_medsiglip.yaml` (`clip-bench-v2-medsiglip`) | MedSigLIP zero-shot and linear probe. Prompts, inputs, slice rule and probe grid are copied unchanged from `clip-bench-v1`. Sets `test: null`, so the run is development CV only. | frozen; `revision` must be pinned and committed before embedding (the script refuses otherwise) |
| `load_hf_siglip` in `src/prostate_vlm/models/clip_adapters.py` | loads SigLIP through `transformers` at a pinned revision; size and normalization come from the checkpoint's processor; max-length text padding | tested on a tiny random SigLIP (`tests/test_hf_siglip_adapter.py`) |
| Development-only mode of `scripts/run_clip_benchmark.py` | with `test: null`, no test cohort is embedded or scored; development-OOF reports instead. Behaviour with a test cohort is unchanged. | exercised on the v1 OpenCLIP embeddings (development data only) |
| `configs/vqa_pilot_3e.yaml` (`vqa-pilot-3e-v1`) | questions, 3 paraphrases each, answer sets, controls (text only, shuffled image), reporting | frozen. Setting 3 (lesion-centred) is dropped: PI-CAI lesion masks are csPCa-only, so the reference would have no negative class. |
| `scripts/select_vqa_pilot_sample.py` | 25 positive + 25 negative patients from `picai_dev_pool_eval`, seed 20261224 | run; deterministic; sample hash `c18e92b232ce5c33`; list stored locally only |
| 3E generation runner | image rendering, chat template, generation, scoring | **not written yet.** It needs the models' processors and image limits, available only after access. It will be committed and dry-run before any scored run. |

## Sources

- [S1] MedGemma Technical Report, arXiv 2507.05201v4 (full text): https://arxiv.org/html/2507.05201v4
- [S2] MedGemma 1.5 Technical Report, arXiv 2604.05081v2 (full text): https://arxiv.org/html/2604.05081v2
- [S3] Model cards: https://huggingface.co/google/medsiglip-448 ,
  https://huggingface.co/google/medgemma-1.5-4b-it , and
  https://developers.google.com/health-ai-developer-foundations/medsiglip/model-card
  The developers.google.com MedGemma card now describes MedGemma 2, so the HF
  card was used for 1.5.
- [S4] Gemma 3 Technical Report, arXiv 2503.19786, §2.2
- [S5] Gemma 3 4B model card: https://huggingface.co/google/gemma-3-4b-it

The full-text review was done on 2026-12-24 by a research subagent. Its key
quotes were spot-checked against the earlier partial reading of S1 (Table 1
matches).
