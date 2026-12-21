# Module 05 — Machine Learning Foundations

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| [Stage 3: Machine learning foundations](LEARNING_ROADMAP.md) | ~5 hours | [Module 04](MODULE_04_PYTHON_AND_PYTORCH.md); algebra (slopes of lines). **No calculus required.** | I1, I7 in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md) |

---

## 1. What are we learning?

How a computer **learns from examples** instead of following hand-written rules. You will learn the vocabulary every research paper assumes:

- **Dataset, features, labels**: what the model sees and what it should predict.
- **Model, training, loss, optimization**: how predictions improve.
- **Training / validation / test splits**: how we measure honestly.
- **Overfitting, underfitting, generalization**: why a model can look great and still fail.
- **Class imbalance**: why prostate cancer datasets need special care.
- **Supervised, unsupervised and self-supervised learning**: the bridge to CLIP.

The running example throughout this module is predicting **clinically significant prostate cancer (csPCa)** from **PSA density**.

## 2. Why does it matter to Prostate-VLM?

Both research tracks are machine learning experiments:

- **Track A** (evaluating existing medical VLMs) is *evaluation*: we measure how well already-trained models generalize to prostate MRI, data they mostly never saw during training. That requires clean train/validation/test discipline and an understanding of why performance can drop on new data.
- **Track B** (a prostate-specific CLIP) is *training*: an image encoder and a text encoder are optimized by gradient descent to minimize a loss ([Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)).

Every mistake in this module (data leakage, overfitting, ignoring imbalance) has appeared in published medical AI papers. Roberts et al. (2021), in the further-reading list, screened over 2,000 papers on COVID-19 imaging models. They concluded that none of the 62 studies they reviewed in detail produced a model of potential clinical use, mainly because of methodological flaws and biases like these.

## 3. Prerequisite knowledge

- [Module 04](MODULE_04_PYTHON_AND_PYTORCH.md): NumPy arrays, pandas DataFrames, running Python scripts.
- [Module 02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md): what PSA, PSA density and csPCa (ISUP Grade Group ≥ 2) mean.
- Algebra: the slope of a line, and plugging numbers into a formula. You do **not** need calculus. Where a derivative appears, we explain it as "the slope".

## 4. Conceptual explanation

### 4.1 Learning from examples

**Intuition:** A new radiology resident becomes skilled by reading thousands of cases *with the answers attached* (biopsy results), noticing patterns, and correcting their mistakes. Machine learning automates a very simplified version of this loop: guess → compare with the answer → adjust → repeat.

**Technical definition:** Supervised machine learning finds the parameters θ (theta: the adjustable numbers inside a model) of a function f_θ such that f_θ(x) ≈ y on example pairs (x, y). The goal is not to do well on *those* pairs, but on **new pairs from the same population**.

**In Prostate-VLM:** x might be a T2W+ADC volume (or just PSA density), and y might be "csPCa yes/no". In Track B, the "answer" is which report-like text belongs to which image.

### 4.2 The vocabulary

| Term | Meaning | Prostate example |
|---|---|---|
| **Dataset** | A collection of examples | 1,500 PI-CAI MRI cases |
| **Example / sample** | One unit of data | One patient's MRI study |
| **Feature** | An input the model uses | PSA density, or the pixel values of a T2W slice |
| **Label (target)** | The answer the model should predict | csPCa = 1 if ISUP ≥ 2 on pathology, else 0 |
| **Model** | A function with adjustable parameters | Logistic regression; a CNN |
| **Parameters (weights)** | The adjustable numbers | w and b below; millions in a CNN |
| **Training** | Adjusting parameters to reduce error on examples | Running gradient descent |
| **Loss** | One number measuring how wrong the predictions are | Binary cross-entropy |
| **Prediction** | The model's output for an input | "Probability of csPCa = 0.38" |

**Classification** predicts a category (csPCa yes/no; PI-RADS 1–5). **Regression** predicts a number (prostate volume in mL; a PSA value).

### 4.3 Three data splits

**Intuition:** A teacher who puts the *exact* homework problems on the final exam cannot tell who understood the material and who memorized it. So we keep three separate piles of examples:

| Split | Used for | Analogy |
|---|---|---|
| **Training set** (~60–80%) | Adjusting the parameters | Homework with answers |
| **Validation set** (~10–20%) | Choosing settings (learning rate, model size, when to stop) | Practice exams |
| **Test set** (~10–20%) | One final, honest measurement, used **once** at the end | The final exam |

If you look at test results and then change your model, the test set has become a validation set, and your reported number is now optimistic.

