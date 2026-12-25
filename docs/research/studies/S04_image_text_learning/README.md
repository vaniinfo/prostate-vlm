# S04. Image–text representation learning (Track B)

**Status:** On hold (Phase 4 not authorized). **Preliminary research proposal (D-24.35).** No model trained; no report reconstructed.

**Lead decision D-24.35 (2026-12-25):**
- The 40–160 GPU-h of training is **not authorized**.
- The public-data control experiment is **preserved for possible future consideration**.
- Clinical collaboration requirements for genuine paired MRI–report data are to be prepared ([CLINICAL_DATA_REQUIREMENTS.md](CLINICAL_DATA_REQUIREMENTS.md)).
- Phase 4 stays on hold. See the
[research portfolio](../../../RESEARCH_PORTFOLIO.md).

## Research question

Does pairing prostate MRI with meaningful clinical descriptions or authentic reports improve image representations compared with image-only training?

## Progress so far

- Track B feasibility review; Option B provisionally approved (D-24.11). The public PI-CAI text is annotation-derived, with only four distinct label-free descriptions ([TRACK_B_OPTION_B_SUMMARY.md](../../../TRACK_B_OPTION_B_SUMMARY.md)).

## Proposal package (draft v0.1, 2026-12-25)

| File | Content |
|---|---|
| [LITERATURE_COMPARISON.md](LITERATURE_COMPARISON.md) | Preserved finding (4 distinct label-free texts); EmbeddingProstate, Prost-LM and others; general evidence on text vs labels vs image-only SSL; controls; paired-data routes; reassessment of Track B Option B |
| [PROPOSED_METHODOLOGY.md](PROPOSED_METHODOLOGY.md) | Matched arms E2–E5 and controls (text shuffle, word order, InfoNCE, tabular, lookup); matching rules; label-leakage controls; layered evaluation separating retrieval from image understanding |
| [TEXT_SUPERVISION_FEASIBILITY.md](TEXT_SUPERVISION_FEASIBILITY.md) | What each text source can and cannot test; verdict |
| [CLINICAL_DATA_REQUIREMENTS.md](CLINICAL_DATA_REQUIREMENTS.md) | Legitimate paired MRI–report data: ethics, DUA, on-site de-identification, collaboration models |
| [COMPUTE_ESTIMATE.md](COMPUTE_ESTIMATE.md) | About 40–160 GPU-h for the public-data control study (reduced option 10–40) |
| [APPROVAL_REQUIREMENTS.md](APPROVAL_REQUIREMENTS.md) | Ordered decisions; standing prohibitions |

**Key point:** public data can test only whether writing labels as text
changes learning (expected: no). Whether clinical language adds information
beyond structured labels needs genuine reports from an institutional partner.

## Dependencies

The lead's discussion with the radiologist (D-24.20); richer text sources.

## Approval required

**Phase 4 is not authorized.** Needs lead approval after the radiologist discussion.
