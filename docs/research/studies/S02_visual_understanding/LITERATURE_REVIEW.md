# S02 literature review: prostate VLM studies, MRI VQA benchmarks and counterfactual grounding

**Status:** exploratory literature summary (2026-12-25). It is not a
systematic review and makes no novelty claim.

**Sources:**
- Prostate and MRI-benchmark records come from the R01 search
  ([R01 general and medical findings](../../reviews/R01_foundation_models/evidence/R01_general_medical_findings.md)).
- Counterfactual and grounding records come from a new targeted search on
  2026-12-25: 14 web queries and PubMed; 15 abstract pages read; **no full
  PDFs read**.

**Verification levels:**
- **V1:** the abstract page or full text was read.
- **V2:** the abstract or PubMed record was read.
- **V3:** search snippet only. Treat as unconfirmed.

All numbers are **author-reported**. Most 2026 counterfactual work is in
**preprints (not peer-reviewed)**.

## 1. Studies that gave prostate MRI images to a VLM

| Study | Status | Design | Main finding (author-reported) | What it means for S02 |
|---|---|---|---|---|
| Wang Y, *Quant Imaging Med Surg* 2026 (PMID 43146190) | Peer-reviewed, V1 | A hosted chat model; 9 radiologist-selected bpMRI slices per PI-RADS 3–4 lesion; 158 patients; 6 input conditions | Image only: AUC 0.568 (0.475–0.660). The radiologist's description alone: 0.738. Images were not associated with correctness (OR 0.89). | The only prostate study with an input ablation. Text, not the image, drove performance. Lesion-centred input (our mode L). |
| Cheng Z, Research Square 2026 (10.21203/rs.3.rs-11731416/v1) | Preprint, **FT (2026-12-25)** | 9 VLMs; 1,439 PI-CAI cases; 28 input combinations | Mean AUROC of the top 4: 0.570 (one sequence) → 0.618 (all sequences) → 0.682 (+ PSA, volume). With conflicting signals, models lean on clinical measures. **Full text:** best single model (Gemini-3.5-Flash) 0.607 → 0.729 → 0.768. No text-only arm. **Caveat:** positive exams use the largest-lesion slice (chosen with the lesion mask), negatives the central slice, so slice choice depends on the label (our reading). | Multisequence helps a little. Uses PI-CAI, so overlap with S02 data is a context, not a conflict. |
| A4-MR, arXiv 2610.13056 | Preprint, V1 | Zero-shot Qwen2.5-VL and MedGemma-1.5-4B on 60 private prostate studies | PI-RADS ≥4 balanced accuracy 43.8–50.0, against a constant-answer baseline of 50.0. Volume rarely answered. | Zero-shot whole-exam interpretation at chance. |
| EmbeddingProstate, arXiv 2611.35785 | Preprint, V1 | Released medical CLIPs, prostate image→report retrieval | R@10 0.016–0.043 (≈ chance) | Encoders, not VQA; supports a low prior. |
| Hu J, *npj Digit Med* 2026 (PMID 43073293) | Peer-reviewed, V1 | Fine-tuned MedGemma with a rationale decoder | 7.5% unsupported statements in a 40-rationale audit | The only prostate statement-level audit found. Its PI-CAI segmentation numbers need appraisal (R01). |
| Wang K, *Acad Radiol* 2026 (PMID 42425805) | Peer-reviewed, V2 | MedGemma fine-tuned as a slice classifier | External AUROC 0.900, combined with a V-Net | A classifier use; not language or grounding. |

**Not found** (R01 §3 and the new search): any prostate MRI VQA dataset; any
VLM test of prostate zonal anatomy or lesion location in words; any
counterfactual or mismatched-image test on prostate MRI.

## 2. Medical VQA benchmarks with MRI (and their prostate content)

| Benchmark | Status | MRI content | Prostate MRI content |
|---|---|---|---|
| OmniMedVQA (CVPR 2024) | Peer-reviewed, V1 | Large (RadImageNet) | PI-CAI is one source, for **sequence-recognition** items |
| GMAI-MMBench (NeurIPS 2024 D&B) | Peer-reviewed, V1 | Yes | About 160 items from PI-CAI and other prostate segmentation sets (inferred sum) |
| RadImageNet-VQA, arXiv 2512.17396 | Preprint, V1 | CT/MRI | 3 "prostate lesion" test items |
| SLAKE, VQA-RAD, PMC-VQA | Peer-reviewed | Some | None found (SLAKE pelvis = CT) |
| NeuroQA, arXiv 2605.20525 | Preprint, V1 | Brain, about 57K QA | None. Built to remove text shortcuts. Zero-shot VLMs gained ≤3.2 points from the image; the text-only model scored above chance (46.0% vs 39.5%). |
| UCSF-PDGM-VQA, arXiv 2605.17140 | Preprint, V1 | Multisequence 3D glioma MRI | None. Reports "modality collapse": over-reliance on language. |
| SGMRI-VQA, arXiv 2604.15808 | Preprint, V1 | Knee and brain MRI; slice-indexed boxes | None. Multi-frame grounding. |
| Contamination-controlled 3D oncology VQA (Research Square 2026) | Preprint, V2 | Liver, brain MRI | None. Blank image barely changed accuracy. |
| M3D-VQA, 3D-RAD, DeepTumorVQA | Preprint / NeurIPS 2025 D&B (V2–V3) | Mostly CT | None. M3D items were written by an LLM from reports. |

