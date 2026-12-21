# Module 08 — CLIP and Contrastive Learning

| | |
|---|---|
| **Roadmap stage** | Stage 5: Vision-language models |
| **Estimated time** | 6 hours |
| **Prerequisites** | [Module 06](MODULE_06_DEEP_LEARNING_AND_CNN.md) (image embeddings), [Module 07](MODULE_07_TRANSFORMERS_AND_VLMS.md) (text encoders, softmax) |
| **Related exercises** | I4 (cosine similarity), A1 (dual encoder), A2 (contrastive loss), A3 (train CLIP-style on synthetic pairs), A4 (retrieval Recall@K) |

> This is the most important module for Track B. Take your time, and do the toy example by hand **before** running the code.

---

## 1. What are we learning?

**CLIP** (**C**ontrastive **L**anguage-**I**mage **P**re-training) is a way to train two neural networks, one for images and one for text, so that an image and the text that describes it end up as **nearby points** in the same numerical space.

By the end of this module you should be able to:

1. Explain why CLIP uses **two encoders** and what the **projection layers** do.
2. Compute **cosine similarity** between two vectors by hand.
3. Build the **batch similarity matrix** and identify **positive** and **negative pairs**.
4. Write down the **symmetric contrastive loss (InfoNCE)** and explain every symbol, including the **temperature** τ.
5. Work through a complete 3-pair numerical example, and verify it in NumPy and PyTorch.
6. Explain how CLIP translates to prostate MRI: what a "pair" is, where the text comes from (Track B1/B2/B3), and what can go wrong (label leakage, false negatives).

## 2. Why does it matter to Prostate-VLM?

**Track B** of Prostate-VLM is a prostate-specific CLIP-like model:

```
MRI image encoder  +  clinical text encoder  →  shared embedding space  →  contrastive learning  →  downstream uses
```

**Track A** also depends on this module, because dual-encoder models like BiomedCLIP are among the models we evaluate. Retrieval and zero-shot classification only make sense once you understand the shared embedding space.

Track B is planned in three stages. These terms are used throughout the project:

| Stage | Text used for training | Status |
|---|---|---|
| **B1** | **Annotation-derived text**: report-like templated sentences generated from structured labels (zone, lesion size, PI-RADS, ISUP grade). Not radiology reports. | Possible with public datasets |
| **B2** | **Authentic, de-identified radiology reports** | Only after ethics/IRB approval and a data agreement are in place |
| **B3** | Pretrain on B1, then continue training on B2 | Depends on B2 approval |

Always say "annotation-derived text" or "report-like templated text" for B1. Never call it "radiology reports" or "real reports". Mixing these up would misrepresent our results.

## 3. Prerequisite knowledge

| You need | Quick reminder |
|---|---|
| Embedding | A vector (list of numbers) that represents an input ([Module 06](MODULE_06_DEEP_LEARNING_AND_CNN.md)) |
| Text encoder | Turns text into one vector ([Module 07](MODULE_07_TRANSFORMERS_AND_VLMS.md)) |
| Softmax | Turns scores into probabilities that sum to 1 ([Module 07](MODULE_07_TRANSFORMERS_AND_VLMS.md), section 3) |
| Cross-entropy loss | −ln(probability assigned to the correct answer) ([Module 05](MODULE_05_MACHINE_LEARNING.md)) |
| Natural logarithm | ln(1) = 0, ln(0.5) ≈ −0.693, ln(0.1) ≈ −2.303. The closer *p* is to 1, the closer −ln(*p*) is to 0. |
| Vector length | For **v** = (3, 4): ‖**v**‖ = √(3² + 4²) = 5 |

---

## 4. Conceptual explanation

### 4.1 Embeddings and the shared space

**Intuition:** An embedding is like a numerical fingerprint of an image or a sentence. CLIP's trick is to make the fingerprint of an MRI and the fingerprint of its matching text **look alike**, even though one came from pixels and the other from words.

**Technical definition:** A learned embedding is a vector in a high-dimensional space (e.g., 256 or 512 numbers) that encodes features useful for a task. A **shared embedding space** is one space where both image embeddings and text embeddings live. In it, distance (or angle) has the same meaning for both: closer means more semantically related.

**In Prostate-VLM:** Our image encoder will turn a prostate MRI (T2W + ADC) into a vector. Our text encoder will turn the matching text (annotation-derived in B1, an authentic de-identified report in B2) into a vector. Training pulls the two vectors of the same study together and pushes vectors from different studies apart.

```
             shared embedding space (pretend it is 2-D)

     "No focal lesion. PI-RADS 2."  ●text       ■ image of a study without a lesion
                                       ↖ close ↗
                                         
                                                    ●text "12 mm lesion, left PZ,
                                                          PI-RADS 5."
                                                  ↗ close
                                            ■ image of a study with a PZ lesion
```

