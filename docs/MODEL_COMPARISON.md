# Model comparison and capability assessment

Status: Phase 1 audit, 2026-12-21. **No model weights were downloaded and no
model was run.** Full records (46 models) with sources, licenses and
verification status: [`evidence/models.json`](evidence/models.json)
([CSV](evidence/models.csv)). ✔︎ = lead-session spot check.

Conventions:
- **Documented** = stated on the model card, repository or paper.
- **Inference** = our reasoning, labelled as such.
- **VRAM** figures are *estimates* (parameters × bytes per parameter plus
  overhead) unless marked documented. Multi-slice inputs add ~70–256 visual
  tokens per slice to the context.
- Accepting images does **not** mean a model understands prostate MRI.

## 1. Headline findings

1. **No released generative VLM documents prostate MRI training.** MedGemma 1.5
   ✔︎ documents MRI of head, abdomen and knee only (prostate appears only in its
   pathology data).
2. **Third-party evidence of near-chance zero-shot performance:** in A4-MR
   (preprint) ✔︎, zero-shot PI-RADS ≥ 4 balanced accuracy on 60 balanced prostate
   studies was 50.0 (Qwen2.5-VL-3B), 48.8 (Qwen2.5-VL-32B) and 43.8
   (MedGemma-1.5-4B, 3D), with chance = 50. Many studies went unanswered
   (52, 1 and 22 of 60), so these are weak estimates — but they set the
   expectation for RQ1/RQ2.
3. **Released models with documented prostate MRI exposure:** ProViCNet
   (prostate mpMRI, supervised + patch contrastive), Triad (3D MRI SSL;
   prostate is one of three organs), BiomedParse v2 (text-prompted
   segmentation with prostate TZ and lesion targets). ProFound (prostate 3D
   SSL, Apache-2.0) is also released (literature record). *Corrected 2026-12-21:
   Apache-2.0 covers ProFound's code only; no weights licence is stated (see
   [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)).*
4. **Closest analogue to Track B** — EmbeddingProstate ✔︎ (image–report
   alignment on 10,681 institutional exams) — is **not released**.
5. **Licensing:** all MedGemma versions and MedSigLIP are gated under Google's
   Health AI Developer Foundations (HAI-DEF) terms; CT-CLIP is CC BY-NC-SA;
   BiomedCLIP and LLaVA-Med are research-only; RadCLIP and MedCLIP state no license.

## 2. Generative VLMs (Track A: VQA, yes/no classification)

| Model | Size | Image input (documented) | MRI exposure | Prostate MRI | License / access | Fits 24 GB? | Track A use |
|---|---|---|---|---|---|---|---|
| MedGemma 1.5 4B ✔︎ | 4B | 2D 896²; **3D CT/MRI as slice sequences** (pre-processing) | **Documented**: head/abdomen/knee mpMRI; 64.7 macro-acc, 10 conditions (internal) | None | HAI-DEF, gated | Yes (~9–10 GB bf16, est.) | Zero-shot multi-slice yes/no & VQA — primary medical LVLM |
| MedGemma 2 E4B (2026-12-03) | ~8B total | Variable resolution; 3D as ordered slices | Documented MRI training data; **no MRI evaluation published** | None | HAI-DEF + Prohibited Use Policy, gated | Yes (~16–17 GB bf16, est.) | Newest medical LVLM comparison |
| MedGemma 1 4B | 4B | 2D 896² | Not mentioned on card | None | HAI-DEF | Yes | Version-control baseline |
| MedGemma 27B / MedGemma 2 26B-A4B | 27B / 25B MoE | as above | as above | None | HAI-DEF | 4-bit only | Optional, report quantization |
| Hulu-Med 7B | ~7–8B | 2D, **3D NIfTI**, video | Documented among modalities | Not documented | Apache-2.0 (card) | Yes | Native 3D VQA |
| Lingshu 7B | ~8B | 2D multi-image | Listed modality | Not documented | MIT (card) | Yes | Multi-slice VQA |
| M3D-LaMed | 4B / 7B | **3D 32×256×256** | Not explicitly documented | Not documented | Code MIT; weights unstated | Yes | Native 3D VQA / report generation |
| RadFM | 14B | 2D + 3D (≤ 64 slices) | MRI in training data (not quantified) | Not mentioned | Code MIT; weights unstated | 8-bit only, **unverified** (authors recommend A100-80GB) | Optional |
| LLaVA-Med v1.5 | 7B | 2D | Not documented | — | Research-only | Yes | Legacy weak baseline |
| HuatuoGPT-Vision 7B | ~8B | 2D | Not documented | — | Apache-2.0 | Yes | Legacy baseline |
| Qwen2.5-VL 3B/7B | 3–8B | 2D dynamic res., multi-image, **bbox grounding** | Not documented | Zero-shot ≈ chance (A4-MR) | Apache-2.0 (7B) | Yes | General baseline; grounding |
| Qwen3-VL 8B / Qwen3.5 9B | 8–9B | 2D, multi-image | Not documented | — | Apache-2.0 (card / secondary) | Yes | Newest general baseline |
| Gemma 3 4B / Gemma 4 E4B | 4–8B | 2D | Not documented | — | Gemma Terms (gated) / Apache-2.0 | Yes | **Same-backbone controls** for MedGemma 1.5 / MedGemma 2 |
| InternVL3.5 8B | 8.5B | 2D tiles, multi-image | Not documented | — | Apache-2.0 | Yes | General baseline |