**In Prostate-VLM:** splits are made **per patient**, never per slice. The 16 slices of one patient are almost identical neighbours. If slice 9 is in training and slice 10 is in testing, the model is tested on something it has effectively already seen. This is called **data leakage**. Exercise I7 makes you measure it, and [Module 09](MODULE_09_MEDICAL_IMAGE_DATASETS.md) covers it in depth. The repository already reserves a `splits/` folder for saved split files (`ProjectPaths.splits` in [paths.py](../../src/prostate_vlm/utils/paths.py)). Saving splits to a file means every experiment uses identical patients.

### 4.4 Overfitting, underfitting and generalization

**Intuition:**
- **Underfitting**: the student who learned only "big PSA = cancer". The model is too simple to capture the pattern, so it is bad on training *and* test data.
- **Overfitting**: the student who memorized every homework answer, including the typos. Perfect on training data, poor on new data.
- **Generalization**: performing well on data the model has never seen, which is the only thing that matters.

**Technical definition:** Overfitting shows up as a growing **gap** between training performance and validation performance. Common remedies: more data, simpler models, **regularization** (penalties on large weights), **data augmentation** (random flips, crops and intensity changes of training images), and **early stopping** (stop training when the validation loss stops improving).

**In Prostate-VLM:** Medical datasets are small by deep learning standards. PI-CAI's 1,500 cases are tiny compared with the 400 million image-text pairs used to train the original CLIP. Overfitting is therefore the default risk, and it is a central reason to study pretrained models (Track A) and contrastive pretraining (Track B).

### 4.5 Class imbalance

**Intuition:** If only 28 out of 100 patients have csPCa, a "model" that always says "no cancer" is right 72% of the time, while being completely useless.

**Technical definition:** A dataset is **imbalanced** when classes have very different frequencies. In PI-CAI's public training set, 425 of 1,500 cases are csPCa-positive (≈ 28%); in our synthetic data, 16 of 60 (≈ 27%). Remedies:

| Remedy | What it does |
|---|---|
| **Stratified splitting** | Keeps the positive rate similar across train/val/test |
| **Class weighting** | Makes mistakes on the rare class count more in the loss |
| **Resampling** | Shows positive examples more often during training |
| **Appropriate metrics** | Report sensitivity, specificity, AUROC and AUPRC instead of accuracy alone ([Module 11](MODULE_11_EVALUATION_METRICS.md)) |

### 4.6 Supervised, unsupervised, self-supervised

| Type | Labels? | Example |
|---|---|---|
| **Supervised** | Human-provided labels | Predict csPCa from MRI using pathology labels |
| **Unsupervised** | None | Cluster patients by image texture without any labels |
| **Self-supervised** | Created automatically from the data itself | Learn by predicting which text belongs with which image |

CLIP ([Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)) is usually described as **self-supervised** or "naturally supervised". Nobody labels each image as "cancer"/"no cancer"; the *pairing* between an image and its text is the supervision signal. That is why image-text learning is attractive when expert labels are expensive.

## 5. Technical explanation

### 5.1 A model: logistic regression

Logistic regression is the simplest useful classifier and a building block of neural networks.

**Step 1: a weighted score.**

  z = w · x + b

- x: the input feature (here PSA density, in ng/mL per mL)
- w: the **weight**, how strongly x pushes the score up or down (learned)
- b: the **bias**, the baseline score when x = 0 (learned)
- z: the raw score, called a **logit**, which can be any real number

**Step 2: squash the score into a probability** with the **sigmoid** function:

  p = σ(z) = 1 / (1 + e^(−z))

- e ≈ 2.718 is Euler's number.
- σ(0) = 0.5; large positive z gives p close to 1; large negative z gives p close to 0.
- p is the model's estimated probability that the label is 1 (csPCa).

**Numeric example:** with w = 5 and b = −2.5, a patient with PSA density 0.40 gets z = 5 × 0.40 − 2.5 = −0.5, so p = 1 / (1 + e^0.5) ≈ 0.38. A patient with PSA density 0.10 gets z = −2.0 and p ≈ 0.12.

### 5.2 A loss: binary cross-entropy

We need one number that says how wrong the probabilities are. For one example with true label y (0 or 1) and predicted probability p:

  L = −[ y · ln(p) + (1 − y) · ln(1 − p) ]

- ln is the natural logarithm. ln(1) = 0, and ln of a small number is very negative.
- When y = 1, only the first term survives: L = −ln(p). When y = 0: L = −ln(1 − p).

