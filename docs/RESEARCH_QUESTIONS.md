# Research questions: assessment and recommendation

The seven original research questions, assessed against the Phase 1 evidence
([LITERATURE_REVIEW.md](LITERATURE_REVIEW.md), [RESEARCH_GAPS.md](RESEARCH_GAPS.md),
[DATASET_FEASIBILITY_MATRIX.md](DATASET_FEASIBILITY_MATRIX.md),
[COMPUTE_FEASIBILITY.md](COMPUTE_FEASIBILITY.md)). Hypotheses are stated so
they can fail; we do not assume they will be supported.

Feasibility is judged for an 11th-grade student team supervised by a mentor,
using public data and one shared RTX 3090.

## Summary

| RQ | Verdict | Priority |
|---|---|---|
| RQ1 general LVLMs on prostate MRI | **Keep, revise** (benchmark with structured GT) | **High** — Study 1 |
| RQ2 medical vs general | **Keep, merge with RQ1** (same-backbone pairs) | **High** — Study 1 |
| RQ3 prostate contrastive vs medical CLIP (retrieval) | **Revise**: B1 retrieval = pipeline validation, not a headline result | Medium (secondary) |
| RQ4 sequence combinations | **Keep as ablation** inside Study 2 | Medium |
| RQ5 cross-dataset generalisation | **Keep as an evaluation axis** for every study, not standalone | Required |
| RQ6 contrastive pretraining → downstream classification | **Keep, revise** (does B1 text add value over image-only SSL and supervision?) | **High** — Study 2 |
| RQ7 pretraining → localisation/segmentation | **Defer** | Low |

---

## Decisions of 2026-12-21 (Phase 2 authorization)

The project lead approved the two-study plan with these refinements:

- **Study 1** (RQ1 + RQ2): benchmark existing general-purpose and medical VLMs
  on prostate MRI.
- **Study 2** (RQ6): does annotation-derived clinical text improve prostate MRI
  representation learning, compared with image-only and structured-label
  learning? Experimental arms:

  | Arm | Pretraining signal | Role |
  |---|---|---|
  | E1 | Conventional supervised image classification | Supervised reference |
  | E2 | Image-only self-supervised learning | Is language needed at all? |
  | E3 | Image learning with structured clinical-label supervision | Is text better than the labels it was generated from? |
  | E4 | Image–text contrastive learning with annotation-derived text (B1) | Main condition |
  | E5 | Authentic MRI–report contrastive learning (B2) | Only if suitable data become available |

  Arms use comparable image encoders, training data, downstream protocols and
  compute budgets wherever possible. Outcomes: downstream classification,
  label efficiency, external generalization.
- **Not evidence:** retrieval of repeated annotation templates is not evidence
  of report understanding.
- **False negatives:** clinically equivalent descriptions create false
  negatives in InfoNCE. Multi-positive or supervised contrastive objectives are
  evaluated alongside standard InfoNCE. Phase 2 measured how pervasive
  identical descriptions are:
  [ANNOTATION_TEXT_SCHEMA.md](ANNOTATION_TEXT_SCHEMA.md) §6.
- **RQ7** (localization and segmentation) is deferred. Spatial annotations stay
  in the data contract, so it can be resumed.
- **RQ3, RQ4, RQ5** are retained where relevant:
  - RQ3 becomes a pipeline/retrieval check inside Study 2 (E4);
  - RQ4 is the sequence ablation inside Studies 1 and 2;
  - RQ5 is the external-validation axis of both studies (Prostate-MRI-US-Biopsy).
- **No novelty claims** until the literature review supports them.

## RQ1 — How well do existing general-purpose LVLMs understand prostate MRI?

- **Already studied:** one preprint (A4-MR ✔︎) — zero-shot PI-RADS ≥ 4 balanced
  accuracy at/below chance on 60 proprietary studies, with many unanswered;
  one study showing images did not improve LLM correctness `[wang_qims_2026]`.
- **Unanswered:** systematic, reproducible evaluation on public data across
  task types (anatomy, sequence identification, lesion presence, zone,
  csPCa), with structured ground truth, prompt-sensitivity and calibration.
