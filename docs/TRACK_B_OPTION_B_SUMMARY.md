# Track B (Study 2): executive summary of Option B, "revise"

Status: proposal for review (2026-12-24). **Phase 4 training is not
authorised.** No model was trained for this summary or for the review it
summarises. The decision belongs to the project lead and the supervisor.

- **Detailed evidence:** [TRACK_B_FEASIBILITY_REVIEW.md](TRACK_B_FEASIBILITY_REVIEW.md)
  (cited below as "review §X").
- **Numbers.** Every number here is copied from the review and was re-checked
  against the aggregate JSON files named in each section (all under
  `outputs/reports/`, local only, not committed). Discrepancies are listed in §12.
- **Terminology.** The PI-CAI text is *annotation-derived clinical text*:
  short sentences a program (`src/prostate_vlm/data/text.py`, schema `b1-0.1`)
  builds from structured dataset fields. No radiologist wrote it.
- **Labels.** **Observed** = measured by a script on our data.
  **Conclusion** = follows from observed results. **Hypothesis** = not yet
  tested. **Estimate** = our own rough figure.
- **Privacy.** Aggregate counts only. No patient IDs, exam keys or per-patient
  rows.

**The question in one sentence.** Study 2 asks whether training an MRI image
model with text (CLIP-style image–text contrastive learning) gives a better
model for finding clinically significant prostate cancer (csPCa, ISUP grade
group ≥ 2) than training without text. The review found that the public text
we have is too thin to answer that question as originally planned. Option B
changes the question to one the data can answer.

---

## 1. Why the original annotation-derived CLIP approach is limited

All **observed**, from `track_b_radiology_text.json` unless noted (review §A–C).

| Problem | Evidence |
|---|---|
| **Label-free text has only 4 distinct sentences** across 1,500 PI-CAI exams | They differ only in "N lesion(s) listed on MRI" (N = 1/2/3/4 for 1,095/330/67/8 exams). A text-only classifier reaches test AUROC **0.554** (95% CI 0.508–0.608; n = 444, 126 positive), barely above chance (0.5). |
| **"Lesion listed" does not mean "suspicious lesion"** | Every exam (1,500/1,500) lists at least one lesion; 901 of 1,988 listed lesions (45.3%) are PI-RADS 1–2; 616/1,500 exams (41.1%) have no listed lesion of PI-RADS ≥ 3. |
| **Radiology-only text collapses to a few patterns** | 73 distinct texts; 49 if lesion order is ignored; 17 if only lesion count + highest PI-RADS are kept; 5 if only highest PI-RADS; **1** concept structure for all 1,500 (review §B.4). The texts differ only in numbers, never in words about image findings. |
| **PI-RADS acts as a label proxy** | Highest PI-RADS alone: test AUROC **0.870** (0.837–0.900), better than the whole radiology-only text (lookup 0.825, 0.785–0.864). The wording adds nothing beyond one number. |
| **The label partly depends on PI-RADS (leakage)** | 468 of 1,075 negatives (43.5%) were never biopsied; they are negative *because* the MRI read was PI-RADS ≤ 2 (425 PI-RADS 2, 43 PI-RADS 1). All 884 exams with PI-RADS ≥ 3 were biopsied. On biopsy-verified exams only, PI-RADS AUROC drops to **0.776** (0.725–0.823; n = 304, 126 positive). |
| **Pathology-derived text is the answer written as words** | `full` text lookup AUROC **0.953** (0.936–0.968), from `annotation_text_analysis.json`. Expert lesion masks exist for 425/425 positives and 0/1,075 negatives, so any lesion-mask statement reveals the label. |
| **Standard CLIP loss fights itself** | Two random exams share the same label-free text with probability **0.583**. In a batch of 32, ≈ 18 of the 31 "negatives" are actually the same sentence (review §A.3, arithmetic on observed frequencies). |
| **Small n for contrastive learning** | The development pool is 1,031 patients / 1,046 exams (`docs/EVALUATION_PROTOCOL.md`). Published prostate language-supervision work used 7,756–10,681 institutional exams (review §F, author-reported). |
| **Does not transfer** | 0 of the 68 external (UCLA) radiology-only texts is identical to any PI-CAI text; "1 lesion(s) listed" has csPCa rate 0.248 in PI-CAI but 0.486 externally. |

