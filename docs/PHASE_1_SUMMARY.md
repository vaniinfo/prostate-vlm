# Phase 1 summary — literature review and research feasibility

Date: 2026-12-21. Status: **complete, awaiting review. Phase 2 has not started.**
No dataset downloaded, no model weights downloaded, no model trained or run.

Deliverables: [LITERATURE_REVIEW](LITERATURE_REVIEW.md) ·
[REFERENCES](REFERENCES.md) (89 unique) · [MODEL_COMPARISON](MODEL_COMPARISON.md) (46 models) ·
[DATASETS](DATASETS.md) (20) · [DATASET_FEASIBILITY_MATRIX](DATASET_FEASIBILITY_MATRIX.md) ·
[PAIRED_DATA_ASSESSMENT](PAIRED_DATA_ASSESSMENT.md) · [RESEARCH_GAPS](RESEARCH_GAPS.md) ·
[RESEARCH_QUESTIONS](RESEARCH_QUESTIONS.md) · [EXPERIMENTAL_DESIGN](EXPERIMENTAL_DESIGN.md) ·
[COMPUTE_FEASIBILITY](COMPUTE_FEASIBILITY.md) · evidence tables in [`evidence/`](evidence/)
(JSON canonical + CSV; regenerate with `scripts/build_evidence_tables.py`).

**Method.** Four parallel research passes (prostate VLMs and paired data; model
capabilities; datasets; methods and baselines), each required to label every
record's verification status; then 10 independent lead-session spot checks of
the most decision-relevant claims against primary sources (✔︎ in the docs).
Targeted review, not a formal systematic review.

## 1. Executive summary

- Prostate MRI vision–language modelling is **new and closed**: three relevant
  2026 systems (EmbeddingProstate ✔︎, Prost-LM ✔︎, A4-MR ✔︎) all use institutional
  MRI–report pairs and none has released weights or data.
- **No released generative VLM documents prostate MRI training**; the only
  quantitative zero-shot evidence (60 studies, preprint) is at or below chance.
- **Open prostate image encoders exist** (ProViCNet ✔︎ MIT; ProFound Apache-2.0;
  Triad MIT) — useful as baselines and image towers, with pretraining-overlap
  caveats.
- **Public authentic MRI–report pairs at useful scale do not exist.** The only
  public source is TCIA PROSTATE-DIAGNOSIS (~54 subjects with report text in a
  spreadsheet, 1.5 T legacy, content not yet inspected) ✔︎.
- PI-CAI public ✔︎ (1,476 patients / 1,500 exams, CC BY-NC 4.0) is the natural
  development set; Prostate-MRI-US-Biopsy (CC BY 4.0) is the best open external set.
- Supervised baselines are strong (PI-CAI AI AUROC 0.91 vs radiologists 0.86 ✔︎;
  ≈ 0.89 from the 1,500 public cases), and external drops of 0.05–0.10 AUC are
  typical.

## 2. Most relevant existing prostate MRI AI models

| Model | What | Status | Use for us |
|---|---|---|---|
| EmbeddingProstate | Image–report aligned 3D encoder, 10,681 exams | Preprint, unreleased ✔︎ | Prior art; benchmark if released |
| Prost-LM | CLIP-pretrained encoder + Qwen-7B-VL, reports as input | Peer-reviewed, unreleased ✔︎ | Prior art (leakage caveat) |
| A4-MR | General 3D MRI VLM, prostate PI-RADS probe | Preprint, unreleased ✔︎ | Zero-shot evidence |
| ProViCNet | Prostate mpMRI patch-contrastive + supervised | Peer-reviewed, **MIT weights** ✔︎ | Baseline, image tower |
| ProFound | Prostate 3D SSL FM | Preprint, Apache-2.0 weights | 3D image tower |
| PI-CAI AI / nnU-Net baselines | Supervised csPCa detection | Peer-reviewed; code public | Supervised reference |
| Bosma RG-SSL | Report-guided pseudo-labels | Peer-reviewed | Prior evidence that report text helps |

## 3. Verified dataset availability

Open without agreements: PI-CAI public (non-commercial), PROSTATEx (but
contained in PI-CAI — do not combine), Prostate-MRI-US-Biopsy, NCI-ISBI 2013,
MSD Task05, QIN-Repeatability, PROSTATE-DIAGNOSIS and other small TCIA sets.
Requests/DUAs (mentor approval needed): Prostate158, fastMRI Prostate,
UCSF-ProstateMR, BIMCV-Prostate, PROMISE12. See [DATASETS.md](DATASETS.md).

## 4. Paired image–report feasibility

- **B1 (annotation-derived text): feasible now** with PI-CAI (+ external
  Prostate-MRI-US-Biopsy). Results can only claim alignment with label
  information.
- **B2 (authentic reports): not feasible with public data**; requires an
  institutional partner (ethics approval, DUA, de-identification, on-premise
  compute). BIMCV-Prostate says reports are planned — watch item.
- **B3: conditional on B2.**

## 5. Research novelty

Genuine gaps for a public-data student project: an open benchmark of
general vs medical VLMs on prostate MRI (G1, G2); whether annotation-derived
language supervision adds value over image-only pretraining (G5); 2D vs 3D and
repeated-text handling as design ablations (G6, G8); VLM external
generalisation and calibration (G7, G9). Not novel: new supervised detectors,
gland segmentation, report-based alignment at scale (cannot match institutional data).

