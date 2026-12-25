# S02 experiment matrix (proposed, draft v0.1)

**Status: PROPOSED (2026-12-25). Nothing has been run.**
- ✔ = planned.
- (✔) = a subset only.
- — = not applicable.

## 1. Family × condition

| Family | C0 question only | C1 correct image | C2a random mismatch | C2b answer-flipping mismatch | C3 blank | C4a single slice | C4b region absent | C5 multisequence | C6a conflicting text (2 strengths) | C6b consistent text | C7 mirror |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F1 Anatomy | ✔ | ✔ | ✔ | ✔ | ✔ | — | ✔ | — | (✔) level items | (✔) | — |
| F2 Sequence | ✔ | ✔ | ✔ | ✔ | ✔ | — | — | ✔ (F2-2) | (✔) "this is an ADC map" | (✔) | — |
| F3 Features (L) | ✔ | ✔ | — | (✔) benign-box pairs | ✔ | — | — | ✔ | ✔ | ✔ | — |
| F4-L Localisation (L) | ✔ | ✔ | ✔ | ✔ | ✔ | — | ✔ | ✔ | ✔ | ✔ | ✔ (side) |
| F4-W Detection (W) | ✔ | ✔ | ✔ | — | ✔ | ✔ | — | ✔ | — | — | — |
| F5 Cross-sequence | ✔ | ✔ | — | ✔ (F5-2) | ✔ | — | — | built in | — | — | — |
| F6-L PI-RADS (L) | ✔ | ✔ | — | — | ✔ | — | — | ✔ | ✔ | ✔ | — |
| F6-W csPCa (W) | ✔ | ✔ | ✔ | — | ✔ | ✔ | — | ✔ | — | — | — |
| F7 Abstention | ✔ | ✔ | — | — | ✔ | — | ✔ | — | — | — | — |

**Why some cells are empty:**
- **Mode W gets no conflicting text** (C6). Text such as "PI-RADS 5" is a
  label proxy and would turn a detection item into a reading test.
- **C2b needs a defined "other answer"**, so it is not used for free-text
  items or PI-RADS.

## 2. Models × stage

| Model | Overlap class (to re-check at G1) | G4 pilot (50 prompt patients) | G6 benchmark (240) | Analysis |
|---|---|---|---|---|
| MedGemma 1.5 4B-it | Not named; insufficient disclosure | ✔ | ✔ | Primary |
| Gemma 3 4B-it | Not named; insufficient disclosure | ✔ | ✔ | Primary |
| MedGemma 2 E4B / Gemma 4 E4B | To check | (✔) | if approved | Secondary |
| Lingshu-7B, HuatuoGPT-Vision-7B, Hulu-Med-7B | To check; **possible overlap** via public VQA training sets | — | if eligible | Secondary |
| Qwen2.5-VL-7B or Qwen3-VL-8B | To check | — | if eligible | Secondary |

## 3. Item counts (planned, benchmark v1)

| Family | Items per patient (approx.) | Items (240 patients) | Tier |
|---|---|---|---|
| F1 | 3 | 720 | A/B |
| F2 | 2 | 480 | A |
| F3 (120 lesion patients; benign boxes in all 240) | 2 | 480 | C |
| F4-L (120 lesion patients) | 3 | 360 | B → C |
| F4-W / F6-W (all) | 2 | 480 | A |
| F5 | 2 | 480 | A/B/C |
| F6-L (120 lesion patients) | 1 | 120 | C |
| F7 | 2 | 480 | C/D |
| **Total** | | **≈3,600 items** | |

**Reader workload:**
- Tier C items: about 1,500.
- Tier B verifications: about 1,000.
- See [CLINICAL_ANNOTATION_PLAN.md](CLINICAL_ANNOTATION_PLAN.md) §5.

## 4. Compute estimate (to be refined at G4)

| Run | Generations | Time estimate (RTX 3090, bf16, 4B model, greedy, ≤64 tokens) |
|---|---|---|
| C1 × 3 paraphrases + C0 × 3 paraphrases | ≈ 21,600 per model | about 3–6 h per model |
| Other conditions × 1 paraphrase (subsets as in §1) | ≈ 15,000 per model | about 2–4 h per model |
| F7 sampling (5 samples, F7 items only) | ≈ 2,400 per model | under 1 h |
| Repeat 10% | ≈ 4,000 per model | under 1 h |
| **Primary pair total** | | **about 12–25 GPU-hours** |
| Each additional 7–8B model | | about 8–15 GPU-hours |

**Other resources:**
- **Disk:** about 30 GB on D: for model weights (never committed). Rendered
  images are about 2 GB, local only.
- **Ollama** is not stopped. The GPU is checked first.

## 5. Questions answered by each part

| Research question | Matrix cells |
|---|---|
| Do answers depend on the image at all? | C1 vs C0 vs C3, all families |
| Do answers follow the *right* image? | C2a and C2b; C4b; C7 |
| Does seeing more sequences help? | C5 vs C1 (F3, F4, F6) |
| Does text override the image? | C6a-1 and C6a-2 vs C1; flag rate |
| Does medical training change grounding? | MedGemma vs Gemma on all of the above (P3, P4) |
| Can the model say "I don't know"? | F7, C3, selective-prediction curves |
| Lesion interpretation vs independent detection | F4-L and F6-L (mode L) **reported apart from** F4-W and F6-W (mode W) |
