# Literature review

Status: Phase 1, 2026-12-21. Structured, **targeted** review (not a formal
systematic review). Searches covered PubMed, arXiv, publisher pages,
proceedings (MICCAI, CVPR, ICCV, NeurIPS, ACL/EMNLP), GitHub and Hugging Face;
search logs are stored in [`evidence/literature.json`](evidence/literature.json)
(`search_logs`). 89 unique publications are listed in
[REFERENCES.md](REFERENCES.md); per-paper fields (objective, architecture, data,
patients, sequences, 2D/2.5D/3D, tasks, performance, external validation, code,
weights, license, limitations, relevance) are in the evidence JSON/CSV.

Citations below use evidence IDs, e.g. `[saha2024_picai]`.

**How to read the numbers.** Every metric is **author-reported** unless marked
✔︎ (re-checked by the lead session against the primary record). Units of
analysis are stated (exam/patient vs lesion). "Inference" marks our own
reasoning. Preprints are labelled.

---

## 1. Prostate MRI vision–language models

The field is **very recent and sparse**; all three relevant systems appeared in
2026 and none is publicly usable.

- **EmbeddingProstate** `[embeddingprostate_2026]` (arXiv, Nov 2026, preprint) ✔︎ —
  closest prior art to Track B. Three specialists (2.5D csPCa classifier,
  segmentation model, CLIP-style image–report model with a CXR-BERT text
  encoder) are distilled into one 3D Swin-T encoder. Trained on 10,681
  examinations with reports from three hospitals plus PI-CAI and PROMIS.
  Author-reported image-to-report R@10 ≈ 0.40 (Table 1c); csPCa AUROC
  0.830–0.859 across PI-CAI, PROMIS and an external site (Table 1a); abstract
  claims +18.4 % linear-probe csPCa AUROC over the best public encoder.
  Code/weights promised
  "upon acceptance" ✔︎.
- **Prost-LM** `[prost_lm_2026]` (npj Digital Medicine 2026, peer-reviewed) ✔︎ —
  CLIP-style global–local image–text pretraining on institutional MRI–report
  pairs, then a cross-attention bridge to Qwen-7B-VL; inputs include MRI, PSA
  and free-text clinical reports. Abstract ✔︎: 3,940 patients; internal AUC 0.954
  for PCa vs benign vs 0.868 for MRI-only. External tests include PI-CAI and
  Prostate158 (AUC ≈ 0.83, author-reported). Caveats: patient counts are
  inconsistent within the paper (3,940 / 4,785 / 2,213), report text is a model
  **input** (so part of the diagnostic signal may come from the radiologist's
  text rather than the image — inference), no data/code availability found.
- **A4-MR** `[a4mr_2026]` (arXiv, Oct 2026, preprint) ✔︎ — general 3D MRI VLM
  (~50k studies, ~half with reports). Prostate report-generation test (Table 8,
  60 balanced studies): PI-RADS ≥ 4 balanced accuracy 60.0 ± 5.7 with a trained
  projection — the authors call it a "weak signal". Zero-shot generalist
  baselines were at or below chance (Qwen2.5-VL-3B 50.0, Qwen2.5-VL-32B 48.8,
  MedGemma-1.5-4B 43.8) with many unanswered studies.
- **Generalist MLLMs on prostate images:** a QIMS 2026 study `[wang_qims_2026]`
  found that providing the image did not improve LLM correctness (OR 0.89,
  p = 0.52) for PI-RADS 3–4 risk stratification (abstract).

**Not released / unverified:** OmniMRI `[omnimri_2025]` (unverified), Mr3D-VL,
Decipher-MR `[decipher_mr_2026]` (weights withheld).

## 2. Prostate-specific contrastive learning

- Image–report contrastive learning on prostate MRI: only EmbeddingProstate's
  specialist and Prost-LM's pretraining stage (both institutional, unreleased).