### 4.2 Why two encoders?

Images and text are completely different kinds of data:

- An MRI slice is a 2D grid of intensities (e.g., 64 × 64 × 2 channels).
- A sentence is a variable-length sequence of tokens.

Each needs an architecture suited to it: a CNN or ViT for images ([Module 06](MODULE_06_DEEP_LEARNING_AND_CNN.md), [Module 07](MODULE_07_TRANSFORMERS_AND_VLMS.md)), and a transformer for text. So CLIP uses:

| Component | Input | Output | Example |
|---|---|---|---|
| **Image encoder** | Image | Image feature vector (e.g., 512 numbers) | ResNet, ViT |
| **Text encoder** | Token IDs | Text feature vector (e.g., 768 numbers) | Transformer (BERT-style or GPT-style) |
| **Image projection** | Image features (512) | Shared-space vector (e.g., 256) | One linear layer |
| **Text projection** | Text features (768) | Shared-space vector (256) | One linear layer |

Keeping the encoders separate has a big practical advantage: you can encode **all images once** and **all texts once**, then compare them with a cheap similarity calculation. That is what makes retrieval over thousands of studies fast.

### 4.3 Projection layers

The two encoders usually produce vectors of **different lengths** (512 vs 768 above). You cannot compare vectors of different lengths. A **projection layer** is a learned linear map that converts each into the same length *d* (e.g., 256):

**z** = **W** · **h**

| Symbol | Meaning |
|---|---|
| **h** | Encoder output (e.g., 512 numbers for an image) |
| **W** | Learned weight matrix of shape (256, 512) |
| **z** | Projected embedding in the shared space (256 numbers) |

The projection is where the two "languages" (pixels and words) are translated into one common "language".

### 4.4 Cosine similarity

**Intuition:** Two arrows pointing the same way are similar, whatever their length. Cosine similarity measures the **angle** between two vectors.

**Technical definition:**

cos(**a**, **b**) = (**a** · **b**) / (‖**a**‖ × ‖**b**‖)

| Symbol | Meaning |
|---|---|
| **a**, **b** | Two vectors of the same length |
| **a** · **b** | Dot product: multiply matching entries and add them up |
| ‖**a**‖ | Length of **a** = √(sum of squares of its entries) |
| result | Between −1 (opposite) and +1 (same direction). 0 means perpendicular (unrelated). |

**Example:** **a** = (2, 0, 1), **b** = (1, 0, 1).

- **a** · **b** = 2×1 + 0×0 + 1×1 = 3
- ‖**a**‖ = √(4 + 0 + 1) = √5 ≈ 2.236; ‖**b**‖ = √2 ≈ 1.414
- cos = 3 / (2.236 × 1.414) = 3 / 3.162 ≈ **0.949** (very similar directions)

**L2 normalization.** If we first divide each vector by its length (so every vector has length 1), cosine similarity becomes a plain dot product. CLIP normalizes all embeddings, so the similarity of image *i* and text *j* is just **zᵢ** · **zⱼ**.

**In Prostate-VLM:** A cosine similarity of 0.9 between an MRI embedding and a text embedding means "the model thinks this text describes this image well". It is **not** a probability of cancer and **not** a calibrated confidence.

### 4.5 Positive pairs, negative pairs, and the batch

During training we take a **batch** of *N* studies. Each has an image and its matching text.

- **Positive pair:** image *i* and its **own** text *i*. (*N* of them.)
- **Negative pair:** image *i* and **another** study's text *j* (*j* ≠ *i*). (*N* × (*N* − 1) of them.)

Compute the similarity of every image with every text and you get an *N* × *N* **similarity matrix**. The positives lie on the **diagonal**:

```
                 text 1     text 2     text 3     text 4
  image 1     [ POSITIVE    neg        neg        neg     ]
  image 2     [  neg      POSITIVE     neg        neg     ]
  image 3     [  neg        neg      POSITIVE     neg     ]
  image 4     [  neg        neg        neg      POSITIVE  ]

  Goal: make each diagonal entry larger than everything else in its row AND its column.
```

*Caption: contrastive learning as a matching game. In each row, the image must pick out its own text from all the texts in the batch. In each column, the text must pick out its own image.*

**Why larger batches help:** with *N* = 4, each image has only 3 "wrong answers" to rule out. With *N* = 256, it has 255. More negatives make the task harder and the learned embeddings more discriminating. The original CLIP used a batch size of 32,768. With our small datasets and single GPU we will use far smaller batches, which is one limitation to report.

### 4.6 The contrastive loss (InfoNCE)

