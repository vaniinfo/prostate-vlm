# Module 07 — Transformers and Vision-Language Models

| | |
|---|---|
| **Roadmap stage** | Stage 5: Vision-language models |
| **Estimated time** | 5 hours |
| **Prerequisites** | [Module 05](MODULE_05_MACHINE_LEARNING.md) (training, loss), [Module 06](MODULE_06_DEEP_LEARNING_AND_CNN.md) (layers, embeddings) |
| **Related exercises** | I5 (compare text embeddings); prepares for I4, A1–A4 in [Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md) |

---

## 1. What are we learning?

This module explains how computers turn **text** into numbers, and how the **transformer** architecture processes those numbers. It then shows how transformers became the core of **vision-language models (VLMs)**, which are models that handle both images and text.

By the end you should be able to:

1. Explain what **natural language processing (NLP)** is and what a **token** is.
2. Describe how a sentence of clinical text becomes a list of token IDs, and then a vector (a **text embedding**).
3. Compute a tiny **attention** example by hand and explain what attention does.
4. Explain how a **Vision Transformer (ViT)** treats an MRI slice as a sequence of patches.
5. Distinguish four families of models: **encoder-only**, **encoder-decoder**, **generative VLMs**, and **dual-encoder VLMs**.
6. Say which of these families Track A will evaluate, and what can go wrong with each.

## 2. Why does it matter to Prostate-VLM?

Prostate-VLM has two research tracks (see the [Student Onboarding Guide](STUDENT_ONBOARDING_GUIDE.md)):

- **Track A** evaluates *existing* medical VLMs on prostate MRI. You cannot design a fair evaluation unless you know what kind of model you are testing. A generative model that writes free text needs a very different evaluation than a dual-encoder model that outputs similarity scores.
- **Track B** builds a prostate-specific CLIP-like model. Its **text encoder** is almost certainly a transformer. Its image encoder may be a CNN ([Module 06](MODULE_06_DEEP_LEARNING_AND_CNN.md)) or a Vision Transformer.

Every model in our research space (BiomedCLIP, MedGemma, LLaVA-Med, CLIP itself) is built from the parts in this module.

## 3. Prerequisite knowledge

| You need | Where to get it |
|---|---|
| Vectors as lists of numbers; the dot product | [Module 05](MODULE_05_MACHINE_LEARNING.md), and the quick refresher below |
| Layers, weights, embeddings | [Module 06](MODULE_06_DEEP_LEARNING_AND_CNN.md) |
| Matrix multiplication (rows × columns) | Refresher below |
| Tensor shapes in PyTorch | [Module 04](MODULE_04_PYTHON_AND_PYTORCH.md) |

**Quick refresher: dot product.** For two vectors **a** = (1, 2) and **b** = (3, 4), the dot product is a·b = 1×3 + 2×4 = 11. A large dot product means the vectors "point in similar directions" (if their lengths are comparable).

**Quick refresher: matrix multiplication.** If **Q** has shape (3, 2) and **K**ᵀ has shape (2, 3), then **Q**·**K**ᵀ has shape (3, 3). Entry (i, j) is the dot product of row *i* of **Q** with row *j* of **K**. That is all the linear algebra this module needs.

**Softmax.** Softmax turns a list of scores into probabilities that are positive and sum to 1:

softmax(z)ᵢ = e^(zᵢ) / Σⱼ e^(zⱼ)

- *zᵢ* is the score of item *i*.
- *e* ≈ 2.718 is Euler's number.
- The sum Σⱼ runs over all items.

Example: scores (2, 1, 0) → e² = 7.39, e¹ = 2.72, e⁰ = 1 → total 11.11 → probabilities (0.665, 0.245, 0.090).

---

## 4. Conceptual explanation

### 4.1 What is NLP?

**Natural language processing (NLP)** is the field of getting computers to work with human language: classifying it, searching it, translating it, summarizing it, or generating it.