- **Novelty:** *potentially novel* as the first open benchmark (G1); the likely
  headline is a negative/near-chance result, which is publishable if rigorous.
- **Revised hypothesis H1:** zero-shot general LVLMs perform no better than
  chance on csPCa and zone questions, but above chance on sequence/anatomy
  recognition questions.
- **Independent variables:** model; input format (single slice, key-slice set,
  multi-slice, 3D where supported); sequence(s) shown; prompt template.
- **Dependent variables:** accuracy/balanced accuracy for closed questions,
  AUROC where a score is extractable, answer rate (refusals/unparseable),
  unsupported-claim rate, ECE.
- **Baselines:** chance; majority class; text-only prior (question without image);
  supervised reference (nnU-Net-style PI-CAI baseline numbers).
- **Data:** PI-CAI public (patient-level test split); external: Prostate-MRI-US-Biopsy.
- **Models:** Qwen2.5-VL-7B / Qwen3-VL-8B, Gemma 3 4B, Gemma 4 E4B, InternVL3.5-8B.
- **Compute:** inference only; ≤ 20 GB VRAM; needs Ollama to release the GPU.
- **Methodological weaknesses:** slice selection biases results (choose by
  lesion mask → leakage of location; fixed central slices → may miss lesions);
  answer parsing; prompt sensitivity; small effect sizes.
- **Feasibility:** **high** — mostly data handling and careful evaluation.

## RQ2 — Do medical VLMs outperform general-purpose LVLMs on prostate MRI?

- **Already studied:** general benchmarks find large general models match or
  beat medical ones `[how-far-medvlm]`; nothing prostate-specific.
- **Unanswered:** controlled comparison with the *same backbone* (MedGemma 1.5
  4B vs Gemma 3 4B; MedGemma 2 E4B vs Gemma 4 E4B).
- **Novelty:** *potentially novel* for prostate MRI (G2).
- **Hypothesis H2:** medical fine-tuning improves anatomy/sequence questions
  but not csPCa detection.
- **IV:** medical vs general (paired backbones), model size; **DV:** as RQ1;
  paired differences with patient-level bootstrap CIs.
- **Models:** pairs above + Hulu-Med-7B, Lingshu-7B, LLaVA-Med (legacy).
- **Confounders:** different input pre-processing per model; quantisation;
  chat templates; MRI windowing. Mitigate with one shared pre-processing
  pipeline and per-model documented adapters.
- **Feasibility:** **high** (gated MedGemma requires licence acceptance).
- **Recommendation:** run RQ1 and RQ2 as **one study** ("Study 1").

## RQ3 — Does prostate-specific contrastive pretraining improve image–text retrieval over general medical CLIP?

- **Already studied:** EmbeddingProstate (authentic reports, institutional) —
  +27.4 % image-to-report R@10 over specialists (abstract ✔︎).
- **Problem with public data:** only B1 annotation-derived text is available.
  Retrieval against text generated from the same labels is close to label
  matching; high scores would not show report understanding (and must not be
  claimed to).
- **Revision:** keep B1 retrieval as (a) a **pipeline-validation** check and
  (b) a comparison of CLIP models on *label-derived descriptions*, reported
  with that caveat. Authentic-report retrieval becomes RQ3-B2, conditional on
  institutional data.
- **IV:** encoder (general CLIP, medical CLIP, ours), text template family;
  **DV:** R@1/5/10, MRR, median rank on patient-level test pools of fixed size;
  **confounders:** many patients share identical descriptions (ties) — use
  multi-positive retrieval or report per-description-class metrics.
- **Feasibility:** medium; **priority secondary**.

## RQ4 — Does combining T2W, ADC and DWI improve representation quality vs single sequences?

- **Already studied:** extensively for supervised detection; fusion methods
  (mmFormer); prostate gating benefits are backbone-dependent
  `[shu2026_migf_prostate]` (preprint).
- **Unanswered:** effect within language-supervised representation learning
  and on zero-shot/linear-probe transfer.
- **Novelty:** *incremental*. Best used as an **ablation in Study 2**.
- **IV:** {T2W, ADC, high-b DWI, T2W+ADC, all three}; fusion (early channel
  stack vs late per-sequence encoders); **DV:** linear-probe AUROC, retrieval;
  **confounders:** registration quality between sequences, DWI b-value
  heterogeneity `[li2024_uda_multisite]`, missing sequences.