**Intuition:** Treat each row as a multiple-choice question: "which of these *N* texts belongs to this image?" The loss is low when the model gives high probability to the right answer. Do the same for each column ("which image belongs to this text?") and average.

**Technical definition (symmetric InfoNCE, as used by CLIP):**

Image-to-text loss for image *i*:

ℓᵢ^(I→T) = − ln [ exp(sᵢᵢ / τ) / Σⱼ exp(sᵢⱼ / τ) ]

Text-to-image loss for text *i*:

ℓᵢ^(T→I) = − ln [ exp(sᵢᵢ / τ) / Σⱼ exp(sⱼᵢ / τ) ]

Total loss:

L = ½ × [ (1/N) Σᵢ ℓᵢ^(I→T) + (1/N) Σᵢ ℓᵢ^(T→I) ]

| Symbol | Meaning |
|---|---|
| *N* | Number of image-text pairs in the batch |
| *sᵢⱼ* | Cosine similarity between image *i* and text *j* (normalized dot product) |
| *sᵢᵢ* | Similarity of the **positive** pair (diagonal) |
| τ (tau) | **Temperature**: a positive number that scales similarities before the softmax |
| exp(x) | *e* to the power *x* |
| The fraction | The softmax probability that the correct partner is chosen |
| − ln | Cross-entropy: near 0 when the probability is near 1, large when it is small |
| ½ × (…) | Averages the image→text and text→image directions, which is why it is called "symmetric" |

**InfoNCE** ("information noise-contrastive estimation", from van den Oord et al., 2018) is the name for this "pick the positive out of the negatives" cross-entropy. CLIP applies it in both directions.

### 4.7 The temperature τ

Cosine similarities lie between −1 and 1, a narrow range. Softmax on such small numbers gives nearly uniform probabilities. Dividing by a small τ (e.g., 0.07) stretches the range (to about −14 … +14), so the softmax can become confident.

- **Small τ** → sharp, confident probabilities; the model focuses on the hardest negatives.
- **Large τ** → soft probabilities; differences between similarities matter less.

**CLIP learns τ.** It stores a parameter equal to log(1/τ) (called `logit_scale`), initialized so that 1/τ = 1/0.07 ≈ 14.3. It clips 1/τ at a maximum of 100 for training stability. Learning the logarithm keeps τ positive and makes optimization smoother.

> **Simplification alert:** The "multiple-choice" story is exactly right for how the loss is computed. The deeper theory (InfoNCE as a bound on mutual information, the role of hard negatives, how τ interacts with the geometry of the space) is an active research area. You do not need it to run experiments, but read the CPC and CLIP papers if you are curious.

---

## 5. Technical explanation

### 5.1 The full numerical toy example (do this by hand first)

Three prostate MRI studies in one batch. Real embeddings have hundreds of dimensions. We use **3 dimensions** so you can follow every number. Think of the dimensions loosely as "lesion-ness", "normal-gland-ness", and "PZ-location-ness". Real dimensions are not interpretable like this; it is only a memory aid.

| Study | Image embedding (raw) | Text (annotation-derived, B1-style) | Text embedding (raw) |
|---|---|---|---|
| 1 | (2, 0, 1) | "Focal lesion, left peripheral zone, PI-RADS 4." | (1, 0, 1) |
| 2 | (0, 3, 1) | "No focal lesion. PI-RADS 2." | (0, 2, 0) |
| 3 | (1, 1, 0) | "Lesion in the transition zone, PI-RADS 3." | (2, 1, 0) |

Temperature: τ = 0.1 (so we multiply similarities by 10).

**Step 1: lengths.**

| Vector | Length |
|---|---|
| img1 (2,0,1) | √5 = 2.236 |
| img2 (0,3,1) | √10 = 3.162 |
| img3 (1,1,0) | √2 = 1.414 |
| txt1 (1,0,1) | √2 = 1.414 |
| txt2 (0,2,0) | √4 = 2.000 |
| txt3 (2,1,0) | √5 = 2.236 |

**Step 2: L2-normalize** (divide by length).

| Vector | Normalized |
|---|---|
| img1 | (0.894, 0.000, 0.447) |
| img2 | (0.000, 0.949, 0.316) |
| img3 | (0.707, 0.707, 0.000) |
| txt1 | (0.707, 0.000, 0.707) |
| txt2 | (0.000, 1.000, 0.000) |
| txt3 | (0.894, 0.447, 0.000) |

**Step 3: cosine similarity matrix S** (row = image, column = text). Example: S₁₁ = 0.894×0.707 + 0×0 + 0.447×0.707 = 0.949.

| | txt1 | txt2 | txt3 |
|---|---|---|---|
| **img1** | **0.949** | 0.000 | 0.800 |
| **img2** | 0.224 | **0.949** | 0.424 |
| **img3** | 0.500 | 0.707 | **0.949** |

