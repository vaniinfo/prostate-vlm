# R01 novelty assessment (scoping stage, 2026-12-25)

**Status: EXPLORATORY. This file makes no novelty claim.** It records what the
scoping searches found and what must be checked before any claim of
differentiation is made. In line with the lead's instruction, novelty is
**not** claimed.

## 1. What the scoping searches found

| Question | Finding so far | Confidence |
|---|---|---|
| Is there a prostate-specific review of foundation models and VLMs? | None found (PubMed searches P5, P10, P19; web/arXiv searches W1–W3) | Moderate. Embase, Scopus, WoS and IEEE were not searched |
| Does any review chart image-reading and report-only models together for prostate? | None found. Existing reviews either exclude text-only LLMs or cover text only | Moderate |
| Does any review use a capability ladder from anatomy to verification? | Not found in this form. Belue & Turkbey 2022 was **read in full (2026-12-25)**: a CNN-era task list (segmentation, detection, classification, workflow uses) with nothing on language, grounding or verification. Credit it as a precursor for the lower rungs only. Kalinzi 2026 (chest X-ray) remains a possible precedent | **Moderate**: the upper rungs (language, grounding, verification) have no prostate precedent found; the lower rungs do |
| Does any review audit prostate pretraining/test overlap model by model? | Not found. The principle appears in Tordjman 2026 and the PI-RADS Steering Committee 2025 | Moderate |
| Is the evidence base big enough? | About 25 image-reading records plus 14 or more report-only records. The image-reading evidence for language, grounding and verification is very thin | Moderate |

## 2. Honest summary

- **A review with a different emphasis looks feasible, but the margin is
  narrow.**
- Much of the possible contribution would be in the *framing*:
  - the capability taxonomy;
  - the input-type distinction (what the model actually looks at);
  - the overlap audit.

  Peer reviewers may see framing as weaker than new evidence synthesis.
- The strongest empirical message seen so far:
  - general and medical VLMs are at or near chance on prostate MRI images
    without task-specific training;
  - performance comes from radiologist text.

  This rests on a few small studies, four of them preprints.
- The text-only arm (≥14 studies, not yet reviewed for prostate) adds real
  content.

## 3. Conditions before any novelty statement

1. Run the formal search: Embase, Scopus, WoS, IEEE Xplore, ACM DL and the
   arXiv API.
2. Read in full:
   - Belue & Turkbey 2022;
   - Fujiwara 2026;
   - Cavallo 2026;
   - the npj versions of ProViCNet and Decipher-MR.
3. Re-check for new reviews:
   - at protocol registration;
   - again before submission.
4. Have a radiologist co-author confirm that the capability taxonomy is
   clinically meaningful.
5. Resolve these data conflicts:
   - the A4-MR prostate dataset size (about 1,000 vs 300);
   - the EmbeddingProstate table numbers (check against the PDF);
   - the Hu 2026 Dice definition;
   - the Cheng 2026 full text.

## 4. Options for the lead

| Option | Description | Assessment |
|---|---|---|
| A | Standalone scoping review as scoped | Feasible. The margin is narrow and the risk of being overtaken is high |
| B | Narrow R01 to "do multimodal models read the image?": the input-type audit plus zero-shot evidence plus the text-only arm | Sharper. Overlaps the R05 language layer |
| C | Merge with R05 into one review of language-capable AI in prostate MRI | Fewer, stronger papers. Larger scope |

**No recommendation yet.** This choice needs the lead and a radiologist
co-author.