**Conclusion.** The label-free text is effectively a 4-class label (lesion
count 1–4). A CLIP model trained on it can learn at most "how many table rows
this exam has". A supervised head on the same 4 classes learns the same thing
more directly.

## 2. What Option B proposes

From review §8 (Option B column and "Conditions attached to B").

1. **Main representation track = image-only (arm E2).** Self-supervised
   learning (SSL) on the development pool, plus frozen prostate encoders
   (ProViCNet; ProFound only with overlap caveats), evaluated with a linear
   probe and with 5 / 10 / 25 / 100% of labels.
2. **One small, pre-registered matched-information text comparison.**
   Structured-label supervision (E3) vs multi-positive or supervised-contrastive
   (SupCon) text supervision (E4), on the *same* label-free concepts (lesion
   count + AI gland/zonal volume bins), with a **tabular-feature control** and
   a **shuffled-text control**.
3. **Radiology-only (PI-RADS) text only as a labelled "radiologist-read
   supervision" arm**, if at all; never as a label-free condition.
4. **Plain InfoNCE only as a documented negative control.**
5. **Biopsy-verified sensitivity analysis** for every Study 2 result.
6. **Defer all claims about clinical-language supervision** until authentic
   MRI reports written by radiologists are available (future arm E5, review §F).

## 3. Revised research hypothesis (falsifiable)

**Hypothesis H6-B (to be tested; not observed).** When the same information
(listed-lesion count and AI-derived gland/zonal volume bins) is given to the
same image encoder, on the same patients, with the same compute and seeds:

> Delivering that information as annotation-derived clinical text (E4,
> multi-positive or SupCon) does **not** improve downstream csPCa
> discrimination over delivering it as structured labels (E3) or numeric
> targets. Expected: E3 ≈ E4 ≈ tabular (review §8, §9).

- **Primary measure:** development-only 5-fold CV (protocol v2), pooled
  out-of-fold AUROC of a frozen linear probe, averaged over ≥ 3 seeds; the
  same measure at 5 / 10 / 25 / 100% labels.
- **What would falsify it:** E4 exceeds E3 by more than a pre-registered
  margin, with the paired-difference CI excluding 0, consistently across seeds,
  **and** also on the biopsy-verified subset, **and** E4-shuffled does not show
  the same gain. The margin is **not yet set** (decision D3 in §11).
- **What would support it:** the E4 − E3 difference stays within the margin.
- **Secondary hypothesis (review §9):** own SSL on about 1,000 exams will help
  less than literature-scale SSL. Untested.

## 4. Available supervision signals

PI-CAI public, 1,500 exams (425 csPCa, 1,075 negative; 3 centres: RUMC 800,
PCNN 350, ZGT 350). Sources: `track_b_radiology_text.json`,
`annotation_text_analysis.json`, review §1, §B.6, §D.

