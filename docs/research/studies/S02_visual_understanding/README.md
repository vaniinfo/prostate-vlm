# S02. Do existing models understand prostate MRI anatomy, sequences and findings?

**Status:** Proposed (not approved). This folder will hold the protocol, notes and drafts
for this project once it is approved. See the
[research portfolio](../../../RESEARCH_PORTFOLIO.md).

## Research question

Can general and medical VLMs identify the MRI sequence and anatomy and describe a visible finding, and do their answers depend on the image rather than on familiar language? Independent detection is kept separate from interpreting a known lesion.

## Progress so far

- CLIP benchmark v1 (OpenCLIP, BiomedCLIP: zero-shot near chance, linear probes 0.64–0.71; [VLM_BENCHMARK_RESULTS.md](../../../VLM_BENCHMARK_RESULTS.md)).
- Prepared, not run: MedSigLIP development-only benchmark and the MedGemma vs Gemma pilot ([ENCODER_VLM_BENCHMARK_PREPARATION.md](../../../ENCODER_VLM_BENCHMARK_PREPARATION.md)).

## Dependencies

Hugging Face access to the gated models (the lead accepts the terms personally); radiologist-defined questions and reference answers.

## Approval required

Lead approval to run each benchmark; a separate pre-specified protocol before any UCLA or UCSF look.
