# Module 06 — Deep Learning and Convolutional Neural Networks

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| [Stage 4: Deep learning and computer vision](LEARNING_ROADMAP.md) | ~5 hours | [Module 04](MODULE_04_PYTHON_AND_PYTORCH.md), [Module 05](MODULE_05_MACHINE_LEARNING.md) | I2, I3, A5 in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md) |

---

## 1. What are we learning?

How neural networks turn raw MRI pixels into useful information:

- **Neurons, weights, biases, activation functions, layers**: the parts of a neural network.
- **Backpropagation**: how every weight learns, conceptually.
- **Convolution, filters, feature maps, stride, padding, pooling, receptive field**: why convolutional neural networks (CNNs) are good at images.
- **CNN architectures**: LeNet-style, ResNet, U-Net; 2D vs 3D vs 2.5D for MRI volumes.
- **Transfer learning**: reusing a network trained on other data.
- **Image embeddings**: the compact numerical summary of an image that CLIP is built on.

## 2. Why does it matter to Prostate-VLM?

- In **Track B**, the image half of our CLIP-style model is an **image encoder**: a CNN or a Vision Transformer ([Module 07](MODULE_07_TRANSFORMERS_AND_VLMS.md)) that maps an MRI to an **embedding**. Everything in [Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md) assumes you know what that embedding is and where it comes from.
- In **Track A**, we extract embeddings from existing pretrained medical models and test what they "know" about prostate MRI, for example with a *linear probe* (exercise A5).
- Choices such as **2D vs 3D**, **ImageNet vs medical pretraining**, and **which layer to take embeddings from** are real research variables in this project ([Module 10](MODULE_10_RESEARCH_METHODOLOGY.md)).

## 3. Prerequisite knowledge

- [Module 05](MODULE_05_MACHINE_LEARNING.md): logistic regression, loss, gradient descent, the training loop, overfitting.
- [Module 04](MODULE_04_PYTHON_AND_PYTORCH.md): tensors with shape `(N, C, H, W)`, `nn.Module`, forward pass.
- [Module 03](MODULE_03_MRI_FUNDAMENTALS.md): T2W vs ADC appearance, slices, anisotropic voxels.

## 4. Conceptual explanation

### 4.1 From one neuron to a network

**Intuition:** A single neuron is a tiny judge. It looks at a few numbers, weighs each by how much it cares about it, adds a personal bias, and then decides how strongly to "fire". A network is a committee of committees: early judges look at raw pixels, and later judges look at the opinions of earlier ones.

**Technical definition:** A neuron computes z = w₁x₁ + w₂x₂ + … + b, then applies a nonlinear **activation function** a = g(z). A **layer** is many neurons reading the same inputs. A **deep** network stacks many layers, and each layer's outputs become the next layer's inputs.

**Numeric example.** Inputs: x₁ = 0.40 (PSA density) and x₂ = 1.15 (mean lesion ADC, in units of 1000 × 10⁻⁶ mm²/s). Weights w₁ = 3.0, w₂ = −1.0, bias b = 0.5:

  z = 3.0 × 0.40 + (−1.0) × 1.15 + 0.5 = 1.20 − 1.15 + 0.5 = 0.55

| Activation | Formula | Output for z = 0.55 | Output for z = −0.80 |
|---|---|---|---|
| **ReLU** (rectified linear unit) | max(0, z) | 0.55 | 0 |
| **Sigmoid** | 1 / (1 + e^(−z)) | 0.634 | 0.310 |

(z = −0.80 comes from x = (0.10, 1.60): 0.30 − 1.60 + 0.5.) The negative weight on ADC means *lower* ADC pushes this neuron *up*, consistent with restricted diffusion in lesions.

**Why activations matter:** without a nonlinearity, stacking layers collapses into one big weighted sum, no more expressive than logistic regression. ReLU is the default inside networks; sigmoid is used at the output for probabilities.

### 4.2 Backpropagation (conceptually)