| Signal | Count / coverage | Provenance | Usable for Option B? |
|---|---|---|---|
| csPCa label, **histopathology** | 1,032 exams, 425 csPCa (MRBx 580, SysBx 217, SysBx+MRBx 210, prostatectomy 25) | pathology; mostly MRI-targeted biopsy | Downstream target only |
| csPCa label, **MRI-negative without histopathology** | 468 exams, 0 csPCa, all PI-RADS ≤ 2 | radiologist read, no tissue, no follow-up | Downstream target only, always with the biopsy-verified sensitivity analysis |
| ISUP grade, biopsy type | per exam | pathology | **No** (outcome) |
| PI-RADS (highest; per lesion) | 1,500/1,500 exams; 1,988 listed lesions (PI-RADS 1/2/3/4/5: 150/751/246/438/403) | radiologist, routine (PI-RADS v1/v2/v2.1 mixed) | Only as a labelled "radiologist-read" arm |
| Listed-lesion count | 1–4 per exam (1,095/330/67/8) | radiologist (clinical table) | **Yes** (label-free, weak) |
| Expert csPCa lesion masks | 425/425 positives, 0/1,075 negatives | expert annotation | **No** (presence = label) |
| AI gland masks (Bosma22b, Guerbet23) and zonal masks (HeviAI23, Yuan23) | 4 models × 1,500 exams; AI gland volume median 50.9 (IQR 36.3–73.3) mL | AI models (training-data overlap not checked) | **Yes** (label-free, image-derived) |
| Marksheet prostate volume | 1,473 exams; median 57 (40–80) mL | unknown method (hypothesis: ellipsoid formula) | Not as an image-derived concept; differs from AI volume by > 20% in ~40% of exams |
| PSA / PSA density | missing in 40 / 451 exams | clinical | Not image-derived; tabular covariate only, if approved |
| Whole-gland ADC | computable from AI mask × ADC map | derived | Technically yes; weak (see §7) |
| External (UCLA): labels | 952 histopathology, 85 unknown; no MRI-only negatives | pathology | External evaluation only, after lock |
| External: UCLA target scores | 1,312 targets (UCLA scale, not PI-RADS) | radiologist | Not for training |

## 5. Proposed experimental controls

| Control | Purpose |
|---|---|
| **E1** csPCa-only supervised CNN | Supervised reference. Protocol-v2 CV is complete: HBV selected, development CV AUROC 0.727 ± 0.009; see `EXPERIMENT_REGISTRY.md` |
| **E2** image-only SSL / frozen encoders | Is text needed at all? |
| **E3** structured-label heads | Same information without language |
| **Tabular-feature control**: the same numbers fed to a small MLP | Shows how much the concepts predict with no image learning |
| **E4-shuffled**: text re-paired at random | Negative control; any "gain" here is an artefact |
| **Plain InfoNCE** | Documented negative control for the false-negative problem (§1) |
| **AI gland volume alone** | Pre-declared comparator; test AUROC 0.688 (0.638–0.743) (`docs/VLM_BENCHMARK_RESULTS.md`, `reference_analyses_clip-bench-v1.json`) |
| **Highest PI-RADS** | Context reference only; not image-only |
| **Chance level** for every retrieval metric | Label-free chance recall@1 ≈ 0.58 |
| **Bijection check in code** | Each canonical text maps to exactly one concept-value vector and back, so text and label arms hold identical information (review §C) |
| **Held fixed** | Same patients, encoder, initialisation, augmentations, epochs, batch size, compute budget, ≥ 3 seeds, downstream protocol |

## 6. Label-leakage routes and how each is blocked

| # | Route | Evidence (observed) | Block |
|---|---|---|---|
| 1 | Pathology statements (ISUP, csPCa, biopsy type) in text | `full` lookup AUROC 0.953 | Never used as training text for a csPCa-evaluated model; upper bound only |
| 2 | PI-RADS in text | AUROC 0.870 | Excluded from label-free arms; separate, labelled "radiologist-read" arm only |
| 3 | Reference standard defined by PI-RADS for 468 negatives | 0.870 → 0.776 on biopsy-verified | Biopsy-verified sensitivity analysis for **every** arm (affects image-only arms too) |
| 4 | Lesion-mask-derived descriptors (volume, location, lesion ADC, morphology) | masks exist for 425/425 positives, 0/1,075 negatives | Never generated; slices chosen with AI gland masks only |
| 5 | AI lesion-detector outputs (e.g. Bosma22a) | a model's prediction of the label | Excluded |
| 6 | Histopathology-only lesions leaving gaps in lesion numbering | 43 such exams (csPCa rate 0.628); 0 visible gaps | Path closed in current data; keep the check in the test suite |
| 7 | "Not available" statements (missingness can encode centre or workflow) | PSA density missing in 451 exams | Not in label-free concept set; disclose and control if any numeric field is added |
| 8 | Same patients in pretraining and evaluation | — | Patient-disjoint pools; development-only 5-fold CV (protocol v2) |
| 9 | Pretrained encoder saw our data | ProFound: PI-CAI in pretraining; Triad: PI-CAI and UCLA | Results labelled by overlap; Triad excluded; ProFound not "held-out" on PI-CAI |
| 10 | Re-using the already-observed research test cohort for choices | test observed at E1 | Selection on development data only; decision written to the registry before any test use; test used once |
| 11 | External acquisition differences correlated with label | external T2W-only texts: csPCa rate 0.833 (20 exams) | External data never used for training or selection; locked before evaluation |

