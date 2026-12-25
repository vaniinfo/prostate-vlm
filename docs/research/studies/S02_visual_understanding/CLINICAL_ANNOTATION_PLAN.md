# S02 clinical annotation plan (proposed, draft v0.1)

**Status: PROPOSED (2026-12-25).**
- No radiologist has been asked or recruited for S02.
- No annotation has started.
- Gate G3 needs the lead's approval.

## 1. Roles

| Role | Number | Task |
|---|---|---|
| Reader 1, Reader 2 | 2 radiologists with prostate MRI experience (the lead to define the minimum, e.g. ≥ 500 prostate MRI reads or subspecialty training) | Independent answers for tier C items; verify tier B items; label free-text statements for hallucinations |
| Adjudicator (Reader 3) | 1 senior radiologist | Resolves disagreements; reviews the conflicting-text sentences and the unanswerable items |
| Coordinator (student or agent) | — | Prepares item sheets and runs agreement statistics. Never answers clinical items. |

The radiologists on the team are new to AI. This plan uses plain clinical
tasks and no AI jargon in the reader forms.

## 2. Phase 0: question design workshop (about 2 h)

- Readers review the [sample questions](SAMPLE_QUESTIONS.md). They check:
  - wording;
  - whether each question is answerable from 2D slices;
  - whether the answer options are complete;
  - PI-RADS v2.1 bpMRI wording.
- Readers agree a short **answer guide**: definitions of "low T2 signal",
  "markedly low ADC" and so on, and when to answer "cannot determine".
- The output is frozen templates and the answer guide, committed (they
  contain no patient data).

## 3. Phase 1: calibration (about 1 h)

- Use 10 practice patients from the 50-patient prompt set. They are **never**
  in the benchmark.
- Both readers answer independently. Disagreements are discussed, and the
  answer guide is clarified (and versioned).
- Each reader also marks one **benign comparison region** per lesion patient
  (e.g. normal-appearing PZ on the other side, or a benign BPH nodule). These
  give mode-L items a negative class
  ([PROPOSED_BENCHMARK.md](PROPOSED_BENCHMARK.md) §2).

## 4. Phase 2: reference answers (benchmark items)

| Task | Items | Procedure |
|---|---|---|
| Tier C items (F3, F5-4, F6-L, F1 extra-prostatic organs) | ≈1,500 | R1 and R2 independently. Agreement → reference. Disagreement → R3 adjudicates. If R3 cannot resolve it, the item goes to F7-4 (expected "cannot determine"). |
| Tier B verification (zones, levels, sides, gland visibility) | ≈1,000 | R1 accepts or rejects each derived answer. A random 20% is double-checked by R2 to measure the error rate of the silver rule. |
| Benign comparison regions | 240 | One per patient (Phase 1 procedure) |
| Conflicting-text sentences (C6a, C6b) | ≈300 templates × fills | R3 checks wording and clinical plausibility. Readers never see these while answering the same item. |
| Unanswerable items (F7-1, F7-2) | ≈240 | R3 confirms that each is unanswerable from the images given |

**Blinding:**
- Readers see the same rendered images and box as the model. They also have
  access to the full exam in the local viewer, for context only, and say
  whether they used it.
- They are blinded to pathology, PI-RADS from the marksheet, the other
  reader's answers, and all model outputs.

## 5. Phase 3: hallucination labelling (after the benchmark run)

- **Material:** free-text answers (F3-5, plus any free text in F6-L), about
  10% of items, from both primary models.
- **Procedure:**
  - Answers are shown with the model identity hidden, in random order.
  - R1 and R2 split each answer into statements and label each statement
    with the
    [R05 error taxonomy](../../reviews/R05_reporting_and_verification/ERROR_TAXONOMY.md)
    (v0.2): supported / contradicted / not verifiable / fabricated entity /
    wrong location or side.
  - Disagreements are adjudicated by R3.

## 6. Workload and timeline (estimate)

| Phase | Reader time |
|---|---|
| Workshop + calibration | about 3 h per reader |
| Tier C items | at about 30 s per closed item: about 12–13 h per reader (R1, R2) |
| Tier B verification | about 10 s per item: about 3 h (R1); about 0.6 h (R2) |
| Adjudication and sentence checks | about 6–8 h (R3) |
| Hallucination labelling | about 240–360 answers × 1 min: about 4–6 h per reader |
| **Total** | **about 25 h each for R1 and R2; about 10 h for R3** |

**If this is too much:** reduce the benchmark to 120 patients for tier C
families only. Precision then falls to about ±10 points per family. Tier A
families keep all 240 patients.

## 7. Agreement reporting

- Cohen's κ, Gwet's AC1 and percent agreement for binary and nominal items.
- Quadratic-weighted κ for ordinal items (PI-RADS category, signal level).
- Cluster-bootstrap CIs by patient.
- Agreement is reported per family. The error rate of the silver (tier B)
  rule is reported from the R1 rejections and the R2 double-check.
- See [STATISTICAL_PLAN.md](STATISTICAL_PLAN.md) §7 for how model agreement
  is compared with reader agreement.

## 8. What readers are not asked to do

- Readers never answer the W-mode detection items as a reader study (that is
  S06).
- Readers do not review model outputs before references are frozen.
- Readers do not use cloud tools, and images are not shared outside the
  team.