| True label y | Predicted p | Loss | Interpretation |
|---|---|---|---|
| 1 | 0.9 | 0.105 | Confident and right: small loss |
| 1 | 0.1 | 2.303 | Confident and **wrong**: large loss |
| 0 | 0.2 | 0.223 | Fairly right |
| 0 | 0.8 | 1.609 | Fairly wrong |

The training loss is the **average** over all training examples. Cross-entropy punishes confident mistakes much more than hesitant ones, which pushes the model to be well calibrated.

### 5.3 Optimization: gradient descent without calculus

**Intuition:** You are standing on a foggy hillside and want to reach the valley floor (the lowest loss). You can't see the valley, but you can feel which way the ground slopes under your feet. So you take a step downhill, feel the slope again, and repeat. The **step size** matters: tiny steps take forever, and huge steps can overshoot the valley and land you higher up on the other side.

**Technical definition:** For each parameter, compute the **slope of the loss** with respect to that parameter. This is called the *gradient*, written ∂L/∂w ("how much L changes when w changes a tiny bit"). Then move the parameter a small step in the opposite direction:

  w ← w − η · ∂L/∂w

- w: the current parameter value. The arrow ← means "replace with".
- η (eta): the **learning rate**, i.e. the step size, chosen by you (a *hyperparameter*).
- ∂L/∂w: the slope. If it is positive, increasing w increases the loss, so we decrease w. If it is negative, we increase w.

PyTorch computes these slopes for you automatically, for millions of parameters ("autograd"). You never compute derivatives by hand in this project.

**A walk-through you can verify.** Fit one weight w so that y ≈ w · x on three points: (x, y) = (1, 2), (2, 4), (3, 6). The perfect answer is w = 2. Use the mean squared error loss L(w) = average of (w·x − y)². Its slope is the average of 2·x·(w·x − y). (You can check the formula numerically: nudge w by 0.001 and see how L changes.) Start at w = 0 with η = 0.1:

| Step | w | Loss L | Slope ∂L/∂w | Update |
|---|---|---|---|---|
| 0 | 0.0000 | 18.667 | −18.667 | w = 0 − 0.1 × (−18.667) = 1.8667 |
| 1 | 1.8667 | 0.0830 | −1.2444 | w = 1.8667 + 0.1244 = 1.9911 |
| 2 | 1.9911 | 0.0004 | −0.0830 | w = 1.9994 |
| 3 | 1.9994 | 0.0000 | −0.0055 | essentially converged to 2 |

Now try η = 0.25, which is too big. Starting from w = 0, the updates go 0 → 4.67 → −1.56 → 6.74 → …, and the loss *grows* (18.7 → 33.2 → 59.0 → 104.9). The steps overshoot the valley and the training **diverges**. Choosing the learning rate is one of the most common practical tasks in Track B.

### 5.4 Putting it together in PyTorch

This loop trains logistic regression on the synthetic metadata. Every neural network in this project is trained with the same four steps.

```python
import pandas as pd
import torch

torch.manual_seed(0)
meta = pd.read_csv("data/synthetic_onboarding/metadata.csv")
x = torch.tensor(meta["psa_density"].to_numpy(), dtype=torch.float32)
y = torch.tensor(meta["cspca"].to_numpy(), dtype=torch.float32)
x = (x - x.mean()) / x.std()                      # standardize the feature

w = torch.zeros(1, requires_grad=True)            # weight, starts at 0
b = torch.zeros(1, requires_grad=True)            # bias, starts at 0
optimizer = torch.optim.SGD([w, b], lr=0.5)       # lr is the step size (eta)
loss_fn = torch.nn.BCEWithLogitsLoss()            # sigmoid + binary cross-entropy

for epoch in range(201):
    logits = w * x + b                            # 1. predict
    loss = loss_fn(logits, y)                     # 2. measure the error
    optimizer.zero_grad()
    loss.backward()                               # 3. compute the slopes dL/dw, dL/db
    optimizer.step()                              # 4. take one downhill step
    if epoch % 50 == 0:
        print(f"epoch {epoch:3d}  loss {loss.item():.4f}  w {w.item():+.3f}  b {b.item():+.3f}")
```

Output (CPU, synthetic data generated with the default seed):

```text
epoch   0  loss 0.6931  w +0.089  b -0.117
epoch  50  loss 0.4994  w +0.929  b -1.133
...
epoch 200  loss 0.4993  w +0.960  b -1.160
```

The first loss is 0.6931 = ln 2, exactly what you get when every prediction is p = 0.5 (because w = b = 0). A loss that starts at ln 2 and decreases is a good sanity check for any binary classifier. Since the input was standardized, w = 0.96 means that one standard deviation of extra PSA density adds 0.96 to the logit.

