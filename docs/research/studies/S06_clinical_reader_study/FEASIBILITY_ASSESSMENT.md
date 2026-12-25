# S06 feasibility assessment (proposed)

**Status: exploratory assessment (2026-12-25).** It informs the review. It is
not a decision.

## 1. Summary

| Question | Assessment |
|---|---|
| Is the question clinically relevant? | **Probably yes**, but this needs clinical confirmation. Published prostate studies test only score + map; readers sometimes ignore AI; automation bias is large in other imaging. Whether *evidence* changes reliance is untested in prostate MRI. |
| Could a differentiated study evaluate evidence rather than scores? | **Yes, with a controlled-AI design.** It holds the AI's accuracy fixed and changes only the form (score+map vs verified evidence). With real AI, form and quality are confounded, and the components do not exist yet. |
| Is it feasible now? | **Not for a formal study.** It needs a clinical partner, ethics approval, readers and a display prototype. **A usability study (Stage 1) is feasible first**, after approval, using public de-identified data. |
| Should a usability study come first? | **Yes** (recommended): engagement, display design and reading time are unknown, and they decide the size and cost of the formal study. |

## 2. Clinical relevance (to confirm in Stage 0)

| For | Against or uncertain |
|---|---|
| PI-RADS reading depends on location, size and sequence evidence, so evidence matches how radiologists reason | Radiologists may prefer a simple score and find evidence displays slow |
| Over-reliance on scores is a known risk; information rather than recommendations reduces automation bias (Goddard 2012) | The benefit may be small and hard to show with AUROC |
| Measurements (volume, PSAD) are part of every report; AI could save time | AI volume is already in some commercial tools; a novel contribution would be in the combination with verification |

## 3. Reader burden

| Design | Reads per reader | Time per reader (at about 2–5 min per read) |
|---|---|---|
| Fully crossed, 5 arms × 150 cases | 750 | 25–60 h (**not feasible**) |
| Fully crossed, 3 arms × 150 cases | 450 | 15–38 h (heavy) |
| **Split-plot, 3 arms, 4 reader groups × ≈ 50 cases** | ≈ 150 | 5–13 h + washout (**feasible**) |
| Stage 1 usability, 10–20 cases × 2–3 displays | 20–60 | 2–4 h |
| Stage 2 pilot, 40–60 cases × 3 arms (split) | 60–90 | 3–8 h |

## 4. Sample-size planning (anchors, not calculations)

- **Assisted vs unassisted** in prostate MRI: ΔAUROC about 0.03–0.05.
  - Detected with 7–9 readers × 100–150 cases (Winkel 2021; Maki 2024).
  - Precisely estimated with 61 readers × 60 cases each, from a pool of 360 (Twilt 2025; full text checked).
  - Not detected with 4–6 readers × 100–150 (Arslan 2023; Ponsiglione 2026).
- **Two assisted forms** (A1 vs A4) will likely differ by less. An AUROC
  primary endpoint could need ≥ 12 readers × ≥ 200 cases.
- **A seeded-error endpoint** (accuracy on 30–40 seeded cases per reader) may
  show larger effects. Dratsch 2023 found drops of 35–60 points with
  incorrect AI.
- **The formal size comes from Stage 2 variance components**
  (Hillis–Schartz / iMRMC). Every number above is a planning guess.

## 5. Randomisation, washout, blinding: feasibility

| Element | Feasible? | Note |
|---|---|---|
| Counterbalanced arm order (Latin square) | Yes | Needs reader groups of equal size (multiples of 3 for 3 arms) |
| ≥ 4-week washout | Yes | Extends the calendar time to about 3–4 months for Stage 3 |
| Blinding to arm | No (inherent) | Analysts blinded instead |
| Blinding to prevalence and reference | Yes | Enrichment stated only as "mixed" |
| Seeded errors | Yes, with ethics approval | Debrief required |

## 6. Main risks

| Risk | Mitigation |
|---|---|
| No clinical partner | Stage 0 and Stage 1 can use public de-identified data. A formal study waits for a partner. |
| The real-AI components (S02/S03) fail | The controlled-AI design does not depend on them |
| Readers ignore the AI | Measure engagement in Stage 1; redesign the display |
| A small effect needs more readers than are available | Choose a seeded-error primary endpoint; multi-site recruitment |
| Recall of public cases | Prefer partner cases; record which readers took part in PI-CAI |
| Ethics delays (deception) | Submit Stage 1 without deception first; add seeded errors in Stage 2/3 |

## 7. Recommendation for review

1. Approve **Stage 0** (clinical consultation) as the next step, with no
   recruitment by the agent.
2. Decide controlled vs real AI. The recommendation is controlled AI for the
   formal comparison.
3. If a partner is found, prepare a **Stage 1 usability protocol** for
   ethics review. Do not proceed to a formal MRMC study until Stage 1 and
   Stage 2 are complete.