The diagonal (bold) is the largest value in every row and every column, so the model already ranks every true pair first. But img1 is also fairly similar to txt3 (0.800): both describe lesions.

**Step 4: scaled logits = S / τ = 10 × S.**

| | txt1 | txt2 | txt3 |
|---|---|---|---|
| img1 | 9.487 | 0.000 | 8.000 |
| img2 | 2.236 | 9.487 | 4.243 |
| img3 | 5.000 | 7.071 | 9.487 |

**Step 5: softmax each row (image → text probabilities).** Row 1 by hand: e^9.487 ≈ 13,185; e^0 = 1; e^8 ≈ 2,981; total ≈ 16,167. So P(txt1 | img1) = 13,185 / 16,167 = 0.816.

| | txt1 | txt2 | txt3 |
|---|---|---|---|
| img1 | **0.816** | <0.001 | 0.184 |
| img2 | 0.001 | **0.994** | 0.005 |
| img3 | 0.010 | 0.081 | **0.909** |

**Step 6: image→text cross-entropy** = −ln(diagonal probability).

| Image | −ln(p) |
|---|---|
| img1 | −ln(0.816) = 0.204 |
| img2 | −ln(0.994) = 0.006 |
| img3 | −ln(0.909) = 0.096 |
| **Mean** | **0.102** |

**Step 7: text→image direction.** Softmax each *column* of the logits, i.e., each text chooses among images:

| | img1 | img2 | img3 | −ln(p of correct) |
|---|---|---|---|---|
| txt1 | **0.988** | <0.001 | 0.011 | 0.012 |
| txt2 | <0.001 | **0.918** | 0.082 | 0.086 |
| txt3 | 0.184 | 0.004 | **0.812** | 0.208 |
| | | | **Mean** | **0.102** |

**Step 8: total loss** L = ½ × (0.102 + 0.102) = **0.1019**.

(The two directional means are both about 0.102 here by coincidence: 0.10189 vs 0.10187.)

**Step 9: what happens when alignment improves?** Suppose a training step moves img3 from (1, 1, 0) to (2, 1, 0), so it points exactly at txt3.

| | txt1 | txt2 | txt3 |
|---|---|---|---|
| img3 (new) | 0.632 | 0.447 | **1.000** |

- img3's image→text loss drops from 0.096 to 0.029.
- txt3's text→image loss drops from 0.208 to 0.130.
- But txt1's text→image loss *rises* slightly (0.012 → 0.042), because new img3 is now a bit more similar to txt1 (0.632 vs 0.500).
- **Total loss: 0.1019 → 0.0695.** The overall alignment is better.

This is what training does, millions of times: nudge encoder weights so that diagonal similarities go up and off-diagonal similarities go down, accepting small trade-offs between pairs.

**Temperature effect on the same batch** (row img1 probabilities and total loss):

| τ | P(txt1, txt2, txt3 \| img1) | Total loss |
|---|---|---|
| 1.0 | (0.445, 0.172, 0.383) | 0.809 |
| 0.1 | (0.816, <0.001, 0.184) | 0.102 |
| 0.01 | (≈1.000, 0, ≈0) | ≈0.000 |

Same embeddings, very different losses. **A lower loss at a smaller τ does not mean a better model.** Compare losses only at the same τ (or compare retrieval metrics instead).

### 5.2 Verify with NumPy

```python
import numpy as np

# Toy batch of 3 studies. Rows = studies; columns = 3 embedding dimensions.
img = np.array([[2.0, 0.0, 1.0],    # study 1 image
                [0.0, 3.0, 1.0],    # study 2 image
                [1.0, 1.0, 0.0]])   # study 3 image
txt = np.array([[1.0, 0.0, 1.0],    # study 1 text
                [0.0, 2.0, 0.0],    # study 2 text
                [2.0, 1.0, 0.0]])   # study 3 text
tau = 0.1

def l2_normalize(x):
    return x / np.linalg.norm(x, axis=1, keepdims=True)

def softmax_rows(z):
    e = np.exp(z - z.max(axis=1, keepdims=True))   # subtract max for numerical stability
    return e / e.sum(axis=1, keepdims=True)

def clip_loss_numpy(img, txt, tau):
    sim = l2_normalize(img) @ l2_normalize(txt).T      # 3x3 cosine similarities
    logits = sim / tau
    p_i2t = softmax_rows(logits)                        # each image picks a text
    p_t2i = softmax_rows(logits.T)                      # each text picks an image
    loss_i2t = -np.log(np.diag(p_i2t)).mean()
    loss_t2i = -np.log(np.diag(p_t2i)).mean()
    return sim, (loss_i2t + loss_t2i) / 2

sim, loss = clip_loss_numpy(img, txt, tau)
print(np.round(sim, 3))
print(round(loss, 4))                    # 0.1019

better_img = img.copy()
better_img[2] = [2.0, 1.0, 0.0]          # move image 3 toward text 3
print(round(clip_loss_numpy(better_img, txt, tau)[1], 4))   # 0.0695
```