## 7. Quantitative MRI-derived text: feasibility

Observed values from `track_b_radiology_text.json` → `quantitative_feasibility`
(review §D). Nothing was implemented.

- **Gland volume: technically derivable and reliable.** The four AI masks
  agree with each other closely (Spearman 0.990–0.999; median absolute
  difference 0.8–4.9%; 0.0–1.1% of exams differ by > 20%). Label-free and
  available at inference. Association with csPCa on the research train cohort
  (n = 895): smaller gland AUROC 0.649 (0.612–0.687). Caveat: it disagrees
  with the marksheet volume (Spearman 0.894–0.906; 36.3–39.9% of exams
  differ by > 20%), so "gland volume" must name its source.
- **Zonal volumes: probably derivable in PI-CAI** (two AI zonal models; zone-level
  agreement not yet measured). **Not available externally** without running a
  zonal model on UCLA data.
- **Whole-gland ADC: derivable but weak.**
  - *Centre effect (observed, research train cohort):* median whole-gland ADC
    is 1,398 (RUMC, n = 478), 1,410 (ZGT, n = 210) but **1,772 (PCNN, n = 207)**
    × 10⁻⁶ mm²/s; external 1,508 (n = 990). Cause not established. Writing ADC
    into text would write the scanner/centre into the text.
  - *Whole gland is not lesion:* lower whole-gland ADC AUROC 0.557
    (0.511–0.600), near chance. Lesion ADC is the clinically relevant value,
    but needs a lesion region, which exists only for positives (leak).
  - PI-RADS v2.1 scores diffusion visually and sets no formal ADC cut-off
    (Turkbey et al., Eur Urol 2019; **not yet added to `REFERENCES.md`**).
- **Not derivable without leakage:** lesion volume, location, lesion ADC,
  relative ADC, morphology.
- **Conclusion.** The only label-free quantities are a handful of whole-gland
  numbers. Writing them as sentences adds no information; CLIP tokenizers also
  handle numbers poorly. Any benefit of "quantitative text" can be attributed
  to language only against the tabular control (§8).

## 8. Language vs equivalent structured and numeric supervision

All arms use the **same information** (listed-lesion count + AI gland/zonal
volume bins), the same patients, encoder, compute and seeds. Only the *form*
of the supervision changes. All outcome rows are **hypothetical** decision
rules, not results.

| Arm | Information delivered as | What the image encoder is trained to do | Result that would show language adds value | Result that would show it does not |
|---|---|---|---|---|
| **E4 multi-positive / SupCon** | **Text** (canonical sentences; identical texts treated as positives) | Match images to sentence embeddings | E4 > E3 and > E3-numeric beyond the margin, across seeds, also biopsy-verified, and E4-shuffled shows no gain | E4 within the margin of E3 / numeric, or below |
| **E3 categorical** | **Categorical labels** (lesion count class; volume bin) | One classification head per concept | — (comparator) | — |
| **E3-numeric** (proposed variant) | **Numeric targets** (count; volume in mL) | Regression heads | — (comparator) | — |
| **Tabular-feature control** | **Numbers as model input**, no image pretraining | Small MLP on the numbers | If tabular ≥ E4, any E4 gain is explained by the numbers themselves | — |
| **E4-shuffled** | Text randomly re-paired | — | Must show **no** gain; otherwise the pipeline is leaking or broken | A gain here invalidates the comparison |
| **Plain InfoNCE** | Text, identical texts treated as negatives | — | — | Expected worst (≈ 18 false negatives per anchor at batch 32) |
| **E2 image-only SSL** | No labels or text | Self-supervision | If E4 > E2 *and* E4 > E3, the text form helps beyond images and beyond labels | If E2 ≥ E4, text is not needed |