> **Simplification alert:** here we trained on *all* 60 patients and never evaluated on held-out data, so we know nothing about generalization yet. Real experiments split by patient first (exercise I7), train only on the training split, tune on validation, and report on test. Also, an **epoch** normally means one pass through the training set in **mini-batches** (small random subsets, e.g. 16 examples); we used the whole dataset at once because it is tiny.

### 5.5 The same model in scikit-learn (exercise I1)

For classical models, [scikit-learn](https://scikit-learn.org/stable/modules/linear_model.html) does the loop for you:

```python
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

meta = pd.read_csv("data/synthetic_onboarding/metadata.csv")
X = meta[["psa_density"]]          # features: a table with one column
y = meta["cspca"]                  # labels: 0 or 1

model = make_pipeline(StandardScaler(), LogisticRegression())
model.fit(X, y)

for psad in (0.10, 0.20, 0.40):
    query = pd.DataFrame({"psa_density": [psad]})
    p = model.predict_proba(query)[0, 1]
    print(f"PSA density {psad:.2f} -> predicted probability {p:.2f}")
# 0.10 -> 0.12, 0.20 -> 0.18, 0.40 -> 0.38
```

scikit-learn's `LogisticRegression` includes mild **regularization** by default, a penalty that keeps weights small to reduce overfitting. That's why its numbers differ slightly from the PyTorch loop.

### 5.6 Handling imbalance in code

- **Stratified, patient-level splits:** `sklearn.model_selection.StratifiedGroupKFold` keeps every patient's data in one fold (`groups=patient_id`) *and* balances the positive rate ([cross-validation guide](https://scikit-learn.org/stable/modules/cross_validation.html)).
- **Class weights:** `torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor([n_neg / n_pos]))`. With 44 negatives and 16 positives, `pos_weight = 2.75`, so each positive counts 2.75× in the loss.

## 6. Real project example

**The research question (Track A flavour):** "Do image embeddings from a pretrained medical VLM predict csPCa *better than PSA density alone*?"

PSA density is a classic clinical baseline: it is cheap, available before any imaging AI, and reported in PI-CAI's `marksheet.csv` (column `psad`). A logistic regression on PSA density is therefore exactly the kind of **baseline** that any image-based model must beat to be interesting ([Module 10](MODULE_10_RESEARCH_METHODOLOGY.md)). If an image model can't beat it on the same patient-level test split, that is an important (and publishable) negative result.

When such an experiment runs, the repository's [ExperimentRun](../../src/prostate_vlm/experiments/run.py) records it. `log_metrics({"loss": ...}, step=epoch, split="train")` appends one line per epoch to `metrics.jsonl`, and `save_results(...)` writes final metrics. Its docstring asks callers to include the evaluation population and unit of analysis (for example `{"unit": "patient", "n": 120, ...}`), which encodes the patient-level discipline from §4.3 directly into the result files.

## 7. Visual explanation

**Basic neural network architecture.** Logistic regression is a network with *one* neuron. Stacking neurons into layers gives a neural network ([Module 06](MODULE_06_DEEP_LEARNING_AND_CNN.md)):

```mermaid
flowchart LR
    subgraph IN["Input layer (features)"]
        x1["x1: PSA density"]
        x2["x2: prostate volume"]
        x3["x3: mean lesion ADC"]
    end
    subgraph HID["Hidden layer (learned features)"]
        h1(("h1"))
        h2(("h2"))
        h3(("h3"))
        h4(("h4"))
    end
    subgraph OUT["Output layer"]
        outn["z = logit<br/>p = sigmoid(z)"]
    end
    x1 --> h1 & h2 & h3 & h4
    x2 --> h1 & h2 & h3 & h4
    x3 --> h1 & h2 & h3 & h4
    h1 & h2 & h3 & h4 --> outn
    outn --> L["Loss vs. label y<br/>(binary cross-entropy)"]
    L -. "gradients flow back,<br/>weights updated" .-> HID
```

*Caption: every arrow carries a learnable weight. The forward pass computes a prediction; the loss compares it with the label; the backward pass (dotted) adjusts every weight a little to reduce the loss.*

**The training loop** (identical for logistic regression, CNNs and CLIP):

```mermaid
flowchart LR
    A["Batch of examples"] --> B["1. Forward pass<br/>predictions"]
    B --> C["2. Loss<br/>compare with labels"]
    C --> D["3. Backward pass<br/>slopes for every weight"]
    D --> E["4. Optimizer step<br/>w = w - lr * slope"]
    E --> A
```

*Caption: the four steps from §5.4. Training is just this loop repeated many times.*

**Correct versus leaky splitting:**

```text
 Patient-level split (correct)            Slice-level random split (LEAKY)
 ┌────────── train ─────────┐ ┌─ test ─┐   train: P1-s3, P1-s4, P2-s7, P3-s1 ...
 │ P1(all 16 slices) P2 P3… │ │ P9 P10 │   test : P1-s5, P2-s8, P3-s2 ...
 └──────────────────────────┘ └────────┘   -> neighbouring slices of the SAME patient
                                               appear on both sides: inflated scores
```

*Caption: the unit of splitting must be the patient (strictly, the unit that makes examples independent).*

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "High training accuracy means a good model." | Only held-out (validation/test) performance shows generalization. |
| "Splitting the slices randomly is fine; they're different images." | Slices from one patient are highly correlated. Split by patient, or results are inflated by leakage. |
| "A 72%-accurate model must have learned something." | On a 28%-positive dataset, always predicting "negative" scores 72%. Compare against trivial baselines and use proper metrics ([Module 11](MODULE_11_EVALUATION_METRICS.md)). |
| "Machine learning needs calculus to use." | You need the *idea* of a slope. Libraries compute gradients automatically. |
| "A bigger learning rate trains faster." | Too large and training diverges (see §5.3). |
| "The model's probability is the patient's risk." | It's a model estimate for a research population. It may be poorly calibrated and is not a clinical risk score. |
| "We can tune on the test set once or twice." | Any decision informed by test results makes them optimistic. Use the validation set. |

## 9. Hands-on exercise

- **I1 — Build a simple binary classifier:** logistic regression on synthetic metadata with a proper patient-level train/test split.
- **I7 — Create a patient-level dataset split:** build a patient-level split, then deliberately create a slice-level split and measure how much leakage inflates the score.

Both are in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md).