### 5.3 Verify with PyTorch (`F.cross_entropy`)

This is the form you will use in real training code (Exercise A2):

```python
import torch
import torch.nn.functional as F

def clip_loss(image_emb: torch.Tensor, text_emb: torch.Tensor, tau: float) -> torch.Tensor:
    """Symmetric InfoNCE loss. Row i of each input belongs to the same study."""
    image_emb = F.normalize(image_emb, dim=-1)
    text_emb = F.normalize(text_emb, dim=-1)
    logits = image_emb @ text_emb.T / tau          # (N, N)
    targets = torch.arange(logits.shape[0])        # correct match is on the diagonal
    loss_i2t = F.cross_entropy(logits, targets)    # rows: image -> texts
    loss_t2i = F.cross_entropy(logits.T, targets)  # rows: text -> images
    return (loss_i2t + loss_t2i) / 2

img = torch.tensor([[2.0, 0.0, 1.0], [0.0, 3.0, 1.0], [1.0, 1.0, 0.0]])
txt = torch.tensor([[1.0, 0.0, 1.0], [0.0, 2.0, 0.0], [2.0, 1.0, 0.0]])
print(round(clip_loss(img, txt, tau=0.1).item(), 4))   # 0.1019, same as NumPy
```

Key idea: **`targets = torch.arange(N)`**. For row *i*, the "correct class" is column *i*. Contrastive learning becomes an ordinary *N*-way classification problem, solved once per row and once per column.

### 5.4 A dual-encoder skeleton

A minimal model showing where each component sits. The backbones are deliberately tiny placeholders; Exercise A1 asks you to build a proper one.

```python
import math

import torch
import torch.nn.functional as F
from torch import nn


class TinyDualEncoder(nn.Module):
    """Skeleton only: real encoders replace the two placeholder backbones."""

    def __init__(self, image_feat_dim: int = 512, text_feat_dim: int = 768, shared_dim: int = 256):
        super().__init__()
        self.image_backbone = nn.Sequential(          # placeholder for a CNN or ViT
            nn.Conv2d(2, 16, 3, padding=1), nn.ReLU(), nn.AdaptiveAvgPool2d(1), nn.Flatten(),
            nn.Linear(16, image_feat_dim),
        )
        self.text_backbone = nn.EmbeddingBag(1000, text_feat_dim)  # placeholder for a transformer
        self.image_proj = nn.Linear(image_feat_dim, shared_dim)    # projection layers
        self.text_proj = nn.Linear(text_feat_dim, shared_dim)
        self.logit_scale = nn.Parameter(torch.tensor(math.log(1 / 0.07)))  # learned log(1/tau)

    def forward(self, images: torch.Tensor, token_ids: torch.Tensor) -> torch.Tensor:
        z_img = F.normalize(self.image_proj(self.image_backbone(images)), dim=-1)
        z_txt = F.normalize(self.text_proj(self.text_backbone(token_ids)), dim=-1)
        scale = self.logit_scale.exp().clamp(max=100)  # = 1/tau, capped as in CLIP
        return scale * z_img @ z_txt.T                 # (N, N) logits


model = TinyDualEncoder()
images = torch.randn(4, 2, 64, 64)            # 4 slices, channels = T2W + ADC
token_ids = torch.randint(0, 1000, (4, 12))   # 4 texts, 12 token IDs each
logits = model(images, token_ids)
loss = (F.cross_entropy(logits, torch.arange(4)) + F.cross_entropy(logits.T, torch.arange(4))) / 2
print(logits.shape, round(model.logit_scale.exp().item(), 2), loss.item() > 0)  # (4, 4) 14.29 True
```

Notice: `logit_scale` starts at log(1/0.07), so `exp()` gives 14.29, which is CLIP's initial 1/τ.

### 5.5 Using a trained dual encoder

| Use | How it works | Metric ([Module 11](MODULE_11_EVALUATION_METRICS.md)) |
|---|---|---|
| **Image→text retrieval** | Encode one MRI and all candidate texts; rank texts by similarity | Recall@K |
| **Text→image retrieval** | Encode a query ("lesion in the transition zone"); rank all MRIs | Recall@K |
| **Zero-shot classification** | Encode prompts for each class ("prostate MRI with a suspicious focal lesion" / "prostate MRI without focal lesion"); predict the class whose prompt is most similar; use the similarity difference as a score | AUROC, macro-F1, sensitivity/specificity |
| **Linear probe** | Freeze the image encoder; train a small logistic-regression classifier on its embeddings | AUROC; measures how much useful information the embeddings hold |