**Implication:** the only prostate items in public benchmarks are a few
sequence or segmentation-derived questions. **Questions about lesions and
zones, the core of S02 families F3–F6, have no public prostate reference.**

## 3. Counterfactual and grounding research (new search)

### 3a. Changing the image

| Study | Status | Design | Main finding |
|---|---|---|---|
| Zafar 2026a, arXiv 2603.03437 | Preprint, V1 | Real vs blank vs mismatched image on 4 medical VQA sets | One model kept 81% of its VQA-RAD accuracy with a blank image. 38–43% of visual claims were ungrounded. |
| Zafar 2026b (CORAL), arXiv 2607.03647 | Preprint, V1 | Blank, shuffled, absent and hard-negative images | The abstract reports that swapping the image cost ≤6.5 points on medical sets vs 48–61 on general sets. **Full text (2026-12-25):** Table 3 shows a 13-point blank-image drop on the medical sets, which does not match the abstract. **Do not cite the ≤6.5 figure** |
| Wu 2026, arXiv 2611.29592 | Preprint, V1 | Text-only, black and mismatched images; 7 VLMs | "Counterfactual answer sensitivity" detects errors better than confidence (+0.150 macro AUROC) |
| Felizzi 2025, arXiv 2511.19220 (EurIPS 2025 workshop) | Workshop, V1 | Blank placeholder instead of the image; 60 items | Accuracy drops ranged from 27.9 to 2.4 points across models. All described findings that were not there. |
| Gurram 2026, arXiv 2611.13006 | Preprint, V1 | Lesion erased by inpainting, plus a **matched control edit**; specialist readers; pre-registered replication | VLMs still reported the erased lesion in 41–62% of images (40.5% on reader-accepted erasures). The editing tool changed the rate: their trained model reported 17.6% of erased lesions with Stable Diffusion vs 7.2% with LaMa (p = 0.006), v4. **Corrected:** an earlier "+10.4 points" was a confidence bound of a different effect. |
| Qu 2026, medRxiv 10.64898/2026.09.10.26361944 | Preprint, V1 | Mammography; lesion removed vs matched control removal; 16 VLMs | Best counterfactual specificity 35%; best joint reliability 6.5% |

### 3b. Conflicting or misleading text

| Study | Status | Design | Main finding |
|---|---|---|---|
| Buckley 2026, *Nat Commun* 17 (PMID 42285926) | **Peer-reviewed**, V1 | 8 models, 1,090 cases; misleading vignettes | One model fell from 84% to 28% on cases it had solved from the image alone |
| EchoBench, arXiv 2509.20146 | Preprint, V1 | 90 biased prompts in the voice of a patient, student or physician | Sycophancy 46–59% for strong general models; >95% for many medical models |
| Ahmed 2026, arXiv 2610.17989 | Preprint, V1 | Multi-turn pushback with a fabricated document | 80% of correct answers abandoned. Spotting the forgery did not prevent flipping. |
| Eldagla 2026, arXiv 2611.10297 (NeurIPS 2026 workshop) | Workshop, V1 | Chest X-ray with a contradicting report | Models almost never say that the report contradicts the image |
| MedVH, *Adv Intell Syst* 2026 | Peer-reviewed, V2 | Chest X-ray; wrong or mismatched images and incorrect questions | Medically fine-tuned models hallucinate more than general ones |

### 3c. Grounding, hallucination and abstention benchmarks