**In-module activity (30 minutes):** Re-run the gradient-descent walk-through in §5.3 with a short NumPy loop, for η = 0.05, 0.1, 0.2 and 0.25. Plot the loss against the step number for each. At which learning rate does the loss stop decreasing steadily? (Hint: for this problem, any η above about 0.21 diverges, because each update multiplies the error by (1 − η · 2 · 14/3).)

## 10. Knowledge check

1. Why is the test set used only once, at the end?
2. A model has training AUROC 0.99 and validation AUROC 0.62. What is happening, and name two remedies.
3. In the update rule w ← w − η · ∂L/∂w, what happens if the slope is negative?

Full set: [Knowledge checks → Module 05](KNOWLEDGE_CHECKS.md#module-05)

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [Google Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course) | Linear and logistic regression, loss, gradient descent, and [overfitting](https://developers.google.com/machine-learning/crash-course/overfitting), with interactive exercises. |
| [3Blue1Brown: Neural networks](https://www.3blue1brown.com/topics/neural-networks) | Visual intuition for gradient descent and what "learning" means. Chapters 1–2 are enough for now. |
| [PyTorch: Optimizing model parameters](https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial.html) and [Autograd](https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html) | The official version of the training loop in §5.4. |
| [scikit-learn: cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html) | Train/validation/test, k-fold, and *group* splitting (sections on GroupKFold and StratifiedGroupKFold). |
| [Roberts et al., 2021, *Nature Machine Intelligence*](https://www.nature.com/articles/s42256-021-00307-0) | A sobering review of how leakage, bias and weak baselines undermined many medical imaging models. Read the abstract and the "recommendations" section. |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Define dataset, feature, label, model, parameter, loss and prediction, with a prostate MRI example for each.
- [ ] Explain the purpose of training, validation and test sets, and why splits must be per patient.
- [ ] Compute logistic-regression probabilities and binary cross-entropy for given numbers.
- [ ] Explain the gradient-descent update rule in words, and predict what too large a learning rate does.
- [ ] Recognize overfitting from training/validation curves and list remedies.
- [ ] Explain why accuracy misleads on imbalanced data and list two remedies.
- [ ] Distinguish supervised, unsupervised and self-supervised learning, and say where CLIP fits.
- [ ] Complete exercises I1 and I7 and the Module 05 knowledge checks.

---

← Previous: [Module 04 — Python and PyTorch](MODULE_04_PYTHON_AND_PYTORCH.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 06 — Deep Learning and CNNs](MODULE_06_DEEP_LEARNING_AND_CNN.md) →
