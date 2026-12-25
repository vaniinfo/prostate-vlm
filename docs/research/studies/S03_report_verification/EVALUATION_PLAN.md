# S03 evaluation plan, including the initial radiologist evaluation design (proposed, draft v0.1)

**Status: PROPOSED (2026-12-25).**
- Nothing has been run.
- No radiologist has been recruited.
- No patient images are shared.

## 1. Questions the evaluation answers

1. When a claim is false, how often does the verifier say REFUTES (or at
   least does not say SUPPORTS)?
2. When a claim is true, how often does it wrongly say REFUTES (false alarm)?
3. How often does it say UNCERTAIN or INSUFFICIENT? Is that honest (are those
   claims actually hard for readers too)?
4. Does it catch the named error mechanisms:
   - mismatched sequence;
   - misalignment;
   - missed lesion;
   - unsupported measurement;
   - overconfidence?
5. How much does image evidence add over an image-blind verifier?

## 2. Claim sets (no real reports; none reconstructed)

| Set | Source | Size (planned) | Ground truth |
|---|---|---|---|
| **S-true** | Claims generated from templates using reference annotations (E1 geometry, AI masks verified by readers, metadata). Example: "lesion in the right PZ, mid-gland, 12 mm". | ≈ 600 claims from 150 development patients | True by construction; readers check a sample |
| **S-false** | S-true claims with **one** controlled error each: side swap, zone swap, level shift, size ×0.5 or ×2, volume ±40%, ADC direction inverted, sequence swap ("on T2W" for a PZ size), a nonexistent DCE description, "definite" wording added to a borderline claim | ≈ 600 (balanced across error types) | False by construction; readers check that each is realistic (X7) |
| **S-borderline** | Claims inside the tolerance grey zone, or at PZ/TZ borders | ≈ 150 | Expected UNCERTAIN; reader consensus |
| **S-VLM** | Claims split from S02 free-text answers (F3-5) of MedGemma and Gemma (only after S02 runs, with approval) | ≈ 300–500 | Reader consensus (§4) |
| **S-mechanism** | The same exams with controlled input faults: ADC replaced by T2W but labelled ADC; ADC shifted by 3, 5 and 10 mm; lesion region outside every candidate (simulated miss) | ≈ 150 exams | Known by construction |

**Rules:**
- **Falsified claims are a controlled benchmark, not a stand-in for real
  reports (D-24.35).**
  - S-false tests whether the verifier catches *known, injected* errors.
  - It cannot show how the verifier performs on the errors that real
    generators make, which may be subtler, combined or of other types.
  - Results on S-true and S-false are reported separately from S-VLM (real
    generated text), and from any future real-report set. They are never
    pooled into one headline number.
- **Mode separation (from S02):** claims about lesion attributes use the
  lesion's region. Presence claims (K1) are evaluated on whole exams, where
  evidence was collected without lesion information.
- All synthetic claims are labelled "synthetic" in every table. They are
  never presented as real report text.

## 3. Data

- **PI-CAI development pool only.** Patients used to validate evidence
  sources (X3) are kept apart from the claim-evaluation patients.
- **Not used:**
  - the PI-CAI research test (already observed);
  - UCLA (reserved for pre-specified VLM evaluations);
  - UCSF (unopened).
- Real reports would need an institutional agreement (see S04's clinical
  data requirements). None are used or reconstructed.

## 4. Initial radiologist evaluation design

### Readers
- Two radiologists experienced in prostate MRI (R1, R2), plus an adjudicator
  (R3).
- They may be the same readers as in S02. In that case, S02 references are
  frozen first.

### Tasks
| Task | Material | Output |
|---|---|---|
| A. Calibration | 10 practice exams, not in the evaluation set | A shared answer guide for the four verdict labels |
| B. Claim verdicts | All of S-borderline and S-VLM, plus a 20% sample of S-true and S-false | Each reader labels each claim SUPPORTS / UNCERTAIN / REFUTES / INSUFFICIENT from the images, **blind to the verifier and to the claim's origin** (synthetic or VLM) |
| C. Error realism | All S-false error templates, plus a 10% sample of fills | "Realistic / unrealistic"; wording fixes |
| D. Harm ranking | One rating per error type and claim type | Harm on an ordinal scale (none / minor / could change management / could cause harm). This links to R05 clinical questions A1–A4. |
| E. Certainty appropriateness | S-VLM claims with hedged or definite wording | Is the stated certainty justified? |

**Blinding and order:**
- Exams are presented in random order. Readers use a local viewer (all
  sequences) and an offline form.
- Readers never see verifier output, other readers' answers or pathology.

**Reader time estimate:**
- About 1,000 claim verdicts × about 40 s ≈ 11 h per reader.
- Plus calibration and ranking, about 2 h.
- The adjudicator needs about 4–6 h.
- A reduced option (S-VLM + S-borderline only) takes about 6 h per reader.

## 5. Measures

| Measure | Definition |
|---|---|
| Refute sensitivity | Share of false claims labelled REFUTES (primary), or REFUTES/UNCERTAIN (secondary) |
| False-alarm rate | Share of true claims labelled REFUTES |
| Wrongful support | Share of false claims labelled SUPPORTS (the most harmful failure) |
| Abstention rate | Share of claims labelled UNCERTAIN or INSUFFICIENT, by claim type |
| Agreement with readers | 4-class Cohen's κ, Gwet's AC1 and the confusion matrix against reader consensus. Compared with reader–reader agreement. |
| Per-mechanism detection | Share of S-mechanism faults flagged (`sequence_mismatch`, `misregistration`, `possible_omission`, `unanchored_measurement`, overconfidence) |
| Image-evidence gain | Each measure for the full verifier vs the image-blind verifier (paired) |
| Oracle gap | Full verifier vs the oracle-evidence ablation |

**Uncertainty in the estimates:**
- Cluster bootstrap by patient: 2,000 resamples, seed 20261224.
- All results are **exploratory**. No hypothesis test is pre-specified in
  v0.1. If the lead wants a confirmatory claim, a primary measure (proposed:
  wrongful-support rate, full vs image-blind) and a sample size would be
  fixed at the next protocol version, before any run.

## 6. Leakage and circularity checks

1. Confirm that the verifier code never loads E1 or reader files. Tested with
   an import or file-access audit in CI before any run.
2. Confirm that the evidence record hash and timestamp precede claim parsing.
3. Confirm that no evidence model was trained on the evaluation patients (I2).
4. The S-VLM generator models are excluded from E8.

## 7. Gates

| Gate | What | Touches images? |
|---|---|---|
| G0 | This design (lead review) | No |
| G1 | Clinical questions answered; tolerances set (X1, X2) | No |
| G2 | Claim generator, parser and verifier code tested on **synthetic arrays only** | No |
| G3 | Evidence-source validation (X3) on development patients | Yes (local, development) |
| G4 | Readers and permissions (as in S02 data governance) | Readers view public PI-CAI locally |
| G5 | Freeze; then evaluation on the claim sets | Yes |
| G6 | S-VLM set (after S02 results exist and with approval) | Yes |