---

## 6. Real project example: CLIP for prostate MRI

### 6.1 What is a "pair"?

In natural-image CLIP, a pair is one photo and its caption. For prostate MRI there are several reasonable choices, and **the choice is a research decision you must document**:

| Pair level | Image side | Text side | Trade-offs |
|---|---|---|---|
| **Study-level** | Whole 3D volume, or a stack/selection of slices | Text describing the whole study | Matches how reports are written. Needs a 3D or multi-slice image encoder. Fewest pairs (one per study). |
| **Slice-level** | One 2D axial slice | Text for the study, or text describing that slice | Many pairs, and 2D encoders work. But most slices don't show the lesion the text describes (noisy pairs), and slices from one patient are highly correlated. |
| **Lesion-level** | A crop around one annotated lesion | Text about that lesion (zone, size, PI-RADS) | Precise alignment. Needs lesion annotations. Negative (lesion-free) studies need a different strategy. |

**Channels:** T2W and ADC show complementary information ([Module 03](MODULE_03_MRI_FUNDAMENTALS.md)). A common choice is to stack co-registered T2W, ADC (and high-b DWI if available) as input channels. Whether ADC helps is a good ablation (Exercise A6).

Whatever the level, **splits must be by patient** ([Module 09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)). Slices of one patient must never appear in both training and test sets.

### 6.2 Where does the text come from? (B1, B2, B3)

**None of the public prostate MRI datasets we use (PI-CAI, PROSTATEx, PROSTATEx-2, PROMISE12, Prostate158) include free-text radiology reports.** That shapes the design:

- **B1 (annotation-derived text):** Build report-like templated sentences from structured fields, e.g. PI-CAI's `lesion_PIRADS`, `lesion_GS`, `psa`, `prostate_volume`, and lesion masks (zone, size). Our [synthetic generator](exercises/synthetic_prostate.py) does exactly this with `make_report()`, e.g.:
  > "Biparametric prostate MRI. Prostate volume 23.3 mL. 7 mm focal lesion in the left mid-gland peripheral zone, low T2 signal, with restricted diffusion. PI-RADS 3."
  
  This is synthetic, annotation-derived text, not a radiology report.
- **B2 (authentic de-identified reports):** Only after ethics/IRB approval and a data agreement. Students never handle identifiable patient data.
- **B3:** B1 pretraining, then B2 training. One research question: does B1 pretraining help when B2 data are limited?

**Risks of B1 text you must discuss in any write-up:**

1. **Label leakage.** If the text contains "PI-RADS 4" and you later evaluate whether the image embedding "predicts PI-RADS", the text supervision directly encoded the label. Be explicit about which fields went into the text and which are used for evaluation.
2. **Limited language diversity.** Templates use a handful of phrasings. A model trained on them may fail on real reports, which use varied wording, abbreviations, uncertainty ("possible", "cannot exclude"), and multiple findings.
3. **Duplicate texts.** Many negative studies produce nearly identical sentences. This causes the next problem.

### 6.3 False negatives in a batch

Standard CLIP assumes every off-diagonal pair is wrong. Suppose two different patients in the same batch both have the text "No focal lesion. PI-RADS 2." The loss then tells the model that image 2 must **not** match text 3, even though text 3 says the same thing as text 2. These are **false negatives**: pairs treated as negatives that are actually correct matches.

With templated text and imbalanced data (most studies negative), this happens often. Mitigations to explore:

| Mitigation | Idea |
|---|---|
| **Deduplication / batch sampling** | Avoid placing studies with identical text in the same batch |
| **Label-aware soft targets** | Spread the "correct answer" probability across all texts identical (or equivalent) to the true one |
| **Supervised-contrastive variants** | Treat all studies with the same label as positives |

Example of soft targets (verified code):

```python
import torch
import torch.nn.functional as F

texts = ["Focal lesion in the left peripheral zone. PI-RADS 4.",
         "No focal lesion. PI-RADS 2.",
         "No focal lesion. PI-RADS 2."]           # studies 2 and 3 have identical text

# Soft targets: an image may match every text that is identical to its own text.
same = torch.tensor([[a == b for b in texts] for a in texts], dtype=torch.float32)
soft_targets = same / same.sum(dim=1, keepdim=True)

for name, targets in [("hard", torch.arange(3)), ("soft", soft_targets)]:
    logits = torch.tensor([[9.0, 1.0, 1.0],
                           [1.0, 9.0, 9.0],      # image 2 matches texts 2 and 3 equally
                           [1.0, 9.0, 9.0]], requires_grad=True)
    F.cross_entropy(logits, targets).backward()
    print(name, logits.grad[1].numpy().round(3))  # how training would push image 2's scores
# hard [ 0.    -0.167  0.167]   -> pushes text 3's score DOWN for image 2 (wrong!)
# soft [ 0.    -0.     -0.   ] -> no pressure to separate identical texts
```

