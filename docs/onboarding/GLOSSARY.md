# Glossary

Plain-language definitions of terms used in the Prostate-VLM onboarding program. Each entry names the module where the term is taught properly. Definitions here are short and occasionally simplified; the modules give the full picture.

Jump to: [A](#a) · [B](#b) · [C](#c) · [D](#d) · [E](#e) · [F](#f) · [G](#g) · [H](#h) · [I](#i) · [K](#k) · [L](#l) · [M](#m) · [N](#n) · [O](#o) · [P](#p) · [R](#r) · [S](#s) · [T](#t) · [U](#u) · [V](#v) · [W](#w) · [Z](#z)

---

## A

**Ablation study:** An experiment that removes or changes one component (e.g., drop the ADC input) to measure how much that component contributes. → [M10](MODULE_10_RESEARCH_METHODOLOGY.md)

**Accuracy:** Fraction of all predictions that are correct. Misleading when classes are imbalanced. → [M11](MODULE_11_EVALUATION_METRICS.md)

**Activation function:** A simple non-linear function (e.g., ReLU, sigmoid) applied after a layer's weighted sum. Without it, stacked layers would collapse into one linear map. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**ADC (apparent diffusion coefficient) map:** An image computed from DWI at two or more b-values. Each voxel holds a number describing how freely water diffuses there. Densely cellular tumors often have *low* ADC (they look dark). → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**AFMS (anterior fibromuscular stroma):** A non-glandular band of muscle and fibrous tissue at the front of the prostate. → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

**Affine (matrix):** In NIfTI files, a 4×4 matrix mapping voxel indices to physical positions in millimetres. → [M04](MODULE_04_PYTHON_AND_PYTORCH.md), [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

**Anisotropic voxels:** Voxels whose sides are not all equal, e.g., 0.5 × 0.5 mm in-plane but 3 mm slice thickness. Typical of prostate MRI. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**Annotation:** A human- or AI-produced label attached to data: a segmentation mask, a lesion point, a grade. Its quality and origin (expert vs AI-derived) matter. → [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

**Annotation-derived text (Track B1):** Sentences generated from structured labels (zone, size, PI-RADS, ISUP). Not real radiology reports, and must never be called that. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), [Onboarding guide](STUDENT_ONBOARDING_GUIDE.md)

**Attention:** A mechanism by which each token computes a weighted mix of information from other tokens, with weights based on how relevant they are to each other. → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

**AUPRC (area under the precision–recall curve):** A threshold-free summary of precision vs recall. Its "chance" level equals the prevalence of positives. → [M11](MODULE_11_EVALUATION_METRICS.md)

**AUROC (area under the receiver operating characteristic curve):** The probability that a randomly chosen positive case is scored higher than a randomly chosen negative case. 0.5 = chance, 1.0 = perfect ranking. → [M11](MODULE_11_EVALUATION_METRICS.md)

## B

**b-value:** A DWI acquisition setting (in s/mm²) controlling how strongly the image is sensitized to water diffusion. "High-b" images make restricted-diffusion regions stand out. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**Backpropagation:** The algorithm that computes how much each weight contributed to the loss, so gradient descent can update it. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**Baseline:** A simple or existing method that a new method is compared against. Without a baseline, a number has no meaning. → [M10](MODULE_10_RESEARCH_METHODOLOGY.md), [M14](MODULE_14_BASELINES_AND_EVALUATION.md)

**Batch:** A group of examples processed together in one training step. In CLIP, the other pairs in the batch serve as negatives. → [M05](MODULE_05_MACHINE_LEARNING.md), [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Bias (in a neuron):** A learnable number added to a neuron's weighted sum. Not the same as statistical bias or dataset bias. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**Biopsy:** Removal of small tissue samples (usually with needles for the prostate) to be examined under a microscope. → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

**Bootstrap:** Estimating uncertainty by repeatedly resampling the test set with replacement and recomputing the metric. → [M10](MODULE_10_RESEARCH_METHODOLOGY.md), [M11](MODULE_11_EVALUATION_METRICS.md), [M15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

**BPH (benign prostatic hyperplasia):** Non-cancerous enlargement of the prostate, arising mainly in the transition zone. → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

**bpMRI (biparametric MRI):** Prostate MRI using T2W and DWI/ADC only, without DCE. PI-CAI's public data is bpMRI. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**Branch (Git):** An independent line of commits, used to develop a change without disturbing `main`. → [M13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)

## C

**Checkpoint:** A saved snapshot of a model's weights (and often optimizer state) during or after training. → [M13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)

**Class imbalance:** When one label is much rarer than another (e.g., ~28% csPCa-positive cases in PI-CAI). → [M05](MODULE_05_MACHINE_LEARNING.md)

**Classification:** Predicting a category (e.g., csPCa yes/no). → [M05](MODULE_05_MACHINE_LEARNING.md)

**CLIP (Contrastive Language–Image Pre-training):** A dual-encoder model trained so that matching image–text pairs have similar embeddings. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**CNN (convolutional neural network):** A neural network that uses convolution layers, well suited to images. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**Commit (Git):** A saved snapshot of changes to the repository, with a message describing them. → [M13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)

**Confidence interval (CI):** A range that expresses the uncertainty of an estimate, e.g., "AUROC 0.81 (95% CI 0.76–0.86)". → [M10](MODULE_10_RESEARCH_METHODOLOGY.md), [M11](MODULE_11_EVALUATION_METRICS.md), [M15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

**Confounding variable:** A factor that influences both the input and the outcome and can create a misleading association (e.g., scanner center). → [M10](MODULE_10_RESEARCH_METHODOLOGY.md)

**Confusion matrix:** A table counting true positives, false positives, true negatives, and false negatives. → [M11](MODULE_11_EVALUATION_METRICS.md)

**Contrastive learning:** Learning by pulling matching pairs together and pushing non-matching pairs apart in embedding space. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Convolution:** Sliding a small filter over an image and computing a weighted sum at each position. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**Cosine similarity:** A similarity score between two vectors based on the angle between them, from −1 to 1. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Cross-validation (k-fold):** Splitting the development data into k parts (folds), training k times with one fold held out each time, and averaging the held-out results. In this project: 5 fixed, patient-level folds of the 1,031 development patients, used to choose epochs, thresholds and settings (protocol v2). → [M15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

**csPCa (clinically significant prostate cancer):** Cancer likely to need treatment. In PI-CAI (and this project unless stated otherwise) defined as ISUP Grade Group ≥ 2. Other definitions exist. → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

**CT (computed tomography):** Cross-sectional imaging built from many X-ray projections. Uses ionizing radiation. → [M01](MODULE_01_MEDICAL_IMAGING.md)

**CZ (central zone):** A cone-shaped prostate zone around the ejaculatory ducts at the base. → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

## D

**Data leakage:** When information from the test set influences training, making results look better than they really are. A common cause: slices from the same patient in both training and test sets. → [M05](MODULE_05_MACHINE_LEARNING.md), [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md), [M15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

**DCE (dynamic contrast-enhanced) MRI:** Repeated fast T1W images acquired while a gadolinium contrast agent flows into tissue. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**De-identification:** Removing or replacing information that could identify a patient (names, IDs, dates, some header fields). → [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

**Dice coefficient:** Overlap between a predicted and a reference mask: 2|A∩B| / (|A|+|B|). From 0 (no overlap) to 1 (perfect). → [M11](MODULE_11_EVALUATION_METRICS.md)

**DICOM (Digital Imaging and Communications in Medicine):** The hospital standard for medical images. Usually one file per slice, with an extensive metadata header. → [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

**Domain shift:** A difference between the data a model was trained on and the data it is used on (other scanner, hospital, population). → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md), [M10](MODULE_10_RESEARCH_METHODOLOGY.md)

**Dual-encoder model:** A model with separate image and text encoders whose outputs are compared (e.g., CLIP). → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

**DWI (diffusion-weighted imaging):** An MRI sequence sensitive to the random motion of water molecules. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

## E

**Embedding:** A vector of numbers representing an image, a word, or a sentence, learned so that useful similarities are reflected in the numbers. Intuition: a numerical fingerprint. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md), [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Encoder:** A network that turns input (image or text) into a representation (embedding). → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

**Encoder-decoder model:** A model that encodes an input and then generates an output sequence (e.g., text) with a decoder. → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

**Epoch:** One full pass over the training data. → [M05](MODULE_05_MACHINE_LEARNING.md)

**Experiment ID:** In this repository, `<UTC timestamp>_<name slug>_<config hash>`, created by `make_experiment_id`. → [M12](MODULE_12_PROJECT_ARCHITECTURE.md), [M13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)

**External lock:** In this project, a write-once file that fixes the model, decision threshold, preprocessing version and external cohort (by its hash) *before* any external result exists. Evaluation code refuses to run on the external cohort without a matching lock (`ProtocolError`). → [M14](MODULE_14_BASELINES_AND_EVALUATION.md)

**External validation:** Testing a model on data from a different source (e.g., another hospital) than it was developed on. → [M10](MODULE_10_RESEARCH_METHODOLOGY.md), [M14](MODULE_14_BASELINES_AND_EVALUATION.md)

## F

**F1 score:** The harmonic mean of precision and recall. → [M11](MODULE_11_EVALUATION_METRICS.md)

**False negative (FN) / false positive (FP):** A positive case predicted negative / a negative case predicted positive. → [M11](MODULE_11_EVALUATION_METRICS.md)

**Feature:** An input variable (e.g., PSA density) or a learned internal representation (e.g., a CNN feature map). → [M05](MODULE_05_MACHINE_LEARNING.md)

**Feature map:** The output of a convolution filter applied across an image. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**Field of view (FOV):** The physical area covered by an image, in millimetres. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**Filter (kernel):** The small grid of learnable weights in a convolution. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**Fine-tuning:** Continuing to train a pretrained model on a new, usually smaller, dataset. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**Foundation model:** A large model pretrained on broad data that can be adapted to many tasks. → [Onboarding guide](STUDENT_ONBOARDING_GUIDE.md), [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

## G

**Generalization:** How well a model performs on new data it did not see during training. → [M05](MODULE_05_MACHINE_LEARNING.md)

**Generative VLM:** A vision-language model that produces text (e.g., answers questions about an image), such as LLaVA-Med or MedGemma. → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

**Gleason score:** A histopathology grading system for prostate cancer that sums the two most relevant growth-pattern grades (e.g., 3+4=7). → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

**Gradient descent:** An optimization method that repeatedly nudges model weights in the direction that decreases the loss. → [M05](MODULE_05_MACHINE_LEARNING.md)

**Ground truth / reference standard:** The best available "correct answer" for evaluation, e.g., histopathology. It is never perfect. → [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md), [M10](MODULE_10_RESEARCH_METHODOLOGY.md)

## H

**Hallucination:** When a generative model produces fluent but false content, e.g., describing a lesion that is not there. → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

**Histopathology:** Microscopic examination of tissue by a pathologist. The reference standard for cancer diagnosis and grade. → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

**Hyperparameter:** A setting chosen before training (learning rate, batch size, temperature initialization), not learned from data. → [M05](MODULE_05_MACHINE_LEARNING.md)

**Hypothesis:** A specific, testable prediction about the outcome of an experiment. → [M10](MODULE_10_RESEARCH_METHODOLOGY.md)

## I

**InfoNCE loss:** A contrastive loss that treats "pick the right partner among the batch" as a classification problem, using a softmax over similarities. CLIP uses a symmetric version. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**IoU (intersection over union, Jaccard index):** Mask overlap |A∩B| / |A∪B|. → [M11](MODULE_11_EVALUATION_METRICS.md)

**IRB (institutional review board):** A committee that reviews research involving human participants or their data. Needed before using non-public patient data such as authentic reports (Track B2). → [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

**ISUP Grade Group:** A 1–5 grouping of Gleason scores (from the International Society of Urological Pathology). Grade Group 1 = Gleason ≤ 6; 2 = 3+4; 3 = 4+3; 4 = 8; 5 = 9–10. → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

## K

**Ktrans:** A quantitative parameter derived from DCE MRI that describes contrast transfer from blood vessels into tissue. Included in PROSTATEx. → [M03](MODULE_03_MRI_FUNDAMENTALS.md), [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

## L

**Label:** The target answer for a training or evaluation example (e.g., csPCa = 1). → [M05](MODULE_05_MACHINE_LEARNING.md)

**Learning rate (η):** How big a step gradient descent takes on each update. → [M05](MODULE_05_MACHINE_LEARNING.md)

**Linear probe:** Training a simple linear classifier on top of frozen embeddings, to measure how much task information the embeddings contain. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md), [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), [M14](MODULE_14_BASELINES_AND_EVALUATION.md)

**Localization:** Identifying *where* in an image a finding is (point, box, or mask). → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md), [M11](MODULE_11_EVALUATION_METRICS.md)

**Logit:** A raw, unnormalized model score before softmax/sigmoid turns it into a probability. → [M05](MODULE_05_MACHINE_LEARNING.md), [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Loss function:** A number measuring how wrong the model's predictions are. Training tries to make it small. → [M05](MODULE_05_MACHINE_LEARNING.md)

## M

**Macro-F1:** The average of per-class F1 scores, giving each class equal weight regardless of size. → [M11](MODULE_11_EVALUATION_METRICS.md)

**Mask (segmentation mask):** An image of the same size as the scan in which each voxel is labelled (e.g., 1 = lesion, 0 = background). → [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

**MHA / MHD:** MetaImage file formats (used by ITK/SimpleITK) storing a volume plus spacing and orientation. PI-CAI images are `.mha`. → [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

**Modality:** (1) An imaging technology (MRI, CT, ultrasound). (2) In ML, a type of data (image, text). → [M01](MODULE_01_MEDICAL_IMAGING.md), [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

**MONAI:** An open-source PyTorch-based framework for medical imaging deep learning. Part of the project's `ml` extra. → [M04](MODULE_04_PYTHON_AND_PYTORCH.md)

**mpMRI (multiparametric MRI):** Prostate MRI combining T2W, DWI/ADC, and DCE. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**MRI (magnetic resonance imaging):** Imaging using a strong magnetic field and radio waves to produce soft-tissue contrast, without ionizing radiation. → [M01](MODULE_01_MEDICAL_IMAGING.md), [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**Multimodal learning:** Learning from more than one data type at once, e.g., images and text. → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

## N

**Negative pair:** An image and a text that do *not* belong together, e.g., patient A's image with patient B's text. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Neural network:** A model built from layers of simple units (neurons) with learnable weights. → [M05](MODULE_05_MACHINE_LEARNING.md), [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**NIfTI (Neuroimaging Informatics Technology Initiative format):** A medical image file format (`.nii`, `.nii.gz`) storing a whole volume plus an affine. → [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

**NLP (natural language processing):** Computational methods for working with human language. → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

**Normalization (L2):** Scaling a vector so its length is 1. After L2 normalization, the dot product equals the cosine similarity. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**NumPy:** The core Python library for numerical arrays. → [M04](MODULE_04_PYTHON_AND_PYTORCH.md)

## O

**Overfitting:** When a model memorizes training data (including noise) and performs worse on new data. → [M05](MODULE_05_MACHINE_LEARNING.md)

## P

**p-value:** If there were truly no effect, the probability of seeing a result at least this extreme. Not the probability that the hypothesis is true. → [M10](MODULE_10_RESEARCH_METHODOLOGY.md)

**Patient-level split:** Assigning *all* data from one patient to exactly one of train/validation/test. → [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

**PI-CAI (Prostate Imaging: Cancer AI):** A large international challenge and public bpMRI dataset (1,500 cases) for csPCa detection. → [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

**PI-RADS (Prostate Imaging–Reporting and Data System):** A 1–5 scale of how likely an MRI finding is to be csPCa (current version 2.1). An imaging suspicion score, not a diagnosis. → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md), [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**Pooling:** Downsampling a feature map by taking the max or average of small neighbourhoods. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**Positive pair:** An image and the text that truly belongs to it. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Precision (positive predictive value, PPV):** Of the cases predicted positive, the fraction that are truly positive. → [M11](MODULE_11_EVALUATION_METRICS.md), [M14](MODULE_14_BASELINES_AND_EVALUATION.md)

**Pretraining overlap:** When a pretrained model has already seen (or been evaluated on) the data we use as a test set. Results on such data are not independent evidence of generalisation. → [M15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

**Prevalence:** The fraction of patients in a group who have the condition (about 28% csPCa in PI-CAI, about 51% in the external cohort). PPV, NPV and AUPRC depend on it; sensitivity, specificity and AUROC do not. → [M14](MODULE_14_BASELINES_AND_EVALUATION.md)

**Pretraining:** Training a model on a large, general dataset before adapting it to a specific task. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md), [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Projection head / layer:** A small (often linear) layer that maps an encoder's output to the shared embedding dimension. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**PROMISE12, PROSTATEx, PROSTATEx-2, Prostate158:** Public prostate MRI datasets. → [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

**PSA (prostate-specific antigen):** A protein measured in blood. Raised levels can indicate cancer but also benign conditions. **PSA density** = PSA ÷ prostate volume. → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

**Pull request (PR):** A request on GitHub to merge a branch's changes, where review and automated tests happen. → [M13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md), [Contribution guide](CONTRIBUTION_GUIDE.md)

**PyTorch:** The deep-learning library used in this project. → [M04](MODULE_04_PYTHON_AND_PYTORCH.md)

**PZ (peripheral zone):** The outer, posterior part of the prostate, where most prostate cancers arise. Usually bright on T2W. → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

## R

**Recall (sensitivity):** Of the truly positive cases, the fraction the model detects. → [M11](MODULE_11_EVALUATION_METRICS.md)

**Recall@K:** In retrieval, the fraction of queries whose correct match appears among the top K results. → [M11](MODULE_11_EVALUATION_METRICS.md)

**Reference standard:** How the "true" label was decided, e.g. biopsy, surgery, or an MRI read without biopsy. In PI-CAI, 43.5% of negatives were never biopsied, which inflates PI-RADS-like predictors. → [M15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

**Regression:** Predicting a continuous number (e.g., prostate volume). → [M05](MODULE_05_MACHINE_LEARNING.md)

**ReLU (rectified linear unit):** The activation max(0, x). → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**Reproducibility:** The ability to obtain the same results again from the same code, data, and configuration. → [M13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md), [M15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

**Retrieval:** Finding the best-matching items (e.g., texts for an image) by ranking similarity scores. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

## S

**Seed (random seed):** A number that initializes random number generators so "random" results can be repeated. → [M13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md), [M15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

**Selection bias (winner's curse):** Choosing the best of many noisy scores (epochs, prompts, settings) and reporting that same score. It is too high on average; report a score from data not used for the choice. → [M15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

**Self-supervised learning:** Learning from structure in the data itself (e.g., image–text pairing) instead of manual labels. → [M05](MODULE_05_MACHINE_LEARNING.md), [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Sequence (MRI):** A specific acquisition recipe producing a particular contrast (T2W, DWI, etc.). Not the same as a "sequence" of text tokens. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**Shared embedding space:** A single vector space in which both image and text embeddings live and can be compared directly. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Slice:** One 2D image from a 3D volume. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**Softmax:** A function turning a list of scores into probabilities that sum to 1. → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md), [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Spacing (voxel spacing):** The physical size of a voxel along each axis, in millimetres. → [M03](MODULE_03_MRI_FUNDAMENTALS.md), [M04](MODULE_04_PYTHON_AND_PYTORCH.md)

**Specificity:** Of the truly negative cases, the fraction the model correctly calls negative. → [M11](MODULE_11_EVALUATION_METRICS.md)

**Statistical significance:** A conventional judgement that a result is unlikely to be due to chance alone (often p < 0.05). Not the same as practical importance. → [M10](MODULE_10_RESEARCH_METHODOLOGY.md)

**Study (imaging study):** One MRI examination of a patient on one date, containing several sequences. A patient can have more than one study. → [M09](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

**Supervised learning:** Learning from examples that come with labels. → [M05](MODULE_05_MACHINE_LEARNING.md)

## T

**T1 / T2 relaxation:** Two processes by which excited hydrogen protons return to equilibrium after a radio-frequency pulse. Tissues differ in their T1 and T2 times, which creates image contrast. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**T1-weighted (T1W) / T2-weighted (T2W) image:** Images whose contrast is dominated by T1 or T2 differences between tissues. T2W is the main anatomical sequence for the prostate. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**Temperature (τ):** In contrastive learning, a number that scales similarities before the softmax, controlling how "sharp" the probabilities are. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

**Tensor:** PyTorch's multi-dimensional array (like a NumPy array, but it can live on a GPU and track gradients). → [M04](MODULE_04_PYTHON_AND_PYTORCH.md)

**Test set:** Data held back until the very end to estimate performance on new data. Never used for choosing models or thresholds. → [M05](MODULE_05_MACHINE_LEARNING.md)

**Threshold transfer:** Checking how a decision threshold chosen on some patients behaves on other patients. In protocol v2 it is chosen on 4 folds and applied to the 5th. → [M15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

**Token / tokenization:** Splitting text into units (words or sub-words), each mapped to an integer ID. → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

**Training set:** The data the model learns from. → [M05](MODULE_05_MACHINE_LEARNING.md)

**Transfer learning:** Reusing a model trained on one task or dataset as the starting point for another. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**Transformer:** A neural network architecture built around attention, used for text and (as ViT) images. → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

**TRUS (transrectal ultrasound):** Ultrasound through the rectum, used to guide prostate biopsy. → [M01](MODULE_01_MEDICAL_IMAGING.md), [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

**TZ (transition zone):** The central prostate zone surrounding the urethra, where BPH develops. Usually darker and more heterogeneous on T2W than the PZ. → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

## U

**Underfitting:** When a model is too simple, or trained too little, to capture the real pattern. → [M05](MODULE_05_MACHINE_LEARNING.md)

**Unit of analysis:** What one "sample" means when computing a metric: slice, lesion, study, or patient. Must always be reported. → [M11](MODULE_11_EVALUATION_METRICS.md)

**Unsupervised learning:** Finding structure in data without labels (e.g., clustering). → [M05](MODULE_05_MACHINE_LEARNING.md)

## V

**Validation set:** Data used during development to choose models, hyperparameters, and thresholds. Separate from the test set. → [M05](MODULE_05_MACHINE_LEARNING.md), [M15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

**ViT (Vision Transformer):** A transformer that processes an image as a sequence of patches. → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

**VLM (vision-language model):** A model that processes images and text together. → [Onboarding guide](STUDENT_ONBOARDING_GUIDE.md), [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md)

**Volume:** A 3D image, i.e., a stack of slices. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**Voxel:** A 3D pixel, the smallest element of a volume, with a physical size given by the spacing. → [M03](MODULE_03_MRI_FUNDAMENTALS.md)

**VQA (visual question answering):** Answering a natural-language question about an image. → [M07](MODULE_07_TRANSFORMERS_AND_VLMS.md), [M14](MODULE_14_BASELINES_AND_EVALUATION.md)

## W

**Weight:** A learnable number in a neural network that multiplies an input. → [M06](MODULE_06_DEEP_LEARNING_AND_CNN.md)

**Windowing (window/level):** Choosing which intensity range is mapped from black to white when displaying an image. → [M04](MODULE_04_PYTHON_AND_PYTORCH.md)

## Z

**Zero-shot classification:** Classifying without task-specific training by comparing an image embedding with embeddings of text prompts for each class. → [M08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), [M14](MODULE_14_BASELINES_AND_EVALUATION.md)

**Zonal anatomy:** The division of the prostate into PZ, TZ, CZ, and AFMS. → [M02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)