Not released (cannot benchmark): OmniMRI, Mr3D-VL, Decipher-MR, A4-MR, Prost-LM.

## 3. Contrastive (CLIP-style) models (Track A: zero-shot classification, retrieval; Track B encoders)

| Model | Input | Text side | MRI exposure | License | Use |
|---|---|---|---|---|---|
| OpenAI CLIP / OpenCLIP | 2D 224–384 | CLIP text (77 tokens) | None documented | MIT / per checkpoint | General lower bound |
| SigLIP 2 | 2D 384 | SigLIP text | None documented | Apache-2.0 | General control for MedSigLIP |
| **MedSigLIP-448** | 2D 448 | **64-token cap** | Documented (MRI slices with text; regions not listed) | HAI-DEF, gated | Strongest documented MRI-exposed 2D CLIP; B encoder candidate |
| BiomedCLIP | 2D 224 | PubMedBERT (256) | Not explicit (PMC figures) | MIT; research-only use | Standard medical CLIP baseline |
| UniMed-CLIP | 2D 224/336 | — | Documented (1 of 6 modalities) | Repo LICENSE (type not extracted) | Medical CLIP baseline |
| MedImageInsight | 2D | — | Documented | MIT (secondary source) — via Azure catalog | Embedding baseline |
| RadCLIP | 2D; **3D via slice pooling** | — | Documented | **No license stated** | Baseline (license caveat) |
| PubMedCLIP / PMC-CLIP | 2D 224 | — | Not documented | MIT / unstated weights | Legacy |
| MedCLIP | Chest X-ray only | — | None | Not stated | **Not suitable** |
| M3D-CLIP | 3D 32×256×256 | — | Not documented | Code MIT | 3D retrieval baseline |
| CT-CLIP / Merlin | 3D CT | — | None (CT only) | CC BY-NC-SA / MIT | Low priority (domain gap) |

## 4. Image foundation / supervised encoders (Track A references, Track B image towers)