**Even a positive E4 > E3 result** would show that the contrastive loss or
the text-encoder prior helps optimisation. It would **not** show that language
adds clinical knowledge, because the text contains no information beyond the
labels (review §C).

## 9. Expected research contribution

- **A clean, publishable methods answer** to RQ6 / gap G5 in
  `docs/RESEARCH_QUESTIONS.md`: does language *form* add anything over matched
  structured supervision, with public data?
- **A well-controlled negative result is informative.** If E3 ≈ E4 ≈ tabular,
  the study shows, with controls that make the null interpretable, that
  annotation-derived clinical text in PI-CAI cannot stand in for authentic
  radiology reports. This warns others against reading CLIP-style gains on
  template text as "language understanding". The finding is limited to
  annotation-derived text under these conditions.
- **A documented leakage audit** (PI-RADS circularity, mask-presence leakage,
  test reuse) that applies to any PI-CAI study, not only Track B.
- **A sound image-only representation baseline** (E2), needed in every option.
- **Context (observed, `docs/VLM_BENCHMARK_RESULTS.md`):** frozen 2D CLIP
  probes reach test AUROC 0.64–0.71 and v1 CNNs 0.685–0.725, similar to AI
  gland volume alone (0.688). Any Study 2 result must beat that simple
  baseline to be meaningful.

## 10. Required data and computational resources (estimates)

**Hardware:** one shared NVIDIA RTX 3090, 24 GiB (`docs/COMPUTE_FEASIBILITY.md`),
local only. No cloud upload of imaging.

| Item | Figure | Type |
|---|---|---|
| E1-sized supervised run | 270–538 s, 1.01–1.16 GB peak GPU per run | **Observed** (`e1_summary.json`) |
| One configuration, 5 folds × 3 seeds | ≈ 1–2.5 GPU-hours | **Estimate** (review §8) |
| Matched-information set (E3, E3-numeric, E4 multi-positive, E4-SupCon, E4-shuffled, InfoNCE ≈ 6 configs) | ≈ 6–15 GPU-hours, plus label-fraction probes (CPU-light) | **Estimate** (ours: 6 × the line above) |
| Own SSL on the development pool | several GPU-hours to about a day | **Estimate** (review §8) |
| Frozen-encoder feature extraction | ≈ 1 GPU-hour once approved | **Estimate** (review §8) |
| GPU memory | E1-sized runs ≤ 1.2 GB; SSL and frozen encoders larger, not measured | Observed / unknown |

**Data on hand:** PI-CAI bpMRI (1,500 exams), clinical table, label provenance,
4 AI gland/zonal masks, expert masks (positives only); external UCLA cohort
(1,037 records; locked for evaluation only).

**Missing:** authentic radiology reports (needs an institutional partner,
ethics and a data-use agreement); a label-free lesion region; external zonal
masks; zone-level AI agreement check; approval and licence clarity for
ProViCNet/ProFound weights; PI-RADS v2.1 and relative-ADC literature in
`REFERENCES.md`.

## 11. Decisions needed before Phase 4

Phase 4 training is **not authorised**. These decisions are for review.