Radiology reports are natural language, and so is the shorter, templated text we can build from dataset annotations. In Prostate-VLM, NLP is how we turn text into numbers that can be compared with image numbers.

### 4.2 Tokens and tokenization

**Intuition:** Before a model can read a sentence, the sentence is chopped into pieces, like cutting a long word into syllables. Each piece gets a number from a fixed dictionary.

**Technical definition:** **Tokenization** splits text into **tokens** (units from a fixed **vocabulary**). Each token maps to an integer **token ID**. Modern models use **subword** tokenizers, such as **WordPiece** (used by BERT-family models) and **byte-pair encoding (BPE)** (used by CLIP and many generative models). Common words stay whole, and rare words are split into frequent fragments.

**In Prostate-VLM:** Medical words like "hypointense" or "transperineal" are rare in general-domain text, so a general tokenizer breaks them into many fragments. Biomedical tokenizers, such as the PubMedBERT tokenizer used by BiomedCLIP, were built from biomedical text and usually split these words less.

Illustrative example: a report-like templated sentence (annotation-derived text, not a real report) of the kind our [synthetic generator](exercises/synthetic_prostate.py) produces:

> "Focal lesion in the left peripheral zone, hypointense on ADC."

| Approach | Tokens (illustrative) |
|---|---|
| Word-level | `focal` `lesion` `in` `the` `left` `peripheral` `zone` `,` `hypointense` `on` `adc` `.` |
| Subword (WordPiece-style) | `focal` `lesion` `in` `the` `left` `peripheral` `zone` `,` `hypo` `##int` `##ense` `on` `ad` `##c` `.` |

> **Simplification alert:** The subword split above is *illustrative*, written by hand to show the idea (`##` marks "continuation of the previous word"). The exact split depends on each model's learned vocabulary. We could not download a real tokenizer when writing this module. To see a real split, run a Hugging Face tokenizer (Exercise I5 extension), e.g. `AutoTokenizer.from_pretrained(...).tokenize("hypointense")`, and compare it across models.

Why not just use whole words? Because of vocabulary size and unknown words. A word-level vocabulary would need every medical term, misspelling, and number ever written. Subwords keep the vocabulary to tens of thousands of entries while still representing any word.

### 4.3 From token IDs to vectors: embeddings

A token ID like `4321` is just a label. The model looks up a learned vector for it in an **embedding table**, which is a big matrix with one row per vocabulary entry.

**Intuition:** It is like a dictionary where, instead of a definition, each word has a list of numbers describing it.

**Technical definition:** An **embedding layer** is a matrix **E** of shape (vocabulary size, *d*). Token ID *t* is mapped to row **E**[*t*], a vector of length *d* (for example *d* = 768). These rows are learned during training.

A sentence of *n* tokens becomes a matrix of shape (*n*, *d*), one vector per token. The transformer then refines these vectors so that each one takes its **context** into account. For example, "lesion" in "no lesion" should end up represented differently than in "suspicious lesion".

### 4.4 A text embedding for the whole sentence

For retrieval and CLIP we want **one** vector per text, not one per token. Two common ways:

- **[CLS] pooling:** BERT-style models add a special `[CLS]` token at the start. Its final vector is used as the sentence summary.
- **Mean pooling:** average the final vectors of all tokens.
- (CLIP's original text encoder uses the final vector at the end-of-text token, which is the same idea in a different position.)

**In Prostate-VLM:** the text encoder produces one vector per text (per study, or per sentence). In [Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md) that vector is projected into the same space as the MRI image vector.

### 4.5 Attention: letting tokens look at each other

**Intuition:** When you read "the lesion in the left peripheral zone is *not* suspicious", you understand "suspicious" by paying attention to "not". **Attention** lets every token decide how much to "look at" every other token when updating its own meaning.

**Technical definition:** For each token, the model computes three vectors using learned weight matrices:

- **Query (q):** "what am I looking for?"
- **Key (k):** "what do I contain?"
- **Value (v):** "what information do I pass on if someone attends to me?"

The attention output is:

**Attention(Q, K, V) = softmax( Q·Kᵀ / √d ) · V**

| Symbol | Meaning |
|---|---|
| **Q** | Matrix of queries, shape (*n*, *d*): one row per token |
| **K** | Matrix of keys, shape (*n*, *d*) |
| **V** | Matrix of values, shape (*n*, *d_v*) |
| *n* | Number of tokens |
| *d* | Length of each query/key vector |
| Q·Kᵀ | (*n*, *n*) table of scores: how well each query matches each key |
| √d | Scaling factor that keeps scores from growing too large as *d* grows |
| softmax | Applied to each row, so each token's attention weights sum to 1 |

**In Prostate-VLM:** In a text encoder, attention is how "no" modifies "focal lesion", and how "left" attaches to "peripheral zone". In a Vision Transformer (section 4.7), attention lets one patch of the MRI relate to a distant patch, for example comparing left and right peripheral zones.

### 4.6 The transformer

A **transformer** (Vaswani et al., 2017) stacks identical **blocks**. Each block contains:

1. **Multi-head self-attention.** Several attention computations ("heads") run in parallel, each with its own Q/K/V weights, so different heads can learn different relationships.
2. **A feed-forward network.** A small two-layer neural network applied to each token separately.
3. **Residual connections and layer normalization.** These are tricks that make deep stacks trainable: "add the input back to the output" and "rescale the numbers to a stable range".

**Positional information.** Attention by itself does not know word order: "lesion not present" and "not lesion present" would look the same. So each token's embedding gets a **positional embedding** added, which encodes where it is in the sequence.

> **Simplification alert:** There are many positional schemes (fixed sinusoids in the original paper, learned position vectors in BERT and ViT, rotary embeddings in many modern LLMs). There are also variations in where layer normalization goes. And what each attention head "specializes in" is learned, not designed, so it is often hard to describe. The ideas above are the parts shared by all of them.

### 4.7 Vision Transformers: an image as a sequence of patches

**Intuition:** A transformer reads sequences. So cut the image into a grid of small squares (**patches**) and treat each patch like a "word".

**Technical definition:** A **Vision Transformer (ViT)** (Dosovitskiy et al., 2020) splits an image into non-overlapping *P*×*P* patches, flattens each patch into a vector, maps it with a learned linear layer to a *d*-dimensional **patch embedding**, adds positional embeddings, and processes the sequence with transformer blocks. A `[CLS]` token or average pooling gives one image embedding.

**In Prostate-VLM:** One synthetic T2W slice from our phantom is 64×64 pixels.

- With *P* = 16: (64/16) × (64/16) = 4 × 4 = **16 patches**.
- Each patch has 16 × 16 = **256 pixel values** per channel.
- If we stack T2W and ADC as two channels, each patch has 2 × 256 = **512 values** before the linear projection.

Real ViTs commonly use 224×224 inputs with 16×16 patches, which gives 14 × 14 = 196 patches.

### 4.8 Multimodal models

A **multimodal** model handles more than one type of data, here images and text. There are two big design choices:

- **Keep the encoders separate and compare their outputs** (dual encoders, e.g. CLIP). This is good for retrieval and classification by similarity.
- **Feed image information into a language model, which then generates text** (generative VLMs, e.g. LLaVA-Med, MedGemma). This is good for answering questions and writing descriptions.

Section 5.3 compares these in detail.

---

## 5. Technical explanation

### 5.1 Attention by hand: a 3-token example

We use 3 tokens and *d* = 2. To keep the arithmetic small, assume the learned weight matrices have already produced:

```
Q = K = [[1, 0],     # token 1, e.g. "focal"
         [0, 1],     # token 2, e.g. "lesion"
         [1, 1]]     # token 3, e.g. "PZ"

V =     [[1, 0],
         [0, 2],
         [1, 1]]
```

**Step 1: scores = Q·Kᵀ / √2** (√2 ≈ 1.414)

| | key 1 | key 2 | key 3 |
|---|---|---|---|
| query 1 | 1/1.414 = 0.707 | 0 | 0.707 |
| query 2 | 0 | 0.707 | 0.707 |
| query 3 | 0.707 | 0.707 | 2/1.414 = 1.414 |

**Step 2: softmax each row → attention weights**

Row 1: e^0.707 = 2.028, e^0 = 1, e^0.707 = 2.028; sum 5.056 → (0.401, 0.198, 0.401).

| | → token 1 | → token 2 | → token 3 |
|---|---|---|---|
| token 1 | 0.401 | 0.198 | 0.401 |
| token 2 | 0.198 | 0.401 | 0.401 |
| token 3 | 0.248 | 0.248 | 0.503 |

Each row sums to 1. Token 3 attends most to itself (0.503), because its query matches its own key best.

**Step 3: output = weights · V.** For token 1: 0.401×(1,0) + 0.198×(0,2) + 0.401×(1,1) = (0.802, 0.797).

| Token | New vector |
|---|---|
| 1 | (0.802, 0.797) |
| 2 | (0.599, 1.203) |
| 3 | (0.752, 1.000) |

Each token's new vector is a **weighted mix** of all tokens' values, which is how context flows between words.

Verify it yourself (runs with NumPy only):

```python
import numpy as np

Q = K = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
V = np.array([[1.0, 0.0], [0.0, 2.0], [1.0, 1.0]])

scores = Q @ K.T / np.sqrt(Q.shape[1])
weights = np.exp(scores) / np.exp(scores).sum(axis=1, keepdims=True)
out = weights @ V
print(np.round(weights, 3))
print(np.round(out, 3))   # [[0.802 0.797] [0.599 1.203] [0.752 1.   ]]
```

### 5.2 Tensor shapes in a real model

```python
import torch

# A Vision-Transformer-style patch split of one synthetic 2-channel slice (T2W + ADC).
x = torch.randn(1, 2, 64, 64)                      # (batch, channels, H, W)
patches = x.unfold(2, 16, 16).unfold(3, 16, 16)    # (1, 2, 4, 4, 16, 16)
patches = patches.permute(0, 2, 3, 1, 4, 5).reshape(1, 16, 2 * 16 * 16)
print(patches.shape)                               # torch.Size([1, 16, 512])

embed = torch.nn.Linear(512, 64)                   # patch embedding, d = 64
tokens = embed(patches)                            # (1, 16, 64)

attn = torch.nn.MultiheadAttention(embed_dim=64, num_heads=4, batch_first=True)
out, weights = attn(tokens, tokens, tokens)        # self-attention: Q, K, V from same tokens
print(out.shape, weights.shape)                    # (1, 16, 64) and (1, 16, 16)
```

The attention-weight matrix is 16 × 16: every patch has a weight for every other patch. (PyTorch averages the weights over the 4 heads by default.) For text, *n* would be the number of tokens instead of patches.

### 5.3 The four model families

| Family | What goes in | What comes out | Typical uses | Examples |
|---|---|---|---|---|
| **Encoder-only** | Text (or image) | One vector per token, pooled to a sentence vector | Classification, text embeddings, extracting terms from text | BERT, PubMedBERT (text) |
| **Encoder-decoder** | Input sequence (text, or image features) | Generated output sequence | Translation, summarization, report generation | T5-style models |
| **Generative VLM** | Image + text prompt | Free-text answer | Visual question answering (VQA), image description | LLaVA-Med, MedGemma |
| **Dual-encoder VLM** | Image **and/or** text, each encoded separately | One image vector, one text vector, and their similarity score | Image-text retrieval, zero-shot classification | CLIP, BiomedCLIP |

```mermaid
flowchart LR
    subgraph EO["Encoder-only"]
        t1["Clinical text"] --> e1["Transformer encoder"] --> v1["Sentence embedding"]
    end
    subgraph ED["Encoder-decoder"]
        t2["Input (text or image features)"] --> e2["Encoder"] --> d2["Decoder"] --> o2["Generated text"]
    end
    subgraph GV["Generative VLM"]
        i3["MRI slice"] --> ve3["Vision encoder"] --> pr3["Projector"] --> llm3["Large language model"]
        q3["Question: Is there a focal lesion?"] --> llm3 --> a3["Free-text answer"]
    end
    subgraph DE["Dual-encoder VLM"]
        i4["MRI slice"] --> ie4["Image encoder"] --> zi4["Image vector"]
        t4["Text"] --> te4["Text encoder"] --> zt4["Text vector"]
        zi4 --> s4["Cosine similarity"]
        zt4 --> s4
    end
```

*Caption: the four families differ in what they output. Dual encoders output vectors and similarity scores; generative models output text.*

**Key differences, in plain words:**

- An **encoder** reads everything at once and produces vectors. A **decoder** produces output one token at a time, each new token depending on the ones before it.
- A **generative VLM** connects a vision encoder (often a ViT) to a **large language model (LLM)** through a small "projector" network. The image becomes extra "tokens" that the LLM reads before the question.
- A **dual-encoder VLM** never generates text. It answers "how well does this image match this text?" with a number.

### 5.4 What Track A will evaluate, and the caveats

| Family | Example model | Possible Track A tests | Main caveats |
|---|---|---|---|
| Dual encoder | BiomedCLIP | Image-text retrieval (Recall@K), zero-shot classification with text prompts ("MRI with a suspicious lesion" vs "normal prostate MRI"), embedding quality via linear probes | Trained on 2D figures from biomedical papers, not prostate MRI studies. Requires slicing 3D volumes. Prompt wording changes results. |
| Generative VLM | MedGemma, LLaVA-Med | VQA ("Which zone contains the lesion?"), description quality, classification by parsing answers | **Hallucination**: fluent but false statements. Answers must be parsed into labels. Sensitive to prompt wording. MedGemma is **gated** on Hugging Face (you must accept its terms and use an access token, see [.env.example](../../.env.example)). Large models need significant GPU memory. |
| Encoder-only (text) | PubMedBERT-style | Embedding text; checking whether similar findings get similar vectors (Exercise I5) | Text only. Does not see images. |

**General caveats that apply to almost all existing models:**

1. **2D vs 3D.** Most VLMs accept 2D images. Prostate MRI is a 3D volume with several sequences. We must choose slices (which ones? the slice with the largest lesion? the middle slice?), and that choice becomes an experimental variable ([Module 10](MODULE_10_RESEARCH_METHODOLOGY.md)).
2. **Domain shift.** Training data rarely includes prostate MRI, so poor performance may reflect unfamiliar data, not an inability to learn.
3. **Sequence handling.** T2W and ADC are separate grayscale images. Models expecting 3-channel RGB images need a decision: repeat one sequence three times, or pack T2W/ADC/high-b DWI into three channels? Each choice must be documented.
4. **Licensing and access.** Check each model card's license and terms before use.
5. **Research only.** No result from these models is a diagnosis.

> **Simplification alert:** Model capabilities change quickly. Before evaluating any model, read its current model card and paper. Do not rely on this table for exact input sizes or supported tasks.

### 5.5 The transformer architecture diagram

```mermaid
flowchart TB
    inp["Input tokens (word pieces or image patches)"] --> emb["Token / patch embedding"]
    pos["Positional embedding"] --> add0(("+"))
    emb --> add0
    add0 --> ln1["Layer norm"]
    subgraph block["Transformer block (repeated N times)"]
        ln1 --> mha["Multi-head self-attention"]
        mha --> add1(("+ residual"))
        add1 --> ln2["Layer norm"]
        ln2 --> ffn["Feed-forward network"]
        ffn --> add2(("+ residual"))
    end
    add2 --> pool["Pooling: [CLS] token or mean"]
    pool --> out["One embedding vector"]
```

*Caption: a (pre-norm) transformer encoder. Embeddings plus positions pass through N identical blocks of attention and feed-forward layers, then are pooled to a single vector for retrieval or classification. The residual "+" adds each sub-layer's input back to its output.*

---

## 6. Real project example

**Track A scenario: evaluating BiomedCLIP for lesion-slice retrieval.**

1. Take one T2W slice per study, for example the slice with the largest annotated lesion (positive studies) or a mid-gland slice (negative studies).
2. Write text prompts such as "Axial T2-weighted prostate MRI with a focal lesion in the peripheral zone" and "Axial T2-weighted prostate MRI without focal lesion".
3. Encode the images with BiomedCLIP's ViT image encoder and the prompts with its PubMedBERT text encoder.
4. Compute similarities and evaluate classification (AUROC) and retrieval (Recall@K) with **patient-level** reporting ([Module 11](MODULE_11_EVALUATION_METRICS.md)).
5. Record every choice in the run configuration: slice selection, channel handling, prompt wording, preprocessing.

The repository does **not** yet contain model wrappers or evaluation code for this. Those are **[Planned]** (see [Module 12](MODULE_12_PROJECT_ARCHITECTURE.md)). What exists **[Implemented]** is the experiment infrastructure. A future evaluation script would save its configuration and results with `ExperimentRun` from [src/prostate_vlm/experiments/run.py](../../src/prostate_vlm/experiments/run.py), so that every prompt variant is traceable.

**Track B connection:** Track B has three planned stages:

- **B1:** train on **annotation-derived text**. These are report-like templated sentences built from structured labels such as zone, size, PI-RADS, and ISUP, like `make_report` in [synthetic_prostate.py](exercises/synthetic_prostate.py). They are *not* radiology reports.
- **B2:** train on authentic, de-identified radiology reports, only after ethics/IRB approval and a data agreement are in place.
- **B3:** pretrain with B1, then continue with B2.

In every stage, the text encoder tokenizes the text and produces one vector per text. [Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md) shows how that vector is trained to match the image vector.

## 7. Visual explanation

Two diagrams appear above: the **four model families** (section 5.3) and the **transformer architecture** (section 5.5). One more shows how a generative VLM handles a prostate question:

```mermaid
sequenceDiagram
    participant U as Researcher
    participant V as Vision encoder (ViT)
    participant P as Projector
    participant L as Language model
    U->>V: Axial T2W slice (2D)
    V->>P: Patch embeddings
    P->>L: Image tokens
    U->>L: Is there a focal lesion? Which zone?
    L-->>U: Free-text answer (must be checked against labels)
```

*Caption: a generative VLM turns image patches into tokens the language model can read. Its answer is text, which can be wrong (hallucinated) and must be compared against ground-truth labels.*

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "The model reads words like I do." | It reads token IDs mapped to learned vectors. Medical words are often split into fragments. |
| "Attention shows exactly why the model made its decision." | Attention weights are one internal signal among many. They are not a reliable explanation by themselves. |
| "A bigger, generative model is always better for our task." | For retrieval and classification, a dual encoder gives direct, measurable similarity scores. Generative output must be parsed and can hallucinate. |
| "A model trained on 'medical images' understands prostate MRI." | Most medical VLMs saw few or no prostate MRI studies, and mostly 2D images. Track A exists to *measure* this, not assume it. |
| "ViTs see the whole 3D MRI." | Standard ViTs take 2D images. 3D needs slicing, or a specialized 3D architecture. |
| "A transformer understands word order on its own." | Without positional embeddings, self-attention ignores order. |
| "If the generated text sounds professional, it is correct." | Fluency is not accuracy. Every claim must be checked against labels. |
| "Our templated sentences are radiology reports." | They are annotation-derived text (Track B1). Real reports (Track B2) are longer, more varied, and require approval to use. |

## 9. Hands-on exercise

- **Exercise I5: Compare two text embeddings** in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md). You embed synthetic annotation-derived texts with TF-IDF (a simple, non-neural baseline) and compare similarities. The optional extension uses a Hugging Face text model.

