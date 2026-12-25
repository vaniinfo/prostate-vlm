# S03. Verifying report statements against image evidence

**Status:** **Preliminary research proposal (D-24.35)**: framework draft v0.1 (2026-12-25). Not an approved protocol.
Nothing is implemented. This is not a clinical decision-support system. No patient images are shared. See the
[research portfolio](../../../RESEARCH_PORTFOLIO.md).

## Research question

Can statements in a prostate MRI report (location, size, PI-RADS category, sequence findings) be checked automatically against the images and structured annotations?

## Progress so far

- None beyond the literature and data-availability assessment.

## Lead decision D-24.35 (2026-12-25)

- Continue literature verification and conceptual protocol development.
- Clinical measurement tolerances and error-severity definitions stay
  **provisional** until radiologist consultation.
- **Absence of detector evidence is not evidence of lesion absence**
  ([CLAIM_TAXONOMY.md](CLAIM_TAXONOMY.md) §3a).
- Evidence collection stays independent and claim-blinded.
- Deliberately falsified claims are a **controlled verification benchmark**,
  not a substitute for evaluating real generated reports
  ([EVALUATION_PLAN.md](EVALUATION_PLAN.md) §2).
- Await the approved chest X-ray framework documentation.

## Protocol package (draft v0.1, 2026-12-25)

| File | Content |
|---|---|
| [LITERATURE_EVIDENCE.md](LITERATURE_EVIDENCE.md) | Verification methods in other organs; the prostate measurement-variability limits; evidence on the named error mechanisms; why self-verification is excluded |
| [PROPOSED_ARCHITECTURE.md](PROPOSED_ARCHITECTURE.md) | Claim-blinded evidence collection, evidence trust tiers, independence rules I1–I7 against circular verification, ablations |
| [CLAIM_TAXONOMY.md](CLAIM_TAXONOMY.md) | Claim types K1–K7 (plus K8–K11 recorded only), the four verdicts, per-claim decision rules (placeholder tolerances), error mechanisms |
| [REFERENCE_REQUIREMENTS.md](REFERENCE_REQUIREMENTS.md) | Reference standard (evaluation only) vs validated evidence vs unvalidated evidence; per-claim requirements; tasks needing an expert (X1–X9) |
| [EVALUATION_PLAN.md](EVALUATION_PLAN.md) | Synthetic true and false claim sets, VLM claims, input-fault sets, initial radiologist evaluation design, measures, gates |
| [CLINICAL_QUESTIONS.md](CLINICAL_QUESTIONS.md) | Questions for radiologists: tolerances, labels, error mechanisms, evidence trust, harm |
| [ILLUSTRATIVE_EXAMPLES.md](ILLUSTRATIVE_EXAMPLES.md) | Nine fictional worked examples (no patient data) |

**Note on the chest X-ray framework:**
- It is used as conceptual inspiration only.
- Its approved documentation has not yet been provided to the repository.
- The architecture will be compared with it when it is, and the differences
  logged.

## Dependencies

Authentic or carefully constructed report text; a clinical collaborator; R05.

## Approval required

Lead approval; any use of real reports needs an approved collaboration and data agreement.
