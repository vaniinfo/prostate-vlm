# Experimental design (proposal)

Status: proposal approved 2026-12-21 (see [RESEARCH_QUESTIONS.md](RESEARCH_QUESTIONS.md),
"Decisions of 2026-12-21"). **No model has been run.** Phase 2 implemented the
data foundations of §1; the Phase 2 notes below record where implementation
differs from, or constrains, this proposal.

## 1. Shared foundations (both studies)

### 1.1 Data and splits
- **Development set:** PI-CAI public (1,500 exams / 1,476 patients).
- **Splits:** patient-level, stratified by csPCa (ISUP ≥ 2) and centre; fixed
  seed; split files versioned with a content hash; every study uses the **same**
  splits. Suggested proportions: 60 % pretrain/train pool, 10 % validation,
  30 % test (Study 2 further divides the 60 % into a pretraining pool and a
  labelled downstream pool, patient-disjoint).
- **External test:** Prostate-MRI-US-Biopsy (837 patients with T2W + ADC +
  high-b DWI); csPCa harmonised as Gleason ≥ 3+4 on any core. Optional:
  Prostate158 (access request; re-label to ISUP ≥ 2 if possible).
- **Excluded:** PROSTATEx and its derivatives (contained in PI-CAI). Any model
  pretrained on a test dataset (e.g. Triad on Prostate-MRI-US-Biopsy) is flagged,
  and its external result reported as "not clean".
- **Leakage checks** (automated, Phase 2): no patient in two splits; no
  duplicate images across splits (content hash); one study per patient in test.
- *Phase 2 implementation:*
  - `picai_dev_v1` = 10 stratified patient folds (csPCa × centre, seed
    20261221). Folds 0–2 are test (444 patients), fold 3 is validation (148)
    and folds 4–9 are train (884).
  - `picai_folds10_v1` fixes the folds, so Study 2's pretraining and
    downstream pools are built from whole folds.
  - Patients with several exams in val/test are evaluated on their earliest
    exam (9 test and 3 val exams set aside).
  - Manifests are hash-checked. They contain patient IDs, so they are
    git-ignored.
- *Phase 2 note on the external label:* "any core, any session" was replaced
  by the **earliest biopsy session 0–180 days after the MRI**. Reasons:
  - one MRI links to up to 4 sessions, some years later;
  - see [EXTERNAL_DATASET_VERIFICATION.md](EXTERNAL_DATASET_VERIFICATION.md) §5.

  "Any session" is kept as the sensitivity analysis. The bp-complete subset is
  974 studies from 799 patients.

### 1.2 Labels (kept separate)
| Target | Definition | Unit |
|---|---|---|
| csPCa | ISUP ≥ 2 (PI-CAI convention; negatives include PI-RADS ≤ 2 without biopsy — noted as a limitation) | patient/exam |
| Lesion csPCa | PI-CAI lesion mask with ISUP ≥ 2 | lesion |
| Zone of lesion | PZ / TZ from mask overlap with zonal segmentation (derived — document method) | lesion |
| PI-RADS | Routine PI-RADS from marksheet — **descriptive only**, not an AI benchmark target (organiser warning) | lesion |
| Sequence identity | From file metadata | series |

### 1.3 Statistics
- Unit of analysis declared for every metric (patient, lesion, question).
- 95 % CIs by **patient-level bootstrap** (≥ 2,000 resamples).
- Paired model comparisons on identical patients: paired bootstrap of the
  difference (AUROC: also DeLong); McNemar for paired accuracy.
- Multiple comparisons: report all comparisons; Holm correction for the
  pre-registered primary contrasts.
- Calibration: ECE (15 bins) + reliability diagrams; temperature scaling fit on
  validation only.
- **Pre-registration:** primary endpoints written into `docs/EXPERIMENTS.md`
  before running the test set. Negative results retained.

### 1.4 Reporting
Every result file records: experiment ID, dataset version, split hash, model and
weights revision, prompt/template ID, seed, unit of analysis, n, metric, CI.

---