- **Feasibility:** high (bpMRI available in PI-CAI). DCE excluded (not in PI-CAI).

## RQ5 — How well do models generalise across datasets and institutions?

- **Already studied:** thoroughly for supervised models (pooled external
  AUC 0.83 `[chung2026_meta]`; typical drops of 0.05–0.10 AUC; collapse under
  acquisition shift).
- **Unanswered:** for VLMs and language-pretrained encoders (G7).
- **Recommendation:** not a standalone RQ — make **external evaluation mandatory**
  in Studies 1 and 2: train/develop on PI-CAI; test on Prostate-MRI-US-Biopsy
  (and Prostate158 if access approved). Report per-centre results inside PI-CAI too.
- **Confounders:** label-definition differences (ISUP ≥ 2 vs Gleason ≥ 3+4 vs
  GGG ≥ 1), biopsy vs prostatectomy reference, pretraining leakage (Triad,
  ProFound, ProViCNet training sets), PI-CAI ⊃ PROSTATEx overlap.

## RQ6 — Can image–text contrastive pretraining improve downstream prostate cancer classification?

- **Already studied:** in prostate, only with institutional reports
  (EmbeddingProstate linear probes; Prost-LM). Report-guided weak supervision
  helps detection `[bosma_rgssl_2023]`. General evidence on language vs
  image-only pretraining is mixed (RAD-DINO, Santurkar, CXR-CLIP).
- **Unanswered (G5):** does **annotation-derived text (B1)** add anything over
  (a) image-only SSL and (b) supervised training with the same labels?
- **Novelty:** *potentially novel and genuinely open*; a null result is
  informative.
- **Revised hypothesis H6:** B1 contrastive pretraining improves label
  efficiency (performance with 5–25 % of labelled patients) over ImageNet/
  general initialisation, but does **not** beat an image-only SSL encoder or a
  supervised model given the same label information.
- **Critical design constraint — label leakage:** B1 text is generated from the
  same annotations as downstream labels. Pretraining must use a
  **patient-disjoint** pretraining pool, and/or text that **excludes** the
  downstream target (e.g. location/zone/size/PSA text when the target is csPCa).
  Both variants should be reported.
- **IV:** initialisation (random, ImageNet, general CLIP, medical CLIP,
  image-only SSL, B1-contrastive, supervised-pretrained); label fraction;
  text variant; frozen vs fine-tuned; 2D/2.5D/3D (G6, compute permitting).
- **DV:** patient-level AUROC, AUPRC, sensitivity/specificity at fixed operating
  points, ECE; external performance.
- **Data:** PI-CAI (patient-disjoint pretrain / train / val / test);
  external Prostate-MRI-US-Biopsy.
- **Compute:** 2D/2.5D with frozen or partially frozen towers — feasible locally.
- **Feasibility:** medium (more ML engineering; mentor-guided).

## RQ7 — Does domain-specific pretraining improve localisation/segmentation with spatial supervision?

- **Already studied:** heavily (SSL for segmentation; nnU-Net baselines are
  strong; lesion DSC is low and noisy).
- **Novelty:** low unless text-conditioned; text-conditioned localisation
  needs location-rich text (B2) or careful B1 sector text.
- **Recommendation:** **defer**. Optionally include a small evaluation of
  BiomedParse v2 text-prompted segmentation in Study 1 (zero-shot Dice/IoU on
  PI-CAI masks), clearly separated from image–text similarity.

## Recommended manuscript plan

- **Study 1 (Track A): RQ1 + RQ2 (+ RQ5 axis, + calibration/prompt sensitivity).**
  Open benchmark of general vs medical VLMs and CLIP models on public prostate
  MRI with structured ground truth.
- **Study 2 (Track B1): RQ6 (+ RQ4 ablation, + RQ5 axis, + RQ3 as pipeline check).**
  Does annotation-derived language supervision add value over image-only
  pretraining?
- **Conditional (Track B2/B3):** authentic-report RQ3/RQ6 only with an
  institutional partner.
- **Deferred:** RQ7.