- Image-only contrastive: **ProViCNet** `[provicnet_2026]` (npj Digit Med 2026)
  ✔︎ — patch-level contrastive learning with pseudo-labels on 4,401 patients
  (*Corrected 2026-12-21: 4,401 is the total over six cohorts including external
  tests; the network was trained on 1,404 Stanford patients, 80:20 train/val.
  Published title: "Enhancing foundation model transfer for prostate cancer
  detection with patch-level contrastive learning", npj Digit Med 9:693; see
  [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)*);
  AUROC 0.875–0.966 across cohorts and reader-study AUROC 0.907 vs radiologists
  0.805 (abstract). Weights public, MIT ✔︎.
- Report text as **weak supervision** (not contrastive): Bosma et al.
  `[bosma_rgssl_2023]` — report-guided pseudo-labels on 7,756 exams / 6,380
  patients; with 100 annotated exams, exam-level AUC 0.86 vs 0.78 supervised;
  matched 3,050-exam supervised performance with 169 annotated exams (14× fewer).
  This is the most directly relevant prostate precedent for "language adds
  value" and is a mandatory comparator for any report-based claim.

## 3. Prostate MRI foundation models

| Model | Type | Data | Release |
|---|---|---|---|
| ProFound `[profound_2026]` (preprint) | 3D SSL | ~5,000 patients (*2026-12-21: incl. PI-CAI public 1,500 — CONFIRMED overlap; TCIA 863 unnamed — UCLA overlap UNKNOWN*) | Apache-2.0, weights (*Corrected 2026-12-21: Apache-2.0 is code only; weights licence not stated; see [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)*) |
| ProViCNet `[provicnet_2026]` | 2D patch contrastive + supervised | 4,401 patients (*Corrected 2026-12-21: total incl. external tests; trained on 1,404 Stanford patients (80:20); 3 consecutive slices as input; see [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)*) | MIT, HF ✔︎ |
| Triad (Med Image Anal 2026; models audit) | 3D MRI SSL, 3 organs incl. prostate | pretrained on most public prostate sets (*Added 2026-12-21: incl. PI-CAI 1,476 and Prostate-MRI-US-Biopsy 837 subjects — overlap CONFIRMED; see [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)*) | MIT |
| EmbeddingProstate | 3D distilled multi-task | 10,681 exams | not released |

Methodological notes: transfer gains correlate with pretraining–task
alignment `[transfer_limits_2026]`; LoRA continual pretraining improved 3 of 6
tasks `[continual_pretrain_vit_2026]`.

## 4. General medical VLMs with verified MRI capability

See [MODEL_COMPARISON.md](MODEL_COMPARISON.md). Key facts: MedGemma 1.5 4B ✔︎
documents MRI training (head/abdomen/knee) and 3D input; MedSigLIP documents
MRI slices; Hulu-Med and Lingshu list MRI; **none documents prostate MRI**.
Large general VLMs match or beat medical VLMs on several benchmarks
`[how-far-medvlm]`; RadImageNet-VQA shows VLMs remain weak at fine-grained
CT/MRI pathology identification even after fine-tuning `[radimagenet-vqa]`.

## 5. Medical image–text contrastive learning (methods)

Lessons that transfer to small prostate datasets (all CXR/CT unless noted):

1. **Objective:** ConVIRT `[zhang2022_convirt]` — paired image–text pretraining
   matched ImageNet initialisation with 10 % of labels.
2. **False negatives from repeated/near-identical reports** (very common for
   negative prostate MRI): MedCLIP's semantic soft targets `[wang2022_medclip]`
   (20k pairs beat ~200k-pair SOTA, abstract); MGCA prototypes `[wang2022_mgca]`;
   dynamic soft labels + negation-aware negatives `[ko2025_clip_clinic]`;
   similarity-enhanced targets for head MRI `[liu2025_selip]` (preprint).
3. **Structure the text first:** KAD `[zhang2023_kad]` and MedKLIP
   `[wu2023_medklip]` extract entities before alignment.
4. **Split reports into sections/findings:** Merlin `[blankemeier2026_merlin]`
   lost 7.9 F1 points without report splitting (full text).
5. **Templated label text** helps classification but costs retrieval
   `[you2023_cxrclip]` — directly relevant to Track B1.
6. **Domain text encoders** matter `[boecking2022_biovil]`; temporal
   references to prior exams need handling `[bannur2023_biovilt]`.