| Model | Input | Prostate exposure | License | Released | Use |
|---|---|---|---|---|---|
| **ProViCNet** ✔︎ | 2D 448, ~~9 slices as channels~~ **3 consecutive slices as channels** (*Corrected 2026-12-21: 9 is the TRUS setting; see [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)*); separate T2W/ADC/DWI/fusion | **Yes** (prostate mpMRI, ~~4,401 patients~~, peer-reviewed npj Digit Med 2026) (*Corrected 2026-12-21: 4,401 is the total over six cohorts incl. external tests PI-CAI, UCLA, UCSD; network trained on 1,404 Stanford patients split 80:20, about 1,123 for training. Published title: "Enhancing foundation model transfer for prostate cancer detection with patch-level contrastive learning", npj Digit Med 9:693. PI-CAI and UCLA excluded from training but previously evaluated by the authors; see [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)*) | MIT | HF `pimed/ProViCNet` | Supervised reference; frozen B image tower |
| **ProFound** | 3D | **Yes** (~5,000 patients SSL; preprint) (*Corrected 2026-12-21: pretraining includes PI-CAI public, 1,500 patients — CONFIRMED overlap; TCIA 863 patients from unnamed collections — overlap with Prostate-MRI-US-Biopsy (UCLA) UNKNOWN; see [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)*) | Apache-2.0 (*Corrected 2026-12-21: code only; no weights licence stated*) | ProFound-alpha (SharePoint link) | 3D B image tower; Track A baseline |
| **Triad** | 3D MRI | **Yes** (one of three organs) — pretrained on most public prostate sets (leakage!) (*Added 2026-12-21: pretraining Table 1 includes PI-CAI 1,476 subjects and Prostate-MRI-US-Biopsy 837 subjects — overlap with our development data and UCLA external cohort CONFIRMED; see [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)*) | MIT | Google Drive | 3D tower; **not** for external validation on its pretraining sets |
| MRI-CORE | 2D 1024 | Not documented | Apache-2.0 | Google Drive | 2D MRI-native tower |
| BrainIAC | 3D brain | None | Non-commercial (unverified) | Yes | Low relevance |

## 5. Segmentation foundation models (Track A localisation — only with spatial GT)

| Model | Prompt | Prostate | License | Use |
|---|---|---|---|---|
| **BiomedParse v2** | **Text** | **Documented targets: prostate TZ, prostate lesion** | Code Apache-2.0; weights gated, license unstated | Text-conditioned localisation (check training-data overlap with PI-CAI) |
| MedSAM / MedSAM2 | Box (2D / 3D) | Not documented | Apache-2.0 | Box-prompted segmentation upper bound (needs a box) |
| SAM-Med3D | Point (3D) | Not documented | Apache-2.0 | Point-prompted gland segmentation |
| Qwen2.5-VL grounding | Text → bbox JSON | Not documented | Apache-2.0 | Text-to-box localisation (IoU) |

CLIP similarity maps are **not** localisation; only models above output
spatial predictions.

## 6. Native vs. adapted capabilities

| Capability | Native (no training) | Needs adaptation |
|---|---|---|
| Zero-shot csPCa yes/no | Generative VLMs (prompting), CLIP models (text prompts) | ProViCNet/ProFound/Triad need heads |
| Image–text retrieval | CLIP models, M3D-CLIP | Generative VLMs (not retrieval models) |
| VQA | Generative VLMs | CLIP models (not generative) |
| Lesion segmentation | BiomedParse v2 (text), MedSAM family (prompted), ProViCNet (supervised csPCa maps) | CLIP/VLM encoders need decoders |
| PI-RADS scoring | None documented for prostate | All |

## 7. Shortlist for Phase 3 (proposed, subject to licence acceptance)

| Task | Models |
|---|---|
| Zero-shot VQA / yes-no | MedGemma 1.5 4B (+ Gemma 3 4B control), MedGemma 2 E4B (+ Gemma 4 E4B control), Qwen2.5-VL-7B or Qwen3-VL-8B, Hulu-Med-7B (3D) |
| Zero-shot classification / retrieval | OpenAI CLIP, SigLIP 2, BiomedCLIP, MedSigLIP-448, UniMed-CLIP |
| Text-conditioned localisation | BiomedParse v2; Qwen2.5-VL grounding |
| Image-only references | ProViCNet; nnU-Net/PI-CAI baselines (see LITERATURE_REVIEW) |
| Track B image towers | ProViCNet (2D), ProFound (3D), MedSigLIP / BiomedCLIP (2D CLIP), with care about pretraining overlap |

Gated models (MedGemma, MedSigLIP, Gemma 3, BiomedParse) require each user to
accept terms on Hugging Face with their own account — a mentor decision.

## 8. Not fully verified

InternVL3.5 arXiv ID (from memory); some venues; CT-CLIP text encoder;
MedImageInsight official license (secondary source); Qwen3.5 small-model cards;
RadFM 8-bit feasibility; SAM-Med3D input size; MedSAM paper page (blocked).
See `verification_status` per record.