| Study | Status | Main point |
|---|---|---|
| HEAL-MedVQA, IJCAI 2025 | Peer-reviewed, V1 | "Localize before answering": doctor-drawn masks; perturbations of disease and location |
| ProbMed, Findings ACL 2025 | Peer-reviewed, V1 | Each question paired with an adversarial version; leading models worse than random on specialised questions |
| CARES, NeurIPS 2024 D&B | Peer-reviewed, V2 | Models rarely abstain on unfamiliar image types |
| Med-HallMark (arXiv 2406.10185); MedHEval (arXiv 2503.02157) | Preprints, V3 | Hallucination types and severity; author-chosen severity weights, not clinically validated |
| Whitehead 2022, ECCV ("Reliable VQA") | Peer-reviewed, V3 | Effective reliability metric; risk–coverage reporting |
| EVADE, arXiv 2608.18833 | Preprint, V3 | Confidence can be *negatively* related to correctness, so confidence-based abstention can hurt |

### 3d. Reader agreement in VQA reference standards

| Study | Status | Main point |
|---|---|---|
| ReXVQA, arXiv 2506.04353 | Preprint, V1 | Chest X-ray reader study; Cohen's κ; agreement between readers was higher than between readers and the AI |
| Multi-reader CXR VLM study, *Appl Sci* 16(24):12499 (2026) | Peer-reviewed, V3 | Radiologist agreement only moderate (Fleiss κ ≈ 0.42); Gwet's AC1 and patient-clustered bootstrap reported |

### 3e. Context already in R01 (MRI, not prostate)

- Strotzer, *Radiology* 2024: modality and region correct, but false-positive
  rates of 68–87% (peer-reviewed).
- Schramm, *Radiology* 2025: brain MRI, image alone 2.2% correct
  (peer-reviewed).
- AuntMinnie robustness study, *J Imaging Inform Med* 2026: the image added
  only 4–6 points (peer-reviewed).
- Hamm, arXiv 2612.26666: text-promptable models found the named lesion
  ≤12% of the time (preprint).

## 4. What S02 takes from this

| Lesson | Where it is used |
|---|---|
| The image effect is usually small, about 3–6 points, so it is the main result rather than raw accuracy | [STATISTICAL_PLAN.md](STATISTICAL_PLAN.md) §3 and §5. The benchmark is sized for about ±4-point precision. |
| A mismatched image must be a hard negative: same sequence and slice level, answer flipped | [PROPOSED_BENCHMARK.md](PROPOSED_BENCHMARK.md) §4, C2b |
| Blank or noise images are sanity checks only | C3 |
| Conflicting text has large effects and should be graded; whether the model *flags* the conflict is scored separately | C6a-1, C6a-2 |
| Lesion erasure needs a matched control edit and reader sign-off | Deferred to an exploratory v2 arm |
| Text shortcuts must be designed out; question-only runs are always reported | §4 rules; [REFERENCE_ANSWER_REQUIREMENTS.md](REFERENCE_ANSWER_REQUIREMENTS.md) §4 |
| Confidence is unreliable, so abstention needs its own metrics (risk–coverage, effective reliability) | Family F7; [STATISTICAL_PLAN.md](STATISTICAL_PLAN.md) §3 |
| Readers disagree, so multi-reader references, AC1 and model-vs-reader agreement benchmarked against reader-vs-reader agreement | [CLINICAL_ANNOTATION_PLAN.md](CLINICAL_ANNOTATION_PLAN.md) |
| Lesion-centred input (Wang QIMS) and whole-exam input (A4-MR, Cheng) answer different questions | Modes L and W are kept apart |

## 5. Not verified or not accessed

- No full PDFs were read in the new search.
- Per-model ProbMed numbers; MedHEval and Med-HallMark abstract pages;
  3D-RAD proceedings; MedFrameQA primary record (not found); EVADE and
  NeuroVLM-Bench (snippets only); Xu 2025 (VIPER) figures (snippet).
- RadGenome was not searched.
- Before any of these is cited in a manuscript, its full text must be read
  and the verification level raised.

## Full-text check (2026-12-25)

- **Wang QIMS** (PMC13840583): all numbers verified. Its images had **no lesion markers**; our mode L adds a box.
- **A4-MR** (arXiv 2610.13056v2): its own encoder scored 60.0 ± 5.7 balanced accuracy on PI-RADS ≥ 4 (n = 60), vs 50.0 for a constant answer. No blank, mismatched-image or text-only controls.
- **NeuroQA** (arXiv 2605.20525v2): verified. Its shortcut audit is prior art for S02's controls.
- **New: OmniMRExam** (arXiv 2612.24124, preprint): a multi-sequence MRI VQA set (4,177 exams) with an anatomical-mismatch set. No prostate content stated; no blank or text-only controls. Watch for a prostate extension.

**Novelty status (qualified):** distinct contribution after the full-text check. No published prostate MRI VQA or grounding benchmark was found. The counterfactual methods (NeuroQA, CORAL, Gurram, Qu) are **prior art**. The claim must be about applying them to prostate MRI with a lesion-independent whole-exam mode, not about the methods.