7. **Standardised benchmarking:** with identical protocols, older methods can
   beat newer ones `[zhou2024_benchx]`.

## 6. Volumetric / 3D medical VLMs

- CT-CLIP / CT-RATE `[hamamci2026_ctclip]` (Nat Biomed Eng 2026): 3D CT–report
  CLIP, 21,304 patients / 25,692 scans.
- Merlin `[blankemeier2026_merlin]` (Nature 2026, full text): zero-shot findings
  F1 0.741 internal / 0.647 external; 2D VLMs had 54.7 % lower F1 — the strongest
  evidence that 3D beats 2D for volumetric report alignment (CT, inference for MRI).
- M3D `[bai2024_m3d]`, RadFM `[wu2025_radfm]`: generative 3D baselines.
- HLIP `[zhao2026_hlip]` (TMLR 2026): study-level multi-series encoding — a
  template for T2W/DWI/ADC as series of one study.
- Decipher-MR `[yang2026_deciphermr]`, A4-MR: MRI-native, unreleased.
- MR-RATE `[forithmus2026_mrrate]`: public multi-sequence **brain** MRI–report
  dataset (repo/HF; paper pending, counts unverified).

**Gap:** no prostate study compares 2D vs 2.5D vs 3D VLMs.

## 7. Multisequence MRI representation learning

- Missing-modality-robust fusion: mmFormer `[zhang2022_mmformer]` (brain).
- Prostate: modality gating benefits are backbone-dependent and external
  specificity can collapse `[shu2026_migf_prostate]` (preprint, PI-CAI +
  Prostate158).
- Cross-sequence pretext tasks: BrainMVP `[rui2025_brainmvp]` (**unverified**).
- Statement-verification pretraining with counterfactual laterality/location
  `[yun2026_stavlmr]` (brain, preprint) — a useful probe of true grounding.

## 8. Prostate MRI self-supervised learning

- de Almeida et al. `[dealmeida2025_ssl_prostate]`: 2D encoder + slice MIL,
  6,798 studies SSL; bpMRI PCa AUC 0.82 vs 0.75 fully supervised (p = 0.017).
- CSwin + SSL `[li2025_cswin]`: PI-CAI 5-fold AUC 0.888, AP 0.545; Prostate158
  external AUC 0.79.
- Facuse et al. `[facuse2026_ssl_strategies]`: transfer depends on source–target
  similarity. SSPT-bpMRI `[sspt_bpmri_2023]`.

## 9. Conventional supervised detection/segmentation (baselines)

- **PI-CAI** `[saha2024_picai]` ✔︎ (Lancet Oncol 2024): AI trained on 9,207
  cases; exam-level AUROC 0.91 (95 % CI 0.87–0.94) vs 0.86 for 62 radiologists
  on 400 exams; vs routine multidisciplinary readings on 1,000 exams,
  non-inferiority **not** confirmed.
- **Evaluation convention** `[picai_eval_baseline]`: ranking score =
  (AUROC + AP)/2; AUROC exam-level, AP/FROC lesion-level.
- **Public-data scale:** nnU-Net-style model on 1,500 PI-CAI cases ≈ 0.89
  patient-level AUROC, 0.886 on an in-house external set
  `[karagoz2023_nnunet_multicenter]`.
- **Data needs:** "substantially more than 2000 training cases" for expert-level
  performance `[hosseinzadeh2022_datasize]` ✔︎.
- Others: Saha 2021 `[saha2021_media]`, FocalNet `[cao2019_focalnet]`, SPCNet
  `[seetharaman2021_spcnet]`, NIH cascaded `[mehralivand2022_cascaded]`,
  nnU-Net `[isensee2021_nnunet]`, nnDetection `[baumgartner2021_nndetection]`.

## 10. Lesion localisation and segmentation

Gland segmentation is mature (mean DSC 0.90 whole gland, 0.79 PZ;
systematic review `[fassia2024_seg_sr]`); lesion segmentation is not (Prostate158
PCa DSC 0.45 vs inter-rater 0.60 `[adams2022_prostate158]`; lesion DSC 0.36–0.49
externally `[netzer2023_transferability]`). Text-prompted prostate
segmentation exists only in BiomedParse v2 (model audit).