## 2. Study 1 — Benchmark of existing VLMs (RQ1, RQ2, RQ5 axis)

### 2.1 Task battery with structured ground truth
| Task | Question type | GT source | Metric |
|---|---|---|---|
| T1 Sequence identification | "Which MRI sequence is this?" (T2W/ADC/DWI) | metadata | accuracy |
| T2 Anatomy / plane | "Is the prostate gland visible?" / axial vs sagittal | metadata, gland presence | accuracy |
| T3 Lesion presence (exam) | "Is there a suspicious focal lesion?" | csPCa label | balanced acc., AUROC (from answer-token probability where available) |
| T4 Lesion zone | "Is the finding in PZ or TZ?" (only exams with a lesion) | mask + zones | balanced accuracy |
| T5 Laterality | left vs right (only lesion exams) | mask | accuracy (orientation verified) |
| T6 Text-conditioned localisation (optional) | BiomedParse v2 "prostate lesion"; Qwen2.5-VL bbox | lesion masks | Dice, IoU, detection rate |
| T7 Zero-shot CLIP classification | csPCa vs no csPCa prompts | csPCa | AUROC, ECE |

Unsupported-claim rate: proportion of free-text answers asserting findings that
cannot be established from the input (e.g. pathology grade from one slice),
scored by a rubric on a sample by two raters; an LLM judge may be a secondary
signal only.

### 2.2 Input conditions
- **2D:** one axial slice — *lesion-agnostic* selection (mid-gland slice from
  gland mask) for the main analysis; lesion-centred slice as a separate,
  explicitly optimistic analysis.
- **Multi-slice:** k evenly spaced gland slices (k = 8 default) per sequence.
- **3D:** native volume for models that support it (MedGemma 1.5, Hulu-Med, M3D).
- Sequence conditions: T2W, ADC, high-b DWI, all three.
- Shared intensity normalisation and orientation; document per-model adapters.

### 2.3 Models (pairs for RQ2)
MedGemma 1.5 4B ↔ Gemma 3 4B; MedGemma 2 E4B ↔ Gemma 4 E4B; plus Qwen2.5-VL-7B
or Qwen3-VL-8B, Hulu-Med-7B, Lingshu-7B; CLIP family: OpenAI CLIP, SigLIP 2,
BiomedCLIP, MedSigLIP-448, UniMed-CLIP.

### 2.4 Controls
- Chance and majority class; **text-only control** (question without image) to
  detect language priors; **shuffled-image control** (image from another patient).
- Prompt sensitivity: ≥ 5 paraphrases per question; report mean and spread.
- Answer parsing: constrained options; record refusals/unparseable as such
  (not silently dropped) and report answer rate.
- Supervised reference: published PI-CAI / nnU-Net numbers (exam AUROC ≈ 0.89
  on public data) — clearly labelled as literature values, not our runs —
  plus, if time allows, our own nnU-Net or ProViCNet run on the same split.

---

## 3. Study 2 — Does annotation-derived language supervision add value? (RQ6, RQ4, RQ3 check)

### 3.1 B1 text generation
- Templates produce **descriptions**, never called reports. Fields: sequence(s),
  gland volume, PSA/PSAD (binned), lesion count, per-lesion zone, laterality,
  level (base/mid/apex), size bin; optionally the PI-RADS/ISUP value.
- *Phase 2 finding:*
  - Per-lesion **zone, laterality and level are not annotated** in PI-CAI.
  - The only lesion masks are expert **csPCa** masks, so any mask-derived size
    or count statement reveals the label.
  - The implemented schema ([ANNOTATION_TEXT_SCHEMA.md](ANNOTATION_TEXT_SCHEMA.md))
    therefore makes B1-noTarget = lesion count + clinical covariates. Without
    those covariates it has only 4 distinct texts across 1,500 exams (corrected
    in Phase 3 from an earlier, leaky count of 7; see
    [ANNOTATION_TEXT_ANALYSIS.md](ANNOTATION_TEXT_ANALYSIS.md)).
  - Whether to add AI-derived or geometric, label-free concepts (gland and
    zonal volumes, lesion side from masks) is a **Phase 4 review decision**.