A gradient-descent step moves each logit *opposite* to its gradient. With hard targets, image 2 is pushed away from text 3 even though text 3 is identical to its own. With soft targets, that pressure disappears.

### 6.4 Research directions this enables

- **Zero-shot classification** of csPCa (ISUP ≥ 2) or PI-RADS ≥ 3 using text prompts, compared with a supervised baseline ([Module 10](MODULE_10_RESEARCH_METHODOLOGY.md)).
- **Retrieval:** "find studies similar to this one" or "find studies matching this description", evaluated with Recall@K.
- **Localization (exploratory):** compare a text embedding with **patch-level** image features (from a ViT's patch tokens or a CNN's feature map) to produce a similarity heat map, then compare it to lesion masks with Dice/IoU. This is a research idea, not a solved problem.

### 6.5 Related work to read

| Paper | Key idea relevant to us |
|---|---|
| **ConVIRT** (Zhang et al., 2020) | Contrastive image-text pretraining on medical images paired with report text. It came before CLIP and showed the idea works in radiology. |
| **CLIP** (Radford et al., 2021) | Scaled the idea to 400 million web image-text pairs. Introduced the learned temperature and zero-shot classification with prompts. |
| **MedCLIP** (Wang et al., 2022) | Decouples images and texts and uses medical knowledge to reduce **false negatives** (section 6.3). |
| **BiomedCLIP** (Zhang et al.) | Biomedical CLIP trained on figure-caption pairs from scientific papers. A Track A baseline and a possible Track B starting point. |

### 6.6 Status in the repository

- **[Implemented]:** experiment infrastructure Track B will rely on. Configs via `load_config` ([config.py](../../src/prostate_vlm/utils/config.py)), seeding via `seed_everything` ([seed.py](../../src/prostate_vlm/utils/seed.py)), and run tracking via `ExperimentRun` ([run.py](../../src/prostate_vlm/experiments/run.py)), which saves the resolved config, metrics, and results with a config hash and git commit.
- **[Planned]:** image/text encoders, the contrastive training loop, and retrieval evaluation. These are not in the codebase yet ([Module 12](MODULE_12_PROJECT_ARCHITECTURE.md)). Exercises A1–A4 are where you practise building them on synthetic data.

## 7. Visual explanation

**CLIP dual-encoder architecture:**

```mermaid
flowchart LR
    subgraph IMG["Image side"]
        mri["Prostate MRI slice or volume (T2W + ADC channels)"] --> ienc["Image encoder (CNN or ViT)"]
        ienc --> ih["Image features h_img (e.g. 512)"]
        ih --> iproj["Image projection (linear 512 to 256)"]
        iproj --> inorm["L2 normalize"]
    end
    subgraph TXT["Text side"]
        txt["Text: annotation-derived (B1) or de-identified report (B2)"] --> tok["Tokenizer"]
        tok --> tenc["Text encoder (transformer)"]
        tenc --> th["Text features h_txt (e.g. 768)"]
        th --> tproj["Text projection (linear 768 to 256)"]
        tproj --> tnorm["L2 normalize"]
    end
    inorm --> space["Shared embedding space"]
    tnorm --> space
    space --> sim["Cosine similarity matrix N x N, divided by temperature"]
    sim --> loss["Symmetric InfoNCE loss"]
```

*Caption: two separate encoders, two projection layers into the same 256-dimensional space, normalization, then a similarity matrix that feeds the contrastive loss.*

**Contrastive learning, one training step:**

```mermaid
flowchart TB
    batch["Batch of N studies: N images + N matching texts"] --> enc["Encode, project, normalize"]
    enc --> mat["N x N similarity matrix (diagonal = positive pairs)"]
    mat --> rows["Row softmax: each image picks its text"]
    mat --> cols["Column softmax: each text picks its image"]
    rows --> ce["Cross-entropy with targets 0..N-1"]
    cols --> ce
    ce --> back["Backpropagation updates both encoders, projections and temperature"]
    back --> effect["Diagonal similarities rise, off-diagonal similarities fall"]
```

*Caption: each step turns the similarity matrix into two classification problems and updates every learnable part, so that matching pairs move together and non-matching pairs move apart.*