## 11. Zero-shot classification and retrieval evaluation

CheXzero's positive-vs-negative prompt protocol `[tiu2022_chexzero]`; prompt
style changes zero-shot AUC substantially `[prompt-sensitivity-medvlp]`;
calibration (ECE) should accompany AUROC `[sharifdeen2026_mvcbench]`;
retrieval reported as R@K on balanced candidate pools (GLoRIA 5×200 protocol
`[huang2021_gloria]`). EmbeddingProstate provides the only prostate retrieval
reference numbers (institutional).

## 12. External validation and generalisation

- Pooled external patient-level AUC 0.83 (95 % CI 0.80–0.86), meta-analysis
  `[chung2026_meta]`.
- Typical drops: 0.89 → 0.79 to Prostate158 `[li2025_cswin]`; exam AUROC 0.87 →
  0.80 across institutions `[netzer2023_transferability]`; lesion detection 79 %
  → 61 % on external scans of the same patients `[yilmaz2024_external_inhouse]`;
  unfavourable acquisition settings drop AUC to ≈ 0.49–0.50, recovered to
  0.76–0.77 with domain adaptation `[li2024_uda_multisite]`.
- Shared open-source model externally: csPCa AUC 0.78 `[johnson2026_opensource_ext]`.

## 13. Hallucination, prompt sensitivity and calibration

ProbMed: large models worse than random on adversarial diagnostic probes
`[probmed]`; CARES trustworthiness benchmark `[xia2024_cares]`; Med-HallMark
`[chen2024_medhallmark]`; MedHEval `[medheval]`; LLMs hallucinate non-existent
PI-RADS categories `[lee_bjr_2025]`; medical MLLM miscalibration
`[calib-medvqa]`.

## 14. Image-only vs language-supervised pretraining

- RAD-DINO `[perezgarcia2025_raddino]` (Nat Mach Intell 2025): image-only
  encoders match or beat language-supervised ones (CXR).
- Santurkar et al. `[santurkar2023_caption]` (ICLR 2023): captions help only with
  large data and descriptive, low-variability text; can hurt at small scale.
- Merlin: report supervision drives most of its gains (CT, large scale).
- Prostate: image-only SSL helps `[dealmeida2025_ssl_prostate]`; report-guided
  weak supervision helps `[bosma_rgssl_2023]`; **no head-to-head comparison of
  language vs image-only pretraining for prostate MRI was found.**

## 15. Prostate report NLP (relevant to Track B2)

Extraction of stated PI-RADS/fields with local open LLMs is ~95–99 % accurate
`[dipalma_tomography_2025]`, `[firoozeh_2026]`, `[lee_va_nlp_2026]` (preprint);
inferring PI-RADS from findings is weak (κ 0.54; TZ κ 0.08) `[kadirli_2026]`;
PI-RADS 3 is the failure class `[akdal_dolek_2026]`; pathology grade is poorly
recoverable from report text `[niu_isup_2026]`; a report-only model reaches
AUC ≈ 0.83–0.85 `[qiu_pcd_qwen3_2026]` — a reminder that text alone carries much
of the diagnostic signal.

## 16. Prostate pathology VLMs (low priority)

End-to-end prostate pathology report generation (2,402 cases)
`[grashei_pathology_vlm_2026]` (preprint) — methodological analogue only.

---

## Unverified / inaccessible sources

- **Unverified:** OmniMRI `[omnimri_2025]`, BrainMVP numbers `[rui2025_brainmvp]`,
  MR-RATE dataset counts, ProstateNet size, CHIMERA details.
- **Partly verified:** some agent fields filled from memory are marked in the
  evidence (e.g. InternVL3.5 arXiv ID, CT-CLIP text encoder); a few numbers came
  from search snippets (marked in each record).
- **Inaccessible during search:** Lancet full text (abstract via PubMed used),
  MedSAM paper page, SPECTRE conference page; medRxiv VA paper (via mirror).
- The PI-CAI "0.93 on 1,000 exams" AUROC appears in the agent's full-text
  reading but was not re-confirmed by the lead; cite the abstract figures.