- **Text variants** (leakage control):
  - *B1-full:* includes the downstream target (e.g. ISUP) — upper bound / leakage demonstration only.
  - *B1-noTarget:* excludes csPCa/ISUP/PI-RADS (location, size, volume, PSA only).
  - *B1-shuffled:* text randomly re-paired — negative control.
- Paraphrase variation (several templates per field) to reduce exact repeats;
  repeated identical descriptions handled by (a) multi-positive / soft-target
  loss (MedCLIP-style) vs (b) plain InfoNCE — an ablation (G8).

### 3.2 Model
- Dual encoder: image tower (2D/2.5D ViT-B or ProViCNet backbone; 3D ProFound
  as compute permits), text tower (biomedical BERT, e.g. a PubMedBERT/CXR-BERT
  class model — to be verified in Phase 4), linear/MLP projection heads,
  L2-normalised embeddings, learnable temperature (init 0.07), symmetric InfoNCE.
- **Patient-aware batching:** at most one sample per patient per batch;
  slices/sequences of a patient aggregated, not treated as separate patients.
- Batch size and temperature are logged scientific variables; gradient
  accumulation does not add negatives (use a feature queue if needed).

### 3.3 Comparisons (same downstream protocol)

Mapping to the approved arms:
- E1 = supervised pretraining with the downstream labels;
- E2 = image-only SSL;
- E3 = supervised pretraining with the same labels as B1 text;
- E4 = B1 contrastive (noTarget main; full and shuffled as controls);
- E5 = authentic reports (future).

| Initialisation | Purpose |
|---|---|
| Random | floor |
| ImageNet / general CLIP (SigLIP 2) | general prior |
| Medical CLIP (BiomedCLIP, MedSigLIP) | medical language prior |
| **Image-only SSL** on the same pretraining pool (e.g. DINO/MAE-style or ProFound/ProViCNet features) | **is language needed?** |
| Supervised pretraining with the same labels as B1 text | **is text better than labels?** |
| B1-noTarget contrastive | main condition |
| B1-full contrastive | leakage upper bound |
| B1-shuffled contrastive | negative control |

Downstream: csPCa patient-level classification with label fractions
{5, 10, 25, 100 %} of the downstream pool; protocols **frozen linear probe** and
**fine-tuning**. Sequence ablation (RQ4): T2W / ADC / DWI / T2W+ADC / all;
early (channel) vs late (per-sequence encoder) fusion. Representation ablation
(G6): 2D slice vs 2.5D (k slices) vs 3D (frozen 3D encoder) where feasible.
Retrieval (RQ3 check): R@1/5/10, MRR, median rank on fixed-size patient pools,
reported per description class and with the label-matching caveat.

### 3.4 Primary endpoint (pre-register)
Patient-level test AUROC (PI-CAI test split) of the linear probe at 10 % labels:
B1-noTarget vs image-only SSL (paired bootstrap difference, 95 % CI).
Secondary: external AUROC (Prostate-MRI-US-Biopsy), ECE, retrieval.

---

## 4. Threats to validity

| Threat | Mitigation |
|---|---|
| Patient/slice leakage | patient-level splits + automated checks |
| Label leakage via B1 text | B1-noTarget, patient-disjoint pretraining pool, B1-shuffled control |
| Pretraining overlap of public encoders with test data | document per model; flag "not clean" |
| PI-CAI ⊃ PROSTATEx | exclude PROSTATEx |
| Label-definition mismatch across datasets | explicit harmonisation table; sensitivity analysis |
| Class imbalance (425/1,500 csPCa) | AUROC + AUPRC, balanced accuracy, stratified splits |
| Prompt sensitivity | paraphrase sets; report spread |
| Repeated descriptions → false negatives | multi-positive loss ablation |
| Slice selection bias | lesion-agnostic main analysis |
| Multiple testing | pre-registered primaries; Holm correction |
| Over-interpretation | no diagnostic claims; model confidence ≠ clinical certainty |