The similarity-matrix picture in section 4.5 shows the same idea as a grid.

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "CLIP is a classifier." | CLIP learns embeddings. Classification is one *use* (zero-shot via prompts, or a linear probe). |
| "Cosine similarity 0.8 means 80% chance of cancer." | It is an uncalibrated similarity score, not a probability of anything clinical. |
| "Negatives are images without cancer." | In CLIP, "negative" means "a *different study's* text or image in the batch". It has nothing to do with disease status. |
| "Lower loss always means a better model." | Loss depends on τ and batch size. Compare retrieval and classification metrics on a held-out test set. |
| "Our templated sentences are radiology reports." | They are **annotation-derived text** (B1). Authentic reports (B2) require approval and differ greatly in language. |
| "More pairs from slicing every volume means more data." | Slices from one patient are correlated, and most don't show the described lesion. More pairs ≠ more independent evidence. |
| "If retrieval works on synthetic data, it will work on real MRI." | Synthetic data only tests whether the code is correct. Real performance must be measured on real, properly split data. |
| "Off-diagonal pairs are always wrong matches." | Identical or equivalent texts create false negatives (section 6.3). |

## 9. Hands-on exercise

All in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md):

| Exercise | What you do |
|---|---|
| **I4** | Implement cosine similarity in NumPy; check it against `torch.nn.functional.cosine_similarity` |
| **A1** | Build a basic dual encoder (small CNN for T2W+ADC slices, simple text encoder, projections, normalization) |
| **A2** | Implement the symmetric contrastive loss; test it on this module's toy example (must give 0.1019) |
| **A3** | Train a CLIP-style model on synthetic image/annotation-derived-text pairs |
| **A4** | Evaluate image→text and text→image retrieval with Recall@1/5/10, and think about duplicate texts |

**In-module activity (45 minutes):**

1. Do sections 5.1 Steps 1–8 **by hand** (calculator allowed) for row img2 and column txt2. Check against the tables.
2. Run the NumPy and PyTorch code. Change τ to 0.5 and to 0.05. Write down the loss each time and explain why it changes even though the embeddings did not.
3. Change txt2 to (2, 1, 0), identical to txt3. What happens to the loss and why? Connect your answer to section 6.3.

## 10. Knowledge check

Quick self-check:

1. Why does CLIP need both an image encoder and a text encoder, rather than one network?
2. In a batch of 64 pairs, how many negative pairs does each image have?
3. Why is a shared embedding space useful for retrieval?

Full set: [Knowledge checks → Module 08](KNOWLEDGE_CHECKS.md#module-08)

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [Learning Transferable Visual Models From Natural Language Supervision (CLIP, Radford et al., 2021)](https://arxiv.org/abs/2103.00020) | Read Sections 1 and 2.3, and Figure 3 (pseudocode of the loss, which matches section 5.3 here). Skim the zero-shot results. |
| [ConVIRT: Contrastive Learning of Medical Visual Representations from Paired Images and Text](https://arxiv.org/abs/2010.00747) | The medical precursor to CLIP. Note how image-report pairs from radiology were used. |
| [Representation Learning with Contrastive Predictive Coding (van den Oord et al., 2018)](https://arxiv.org/abs/1807.03748) | Origin of the InfoNCE name. Read Section 2.3 for the loss. The theory is optional. |
| [MedCLIP](https://arxiv.org/abs/2210.10163) | How false negatives are handled in medical contrastive learning. |
| [BiomedCLIP](https://arxiv.org/abs/2303.00915) | A biomedical dual encoder and its evaluation setup: a model for how Track A reports retrieval. |
| [Hugging Face CLIP documentation](https://huggingface.co/docs/transformers/model_doc/clip) | `CLIPModel`, `get_image_features`, `get_text_features`, `logit_scale` in real code. |
| [OpenCLIP](https://github.com/mlfoundations/open_clip) | Open-source CLIP training code (a dependency in our `ml` extra). Read the README's training section to see real-scale settings. |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Explain, without notes, the roles of the image encoder, text encoder, projection layers, normalization, and temperature.
- [ ] Compute cosine similarity by hand for two 3-D vectors.
- [ ] Reproduce the 3-pair toy example (similarity matrix, softmax, both loss directions, total = 0.1019).
- [ ] Explain why a lower loss at a smaller τ is not evidence of a better model.
- [ ] Describe study-, slice-, and lesion-level pairing and one trade-off of each.
- [ ] Explain Track B1, B2, and B3, and use "annotation-derived text" correctly.
- [ ] Explain false negatives and one mitigation.
- [ ] Complete Exercises I4 and A2 (A1, A3, A4 can follow during Stage 7 work).
- [ ] Score at least 7/9 on the [Module 08 knowledge check](KNOWLEDGE_CHECKS.md#module-08) and discuss the application question with a mentor.

---

← Previous: [Module 07 — Transformers and VLMs](MODULE_07_TRANSFORMERS_AND_VLMS.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 09 — Medical Image Datasets](MODULE_09_MEDICAL_IMAGE_DATASETS.md) →
