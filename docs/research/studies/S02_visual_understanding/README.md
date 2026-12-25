# S02. Do existing models understand prostate MRI anatomy, sequences and findings?

**Status:** **Benchmark protocol draft v0.1 written 2026-12-25 and waiting for approval** (not approved).
No S02 inference has been run on any clinical image. See the
[research portfolio](../../../RESEARCH_PORTFOLIO.md).

## Research question

Can general and medical VLMs identify the MRI sequence and anatomy and describe a visible finding, and do their answers depend on the image rather than on familiar language? Independent detection is kept separate from interpreting a known lesion.

## Progress so far

- CLIP benchmark v1 (OpenCLIP, BiomedCLIP: zero-shot near chance, linear probes 0.64–0.71; [VLM_BENCHMARK_RESULTS.md](../../../VLM_BENCHMARK_RESULTS.md)).
- Prepared, not run: MedSigLIP development-only benchmark and the MedGemma vs Gemma pilot ([ENCODER_VLM_BENCHMARK_PREPARATION.md](../../../ENCODER_VLM_BENCHMARK_PREPARATION.md)).

## Protocol package (draft v0.1, 2026-12-25)

| File | Content |
|---|---|
| [PROPOSED_BENCHMARK.md](PROPOSED_BENCHMARK.md) | 7 task families; lesion-centred (L) vs whole-exam (W) modes; input conditions C0–C7; models and eligibility; data; scoring; grounding measures; hallucination; reproducibility; gates G0–G7 |
| [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md) | Prostate VLM studies, MRI VQA benchmarks, counterfactual-grounding and sycophancy research, and what S02 takes from them |
| [REFERENCE_ANSWER_REQUIREMENTS.md](REFERENCE_ANSWER_REQUIREMENTS.md) | Which answers come from public annotations (tiers A/B) and which need radiologists (tier C) |
| [SAMPLE_QUESTIONS.md](SAMPLE_QUESTIONS.md) | Illustrative items for every family (no patient data) |
| [EXPERIMENT_MATRIX.md](EXPERIMENT_MATRIX.md) | Family × condition, models × stage, item counts, compute |
| [STATISTICAL_PLAN.md](STATISTICAL_PLAN.md) | Patient-level cluster bootstrap, primary tests (image gain; MedGemma vs Gemma), precision, reader agreement |
| [DATA_GOVERNANCE.md](DATA_GOVERNANCE.md) | No inference before approval; no cloud; what is never committed; permissions to review |
| [CLINICAL_ANNOTATION_PLAN.md](CLINICAL_ANNOTATION_PLAN.md) | Reader roles, calibration, reference answers, hallucination labelling, workload |

**Key design facts:**
- The main result is the **image effect** (correct image vs question only;
  answer-flipping mismatched image), not raw accuracy.
- Lesion-centred interpretation never asks whether a lesion is present.
  Whole-exam detection uses no lesion information to choose its inputs.
- The 3E pilot (prepared, not run) would become the G4 pilot. Its frozen
  config is not edited; a new versioned config would be written.

## Dependencies

Hugging Face access to the gated models (the lead accepts the terms personally); radiologist-defined questions and reference answers.

## Approval required

Lead approval to run each benchmark; a separate pre-specified protocol before any UCLA or UCSF look.