## 6. Recommended research questions

| | Recommendation |
|---|---|
| **Study 1 = RQ1 + RQ2** | Open benchmark: general vs medical VLMs (same-backbone pairs) and CLIP models on structured prostate MRI tasks, with prompt sensitivity, calibration, external test |
| **Study 2 = RQ6 (+ RQ4, RQ3 check)** | Does B1 language supervision beat image-only SSL / supervised pretraining for label-efficient csPCa classification? |
| RQ5 | Mandatory evaluation axis in both studies |
| RQ3 | Revised: B1 retrieval as pipeline validation; authentic-report retrieval only with B2 |
| RQ7 | Deferred |

## 7. Proposed baseline experiments (first, smallest)

1. Chance / majority / text-only / shuffled-image controls (Study 1).
2. Zero-shot CLIP csPCa classification on lesion-agnostic slices: OpenAI CLIP,
   SigLIP 2, BiomedCLIP, MedSigLIP (cheap, < 4 GB VRAM).
3. Zero-shot VQA pilot on 50 patients: MedGemma 1.5 4B vs Gemma 3 4B.
4. Image-only reference: linear probe on frozen ProViCNet / general encoder features.
5. Literature supervised reference: PI-CAI/nnU-Net values (labelled as literature).

## 8. Recommended datasets and models

- **Datasets:** PI-CAI public (development, patient-level splits); Prostate-MRI-US-Biopsy
  (external); Prostate158 (optional external, request); PROSTATE-DIAGNOSIS (B2
  qualitative probe only, after inspection). Exclude PROSTATEx.
- **Models:** MedGemma 1.5 4B / Gemma 3 4B; MedGemma 2 E4B / Gemma 4 E4B;
  Qwen2.5-VL-7B or Qwen3-VL-8B; Hulu-Med-7B; CLIP: OpenAI CLIP, SigLIP 2,
  BiomedCLIP, MedSigLIP-448; image towers: ProViCNet, ProFound;
  localisation: BiomedParse v2 (optional).

## 9. Hardware feasibility

Everything recommended is feasible on the local RTX 3090 (CUDA PyTorch 2.15
verified, bf16 OK) **when VRAM is free**; free VRAM varied 0.4–21.5 GiB during
the day because Ollama loads models on demand. Large-scale 3D end-to-end
contrastive training is out of scope without cloud resources. See
[COMPUTE_FEASIBILITY.md](COMPUTE_FEASIBILITY.md).

## 10. Open risks, unresolved questions and decisions needed

**Decisions requiring your input**
1. **Approve the revised research plan** (Study 1 = RQ1+RQ2; Study 2 = RQ6; RQ7 deferred)?
2. **Track B direction** (recommendation below) — and whether to **pursue an
   institutional radiology partner** for B2.
3. **Phase 2 data access:** approve downloading PI-CAI public (26.9 GB,
   CC BY-NC) and Prostate-MRI-US-Biopsy (80 GB, CC BY 4.0); decide whether to
   request Prostate158 access (institutional e-mail, no redistribution).
4. **Gated models:** who accepts the HAI-DEF (MedGemma/MedSigLIP) and Gemma
   terms on Hugging Face (personal accounts of a team member/mentor)?
5. **GPU scheduling** with Ollama for inference runs.
6. **Committing Phase 1 docs** to the public repo (not done; Phase 0 commit only).

**Open risks / unresolved**
- PROSTATE-DIAGNOSIS report content unknown until inspected.
- PI-CAI/PROSTATEx overlap count conflict (328 vs all); Radboud-dataset overlap unverified.
- Label-definition harmonisation across datasets (ISUP ≥ 2 vs Gleason ≥ 3+4 vs GGG ≥ 1).
- Pretraining overlap of public encoders (Triad, ProFound, ProViCNet) with test sets.
- B1 label leakage (handled by design; must be enforced in code).
- Likely near-chance zero-shot results — valuable, but the team should expect them.
- EmbeddingProstate weights may be released soon (would become a key baseline).

**Not independently verified:** OmniMRI; BrainMVP numbers; MR-RATE counts;
ProstateNet size/access; CHIMERA details; PROMIS access; MIMIC-IV-Note prostate
content; PROMISE12 license; UCSF/BIMCV access requirements; MedImageInsight
license (secondary); InternVL3.5 arXiv ID; RadFM 8-bit feasibility; PI-CAI
"0.93 on 1,000 exams" (agent full-text reading only).

## 11. Recommendation on Track B

**Revise, do not abandon.** Track B as originally envisioned — a prostate
CLIP trained on MRI–report pairs — is **not achievable with public data**, and
institutional groups have already done it at 10k-exam scale. Recommended:

1. **Track B1 becomes a hypothesis-driven study (Study 2)** — "Does
   annotation-derived language supervision add value over image-only and
   supervised pretraining?" — with leakage controls, rather than "building a
   prostate CLIP". A null result is a legitimate finding.
2. **Track B2/B3 remain conditional** on an institutional partnership; start
   that conversation early if the mentor wants it, because approvals take months.
3. Build the Track B code (dual encoder, InfoNCE, retrieval metrics) so that it
   works unchanged with authentic reports if they become available.