**Intuition:** After a wrong prediction, blame is passed backwards through the network. The output neuron asks, "which of my inputs pushed me the wrong way, and by how much?" Each of those neurons asks the same about *its* inputs, and so on back to the first layer. Every weight is then nudged in proportion to its share of the blame.

**Technical definition:** Backpropagation is an efficient way to compute ∂L/∂w for every weight by applying the chain rule layer by layer, from the output back to the input. The optimizer then applies w ← w − η · ∂L/∂w ([Module 05](MODULE_05_MACHINE_LEARNING.md)). In PyTorch, `loss.backward()` does all of it.

> **Simplification alert:** the "blame" story hides the calculus (the chain rule) and practical details such as vanishing gradients, normalization layers and adaptive optimizers like Adam. You can use deep learning productively without them for now; [CS231n](https://cs231n.github.io/) covers them properly when you are ready.

### 4.3 Why convolution for images?

**Intuition:** Imagine examining an MRI slice with a small magnifying glass that recognises exactly one pattern, say "bright on the left, dark on the right". You slide the glass over every position and write down how strongly the pattern matches at each spot. The result is a new image showing *where that pattern occurs*. A CNN learns dozens of such magnifying glasses (**filters**), and then applies new filters to *those* maps, building up from edges → textures → shapes → "lesion-like region".

**Technical definition:** A 2D convolution layer slides a small learnable **kernel** (filter), for example 3 × 3, across the input. At each position it computes the sum of element-wise products plus a bias. Each filter produces one output channel, called a **feature map**.

Two properties make this efficient for images:
- **Weight sharing:** the same 9 weights are reused at every position, so a pattern is detected wherever it appears.
- **Local connectivity:** each output depends only on a small neighbourhood, which matches how image structure works.

A fully connected layer on a 64 × 64 slice would need 4,096 weights *per neuron*; a 3 × 3 filter needs 9.

**In Prostate-VLM:** Early filters might respond to the boundary between the bright peripheral zone (PZ) and the darker transition zone (TZ) on T2W. Deeper filters might respond to "round dark spot inside a bright PZ", the visual pattern of many PZ lesions.

### 4.4 Embeddings

**Intuition:** An embedding is a numerical fingerprint: a short list of numbers summarising what the network noticed in an image. Similar images get similar fingerprints.

**Technical definition:** An image embedding is the vector produced by an intermediate layer of a network. Usually it is the output after the last convolutional block and a **global average pooling** step, just before the final classification layer. It is a point in a learned, high-dimensional space (e.g., 32, 512 or 768 dimensions) where geometry, such as distance or angle, reflects features useful for the training task.

**In Prostate-VLM:** Our image encoder will map each prostate MRI to an embedding vector, and our text encoder will map its report-like text to a vector of the same size. CLIP training ([Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)) pulls matching pairs together.

## 5. Technical explanation

### 5.1 A convolution, computed by hand

Take a 5 × 5 patch that mimics a T2W boundary: bright PZ tissue (intensity 7, in hundreds) on the left and darker TZ tissue (4) on the right. Apply a 3 × 3 **vertical-edge filter**:

```text
 Input patch (5x5)        Filter (3x3)         Output feature map (3x3)
 7 7 7 4 4                1  0 -1              0  9  9
 7 7 7 4 4                1  0 -1              0  9  9
 7 7 7 4 4        (*)     1  0 -1      =       0  9  9
 7 7 7 4 4
 7 7 7 4 4
```

How the top-left output is computed (the filter over columns 0–2):
each row gives 1×7 + 0×7 + (−1)×7 = 0, so three rows give **0**: no edge there.
Shift one column right (columns 1–3): each row gives 1×7 + 0×7 + (−1)×4 = 3, so three rows give **9**: a strong edge.
Columns 2–4 give 1×7 + 0×4 + (−1)×4 = 3 per row, so **9** again.

The output "lights up" exactly where the intensity changes from bright to dark. You can verify this with NumPy or PyTorch:

```python
import numpy as np
import torch
import torch.nn.functional as F

patch = np.array([[7, 7, 7, 4, 4]] * 5, dtype=float)
kernel = np.array([[1, 0, -1]] * 3, dtype=float)
out = F.conv2d(torch.tensor(patch)[None, None], torch.tensor(kernel)[None, None])
print(out[0, 0])   # [[0, 9, 9], [0, 9, 9], [0, 9, 9]]
```

> **Simplification alert:** deep learning "convolution" is, strictly, *cross-correlation*: the kernel is not flipped, unlike the mathematical definition. Since the kernel weights are learned, the difference doesn't matter in practice. Also, in a real CNN nobody hand-designs the kernel: training discovers useful kernels, and they rarely look this tidy.

### 5.2 Output size: stride and padding

- **Stride (s):** how many pixels the filter moves each step. A stride of 2 halves the output size.
- **Padding (p):** zeros added around the border, so that edge pixels get processed and the size can be preserved.

  output size = (n + 2p − k) / s + 1

Here n is the input size, k the kernel size, p the padding and s the stride. Check: n = 5, k = 3, p = 0, s = 1 gives (5 + 0 − 3)/1 + 1 = 3, matching §5.1. For a 64-pixel slice with k = 3, p = 1, s = 1: (64 + 2 − 3)/1 + 1 = 64, so the size is preserved. That is why `nn.Conv2d(..., kernel_size=3, padding=1)` is so common.

### 5.3 Pooling

Pooling shrinks a feature map by summarising each small window. This reduces computation and makes the network tolerant of small shifts.

```text
 Feature map (4x4)        2x2 max pool        2x2 average pool
 1 3 | 0 2                4  2                2.50  0.75
 4 2 | 1 0                2  7                1.25  4.75
 ----+----
 0 1 | 5 6
 2 2 | 7 1
```

Top-left window {1, 3, 4, 2}: max = 4, average = 2.5. Bottom-right window {5, 6, 7, 1}: max = 7, average = 4.75. **Global average pooling** averages each *entire* feature map down to one number, turning `(N, C, H, W)` into `(N, C)`. This is how a CNN produces a fixed-size embedding.

### 5.4 Receptive field

The **receptive field** of a neuron is the region of the *input* image that can influence it. One 3 × 3 convolution sees 3 × 3 pixels; two stacked see 5 × 5. Pooling enlarges it quickly. For the network in §5.5, the last convolution's receptive field is 18 × 18 pixels (18 mm at 1 mm spacing), and global average pooling then combines information from the whole slice. Deep networks need large receptive fields to judge *context*, for example whether a dark spot lies inside the PZ or outside the gland.

### 5.5 A tiny CNN on synthetic slices, layer by layer

This network takes T2W and ADC as two input **channels** and produces one logit per slice ("does this slice contain a lesion?"). It is the model behind exercise I2.

```python
import numpy as np
import torch
from torch import nn


class SliceCNN(nn.Module):
    """Tiny 2D CNN: (N, 2, 64, 64) T2W+ADC slices -> one logit per slice."""

    def __init__(self, in_channels: int = 2, embed_dim: int = 32) -> None:
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(in_channels, 8, kernel_size=3, padding=1),   # (N, 8, 64, 64)
            nn.ReLU(),
            nn.MaxPool2d(2),                                       # (N, 8, 32, 32)
            nn.Conv2d(8, 16, kernel_size=3, padding=1),            # (N, 16, 32, 32)
            nn.ReLU(),
            nn.MaxPool2d(2),                                       # (N, 16, 16, 16)
            nn.Conv2d(16, embed_dim, kernel_size=3, padding=1),    # (N, 32, 16, 16)
            nn.ReLU(),
            nn.AdaptiveAvgPool2d(1),                               # (N, 32, 1, 1)
            nn.Flatten(),                                          # (N, 32)  <- embedding
        )
        self.classifier = nn.Linear(embed_dim, 1)                  # (N, 1)   <- logit

    def embed(self, x: torch.Tensor) -> torch.Tensor:
        return self.features(x)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.classifier(self.embed(x))


with np.load("data/synthetic_onboarding/volumes/SYN-0003.npz") as data:
    t2w, adc = data["t2w"], data["adc"]


def zscore(v: np.ndarray) -> np.ndarray:
    return (v - v.mean()) / (v.std() + 1e-8)


volume = np.stack([zscore(t2w), zscore(adc)])          # (2, 16, 64, 64) = (C, D, H, W)
slices = torch.from_numpy(volume).permute(1, 0, 2, 3)  # (16, 2, 64, 64) = (N, C, H, W)

torch.manual_seed(0)
model = SliceCNN()
x = slices
for layer in model.features:
    x = layer(x)
    print(f"{layer.__class__.__name__:<18} -> {tuple(x.shape)}")
print("logits:", tuple(model(slices).shape))                   # (16, 1)
print("parameters:", sum(p.numel() for p in model.parameters()))  # 5993

with torch.no_grad():
    embeddings = model.embed(slices)
print(embeddings.shape)                                         # torch.Size([16, 32])
```

Output:

```text
Conv2d             -> (16, 8, 64, 64)
ReLU               -> (16, 8, 64, 64)
MaxPool2d          -> (16, 8, 32, 32)
Conv2d             -> (16, 16, 32, 32)
ReLU               -> (16, 16, 32, 32)
MaxPool2d          -> (16, 16, 16, 16)
Conv2d             -> (16, 32, 16, 16)
ReLU               -> (16, 32, 16, 16)
AdaptiveAvgPool2d  -> (16, 32, 1, 1)
Flatten            -> (16, 32)
logits: (16, 1)
parameters: 5993
```

Notice the pattern that almost all CNNs share: **spatial size shrinks (64 → 32 → 16 → 1) while channels grow (2 → 8 → 16 → 32)**. The network trades "where" for "what". `model.embed(...)` returns the 32-number embedding for each slice. That is exercise I3: train the model (I2), then extract and visualise these embeddings.

**Parameter count, checked by hand:** a `Conv2d(2, 8, 3)` has 8 filters × (2 channels × 3 × 3 weights) + 8 biases = 152 parameters. The layers contribute 152 + 1,168 + 4,640 + 33 = 5,993.

### 5.6 Seeing feature maps

Apply hand-made vertical and horizontal edge filters to a real synthetic slice:

```python
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn.functional as F

with np.load("data/synthetic_onboarding/volumes/SYN-0003.npz") as data:
    t2w_slice = torch.from_numpy(data["t2w"][10])                     # (64, 64)

vertical_edge = torch.tensor([[1.0, 0.0, -1.0]] * 3)
horizontal_edge = vertical_edge.T.contiguous()
filters = torch.stack([vertical_edge, horizontal_edge]).unsqueeze(1)  # (C_out=2, C_in=1, 3, 3)

feature_maps = F.conv2d(t2w_slice[None, None], filters, padding=1)    # (1, 2, 64, 64)

fig, axes = plt.subplots(1, 3, figsize=(12, 4))
axes[0].imshow(t2w_slice, cmap="gray")
axes[0].set_title("T2W slice")
axes[1].imshow(feature_maps[0, 0].abs(), cmap="gray")
axes[1].set_title("|vertical-edge feature map|")
axes[2].imshow(feature_maps[0, 1].abs(), cmap="gray")
axes[2].set_title("|horizontal-edge feature map|")
for ax in axes:
    ax.axis("off")
plt.show()
```

The edge maps outline the gland, the PZ/TZ boundary and the lesion. You will also see bright lines along the image **border**: zero padding creates an artificial "edge" between the image and the zeros. Padding artifacts like this are worth knowing about when you inspect learned feature maps.

### 5.7 Architectures you will meet

| Architecture | Key idea | Where it matters here |
|---|---|---|
| **LeNet-style CNN** (1990s) | conv → pool → conv → pool → fully connected | Like our `SliceCNN`: good for learning, too small for research |
| **ResNet** ([He et al., 2015](https://arxiv.org/abs/1512.03385)) | **Skip connections**: each block learns a *change* to its input (output = x + F(x)), which makes very deep networks trainable | Common image encoder in CLIP variants and medical models |
| **U-Net** ([Ronneberger et al., 2015](https://arxiv.org/abs/1505.04597)) | Encoder shrinks the image, decoder expands it back, with skip connections between them, giving a prediction for every pixel | Standard for **segmentation** (gland, zones, lesions); relevant to localization |
| **Vision Transformer (ViT)** | Splits the image into patches and uses attention instead of convolution | Covered in [Module 07](MODULE_07_TRANSFORMERS_AND_VLMS.md); the image encoder of many CLIP models |

### 5.8 2D, 3D or 2.5D for MRI volumes?

An MRI study is a 3D volume, but most pretrained vision models are 2D. This is a genuine design decision for Prostate-VLM:

| Approach | Input | Pros | Cons |
|---|---|---|---|
| **2D** | One slice `(N, C, H, W)` | Fast; can reuse 2D pretrained models (ImageNet, BiomedCLIP) | Ignores context between slices; the patient-level label must be aggregated from slices |
| **2.5D** | Neighbouring slices stacked as channels, e.g. slices k−1, k, k+1 → C = 3 | Some 3D context at 2D cost; neatly fits 3-channel pretrained models | Context limited to a few slices |
| **3D** | Whole volume `(N, C, D, H, W)` with `nn.Conv3d` | Uses the full anatomy; natural for patient-level labels | More memory and computation; fewer pretrained models; small datasets overfit |

MRI **anisotropy** complicates 3D: with 3.0 mm slices and 0.5–1.0 mm pixels, a 3 × 3 × 3 kernel covers very different physical distances along each axis. Pipelines often **resample** volumes to a common spacing first ([Module 09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)). Many existing medical VLMs (Track A) accept only 2D images, so we must decide which slices to show them. That choice itself affects the results and must be documented.

### 5.9 Transfer learning

**Intuition:** A radiologist who already reads chest CT learns prostate MRI much faster than a complete beginner, because the general skills (anatomy, contrast, noise, artifacts) carry over.

**Technical definition:** **Transfer learning** initialises a model with weights **pretrained** on a large source dataset, then either:
- **Feature extraction / linear probe:** freezes the pretrained encoder, computes embeddings, and trains only a small classifier on top. This is cheap, robust on small datasets, and measures *what the embeddings already contain*.
- **Fine-tuning:** continues training some or all pretrained weights on the target data. This is more powerful but can overfit small datasets.

**Where pretrained weights come from:**

| Source | Data | Note |
|---|---|---|
| ImageNet (via [torchvision models](https://docs.pytorch.org/vision/stable/models.html)) | ~1.2 million everyday colour photos (1,000-class benchmark) | Huge **domain shift** to grayscale MRI; still a surprisingly useful start |
| [RadImageNet](https://github.com/BMEII-AI/RadImageNet) | Radiology images (CT, MRI, ultrasound) | Medical-domain pretraining for 2D CNNs |
| Medical VLM image encoders, e.g. [BiomedCLIP](https://arxiv.org/abs/2303.00915) | Image-text pairs from biomedical publications | Embeddings aligned with text; a key Track A candidate |

**Domain shift** is the difference between the data a model was trained on and the data it is used on. A practical detail: ImageNet models expect 3 input channels, while MRI slices have 1. Common fixes are repeating the grayscale slice 3 times, or the 2.5D trick of using 3 neighbouring slices.

**In Prostate-VLM:** Exercise A5 compares a *randomly initialised* encoder with a *trained* one using a linear probe, a miniature version of the research question "how much does (medical) pretraining help on prostate MRI?"

## 6. Real project example

**Research question (Track A):** *"Do the image embeddings of a general biomedical VLM separate csPCa-positive from negative prostate MRI slices better than ImageNet embeddings?"*

A sketch of the experiment, using only ideas from this module:

1. Choose slices: for example, the axial T2W slice through the largest lesion for positive cases, and a matched mid-gland slice for negative cases. Document this rule.
2. Pass each slice through the frozen image encoder and save the embeddings (`(N, 512)` for example).
3. Train a logistic-regression **linear probe** on the training patients' embeddings; evaluate AUROC on test patients ([Module 11](MODULE_11_EVALUATION_METRICS.md)).
4. Repeat with ImageNet-pretrained ResNet embeddings and with random-init embeddings as baselines.
5. Record everything with `ExperimentRun` ([run.py](../../src/prostate_vlm/experiments/run.py)): the config (encoder name, slice rule, seed), per-split metrics, and `results.json` stating `"unit": "patient"` and `n`.

The repository today provides the experiment-tracking, config and seeding parts ([Module 12](MODULE_12_PROJECT_ARCHITECTURE.md)). Image encoders, a model registry and embedding extraction are **[Planned]** ("Phases 3–4: deep learning" in [pyproject.toml](../../pyproject.toml)), with `torch`, `monai`, `transformers` and `open_clip_torch` already listed in the `ml` extra.

## 7. Visual explanation

**CNN feature extraction:**

```mermaid
flowchart LR
    I["Input slice<br/>T2W + ADC<br/>(N, 2, 64, 64)"] --> C1["Conv 3x3 + ReLU<br/>edges, intensity steps<br/>(N, 8, 64, 64)"]
    C1 --> P1["Max pool 2x2<br/>(N, 8, 32, 32)"]
    P1 --> C2["Conv 3x3 + ReLU<br/>textures, boundaries<br/>(N, 16, 32, 32)"]
    C2 --> P2["Max pool 2x2<br/>(N, 16, 16, 16)"]
    P2 --> C3["Conv 3x3 + ReLU<br/>parts: 'dark blob in bright zone'<br/>(N, 32, 16, 16)"]
    C3 --> G["Global average pool<br/>(N, 32)"]
    G --> E(["Image embedding<br/>32 numbers per slice"])
    E --> H["Linear head -> logit<br/>(classification)"]
    E --> J["Projection -> shared space<br/>(CLIP, Module 08)"]
```

*Caption: spatial resolution shrinks while the number of feature channels grows. The embedding is the reusable summary; a task-specific "head" sits on top. The feature descriptions ("edges", "textures") are typical interpretations, not guarantees about what each filter learns.*

**Transfer learning options:**

```mermaid
flowchart TB
    PT["Encoder pretrained on large data<br/>(ImageNet / RadImageNet / BiomedCLIP)"] --> FE["Freeze encoder<br/>extract embeddings"]
    PT --> FT["Fine-tune encoder<br/>on prostate MRI"]
    FE --> LP["Train small linear probe<br/>cheap, measures what embeddings know"]
    FT --> FM["Adapted model<br/>more powerful, risk of overfitting"]
```

*Caption: the two standard ways to reuse a pretrained network. Track A relies heavily on the frozen-encoder path.*

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "Each filter is designed by a programmer." | Filters are learned from data. Hand-made edge filters (like §5.1) just illustrate the operation. |
| "Deeper networks are always better." | On small medical datasets, deeper networks overfit easily. Skip connections and pretraining help, but data size limits what works. |
| "An embedding dimension means something specific, like 'dimension 7 = lesion size'." | Individual dimensions usually have no clean meaning; information is spread across many dimensions. Distances and directions are what matter. |
| "A 3D CNN is automatically better for MRI." | It uses more context but costs more memory, has fewer pretrained options and can overfit. It is an empirical question. |
| "ImageNet pretraining is useless for MRI because the images are so different." | Low-level features (edges, textures) transfer surprisingly well. Whether medical pretraining is *better* is exactly what we test. |
| "The CNN 'sees' the cancer the way a radiologist does." | CNNs can rely on shortcuts (scanner artifacts, text burned into images, center-specific intensities). Always check with controls and visualisations. |

## 9. Hands-on exercise

- **I2 — Train a small CNN on a permitted demonstration dataset:** train `SliceCNN`-style models on synthetic slices with a patient-level split.
- **I3 — Extract image embeddings:** take `model.embed(...)` outputs and visualise them (e.g., a 2D PCA scatter coloured by lesion status).
- **A5 — Compare pretrained and fine-tuned embeddings:** linear probe on random-init versus trained encoder embeddings.

All three are in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md).

**In-module activity (20 minutes):** Using the output-size formula, predict the output shape of `nn.Conv2d(2, 8, kernel_size=5, stride=2, padding=2)` applied to a `(4, 2, 64, 64)` tensor, and its parameter count. Then check both in PyTorch. (Expected: `(4, 8, 32, 32)` and 8 × (2 × 5 × 5) + 8 = 408.)

## 10. Knowledge check

1. Why does a 3 × 3 convolution layer need far fewer parameters than a fully connected layer on the same image?
2. What does global average pooling do to a tensor of shape `(N, 32, 16, 16)`, and why is that useful?
3. Give one argument for and one against using a 3D CNN on prostate MRI with 3 mm slices.

Full set: [Knowledge checks → Module 06](KNOWLEDGE_CHECKS.md#module-06)

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [CS231n: Convolutional Neural Networks](https://cs231n.github.io/convolutional-networks/) | The standard written explanation of convolution, stride, padding, pooling and common architectures. Read "Architecture Overview" and "ConvNet Layers". |
| [3Blue1Brown: Neural networks](https://www.3blue1brown.com/topics/neural-networks) | Visual intuition for layers, weights and backpropagation (chapters 1–4). |
| [PyTorch: Training a classifier](https://docs.pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html) | A complete small CNN training example on CIFAR-10. Compare it with exercise I2. |
| [torch.nn.Conv2d documentation](https://docs.pytorch.org/docs/stable/generated/torch.nn.Conv2d.html) | Exact meaning of `in_channels`, `out_channels`, `kernel_size`, `stride`, `padding`, and the output-shape formula. |
| [He et al., 2015 — ResNet](https://arxiv.org/abs/1512.03385) | Skip connections. Read the abstract and look at Figure 2. |
| [Ronneberger et al., 2015 — U-Net](https://arxiv.org/abs/1505.04597) | The encoder-decoder architecture behind most medical segmentation. Read the abstract and Figure 1. |
| [MONAI tutorials](https://github.com/Project-MONAI/tutorials) | Medical-imaging deep learning recipes (2D/3D classification and segmentation) using the MONAI library in our `ml` extra. |
| [RadImageNet](https://github.com/BMEII-AI/RadImageNet) | An example of radiology-specific pretrained weights; skim the README to see what medical pretraining looks like. |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Compute a neuron's output with ReLU and sigmoid activations for given inputs, weights and bias.
- [ ] Explain backpropagation in words and say which PyTorch call performs it.
- [ ] Compute a small convolution and a max/average pooling by hand, and verify with PyTorch.
- [ ] Use the output-size formula with stride and padding.
- [ ] Trace tensor shapes through a small CNN and explain the "shrink space, grow channels" pattern.
- [ ] Define an image embedding and extract one from a model.
- [ ] Compare 2D, 2.5D and 3D approaches for MRI volumes.
- [ ] Explain transfer learning, linear probing versus fine-tuning, and domain shift.
- [ ] Complete exercises I2, I3 (and later A5) and the Module 06 knowledge checks.

---

← Previous: [Module 05 — Machine Learning](MODULE_05_MACHINE_LEARNING.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 07 — Transformers and VLMs](MODULE_07_TRANSFORMERS_AND_VLMS.md) →