**In-module activity (30 minutes):**

1. Run the NumPy attention code in section 5.1. Change V's second row to `[0, 10]` and predict, before running, which token outputs change most.
2. Run the PyTorch code in section 5.2. Change the patch size to 8. How many patches are there now, and what is the attention-weight shape? (Work it out first: 64/8 = 8 patches per side.)
3. Write two sentences that mean the same thing but share few words (e.g., "restricted diffusion" vs "low ADC"). Write down whether you think a word-counting method (TF-IDF) would call them similar. Check your guess in Exercise I5.

## 10. Knowledge check

Quick self-check:

1. Why do subword tokenizers handle a rare word like "transperineal" without needing it in the vocabulary?
2. In attention, why does each row of the attention-weight matrix sum to 1?
3. Name one task a dual-encoder VLM is good at and one task it cannot do directly.

Full set: [Knowledge checks → Module 07](KNOWLEDGE_CHECKS.md#module-07)

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [The Illustrated Transformer (Jay Alammar)](https://jalammar.github.io/illustrated-transformer/) | The clearest visual walk-through of Q/K/V, multi-head attention, and the block structure. Read this first. |
| [Hugging Face LLM Course, Chapter 1](https://huggingface.co/learn/llm-course/chapter1/1) | Encoder vs decoder vs encoder-decoder models, tokenizers, and how to load models with `transformers`. |
| [Attention Is All You Need (Vaswani et al., 2017)](https://arxiv.org/abs/1706.03762) | The original transformer paper. Read the abstract, Figure 1, and Section 3.2 (attention). |
| [An Image is Worth 16x16 Words (Dosovitskiy et al., 2020)](https://arxiv.org/abs/2010.11929) | The ViT paper. Look at Figure 1 to see how images become patch sequences. |
| [BiomedCLIP (Zhang et al.)](https://arxiv.org/abs/2303.00915) and its [model card](https://huggingface.co/microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224) | A biomedical dual encoder (ViT image encoder + PubMedBERT text encoder) trained on figure-caption pairs from biomedical papers. A Track A candidate. |
| [LLaVA-Med (Li et al., 2023)](https://arxiv.org/abs/2306.00890) | How a generative biomedical VLM is built from a vision encoder plus an LLM. |
| [MedGemma Technical Report](https://arxiv.org/abs/2507.05201) and [model card](https://huggingface.co/google/medgemma-4b-it) | A recent generative medical VLM. Note the gated access and the intended-use statement. |
| [Hugging Face CLIP documentation](https://huggingface.co/docs/transformers/model_doc/clip) | How CLIP's two encoders are exposed in code. Useful preparation for Module 08. |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Explain tokenization and why subword tokens are used, using a medical word as an example.
- [ ] Reproduce the 3-token attention example and explain each step.
- [ ] Compute the number of ViT patches for a given image and patch size.
- [ ] Fill in the four-family comparison table from memory (inputs, outputs, uses).
- [ ] Name at least three caveats for evaluating existing VLMs on prostate MRI.
- [ ] Complete Exercise I5.
- [ ] Score at least 7/9 on the [Module 07 knowledge check](KNOWLEDGE_CHECKS.md#module-07) and discuss the application question with a mentor.

---

← Previous: [Module 06 — Deep Learning and CNNs](MODULE_06_DEEP_LEARNING_AND_CNN.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 08 — CLIP and Contrastive Learning](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md) →