| # | Decision | Options / recommendation |
|---|---|---|
| D1 | Choose Option A, B or C | Review recommends **B**; C is a reasonable fallback if team capacity is limited |
| D2 | Pre-register the E3-vs-E4 contrast, tabular and shuffled controls in `docs/EVALUATION_PROTOCOL.md` before any run | Required condition of B |
| D3 | Set the equivalence / superiority margin and primary metric for H6-B | Not yet set; must be fixed before any run |
| D4 | Approve the label-free concept set (lesion count + AI gland/zonal volume bins), bin edges from development data | ANNOTATION_TEXT_ANALYSIS §7 treats adding image-derived concepts as a separate decision |
| D5 | Reword "N lesion(s) listed on MRI" as "N MRI findings listed (any score)", or treat it as dataset-specific | Open item (`ANNOTATION_TEXT_ANALYSIS.md` §4) |
| D6 | Include or drop the "radiologist-read" PI-RADS arm | If kept, always labelled as not label-free and not image-only |
| D7 | Approve downloading/running ProViCNet (remote `torch.hub` code, pickled weights) and ProFound (no weight licence stated) | Security and licence blockers (`PRETRAINED_ENCODER_VERIFICATION.md` §6) |
| D8 | Approve own SSL compute budget | Several GPU-hours to a day (estimate), scheduled around the CNN queue |
| D9 | Wording rule: no Study 2 result described as "report" or "language understanding" evidence | Required condition of B |
| D10 | Pursue an institutional partner for authentic reports (E5) | Not a dependency for B |

## 12. Discrepancies found while checking numbers

None change any conclusion.

1. **PI-RADS AUROC CIs differ slightly between two scripts.** Review and
   `track_b_radiology_text.json`: 0.870 (0.837–0.900); biopsy-verified 0.776
   (0.725–0.823). `docs/VLM_BENCHMARK_RESULTS.md` and
   `reference_analyses_clip-bench-v1.json`: 0.870 (0.838–0.900); 0.776
   (0.724–0.822). Same point estimates; different bootstrap draws.
2. **Review §E is out of date:** it says `PRETRAINED_ENCODER_VERIFICATION.md`
   is "not yet committed"; it is now committed (commit `9e46356`).
3. **JSON key naming:** the ADC-by-centre block is named
   `picai_dev_adc_gland_median_by_centre`, but its counts (478 + 210 + 207 =
   895) are the research **train** cohort, as the review correctly states.
4. **Two gland-volume AUROCs refer to different cohorts:** 0.649 (research
   train, n = 895, review §D) and 0.688 (research test, n = 444,
   `VLM_BENCHMARK_RESULTS.md`). Not a conflict, but quote the cohort with the
   number.
5. Already documented in review §10: `ANNOTATION_TEXT_ANALYSIS.md` uses 1,000
   bootstrap resamples (label-free CI 0.510–0.609; radiology-only 0.784–0.866)
   vs 2,000 in the review.

## 13. Limitations of Option B (added 2026-12-24)

1. **The text holds no information beyond the labels.**
   - The annotation-derived text is generated from structured fields. A
     positive E4 > E3 result would therefore show an optimization or
     loss-function effect. It would not show language understanding.
   - Claims about clinical language need authentic radiology reports (E5).
2. **Weak concepts.** The label-free concepts (listed-lesion count, AI
   gland/zonal volume bins) are only weakly related to csPCa.
   - Gland volume alone reaches a development AUROC of 0.647.
   - Lesion count has only 4 values.
   - So all arms may end up near the same level, and E3 ≈ E4 may simply
     reflect a weak signal, not proof of equivalence. The pre-registered
     margin (D3) and a power estimate must be set before any run.
3. **Small data for self-supervision.** About 1,000 development exams is
   small for self-supervised or contrastive pretraining, so effects seen at
   literature scale may not appear here.
4. **Reference standard.** About 44% of negatives are MRI-negative and not
   biopsied (`REFERENCE_STANDARD.md`). Every arm needs the biopsy-verified
   sensitivity analysis.
5. **Already-observed test set.** The research test set has been observed.
   All Track B selection must use development CV only, and any test use
   adds to the logged count of looks.
6. **Pretrained encoders blocked.**
   - ProViCNet's training-data provenance is unresolved
     (`PROVICNET_PROVENANCE_EVIDENCE.md`).
   - ProFound is deferred.
   - The E2 frozen-encoder arm may therefore have to rely on own SSL only.
7. **Generalizability.** The results would be specific to PI-CAI and this
   text schema. Whether they hold on external data is unknown until a locked
   external evaluation is approved.

