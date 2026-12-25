# S01 protocol (draft v0.1, for review)

**Study:** Cross-institutional generalization of conventional and pretrained
models for clinically significant prostate cancer (csPCa) detection.

**Status: PROPOSED. Not approved. No experiment has been run for S01.**
Nothing in this draft authorises:
- downloading a model or dataset;
- accepting licence terms;
- any new look at the PI-CAI research test, UCLA or UCSF.

Each of these has its own approval gate (§10).

**What is preserved, unchanged:**
- all locked configurations and the 22 external-evaluation locks
  (`outputs/locks/`);
- all reported results, including the negative ones:
  - UCLA HBV AUROC 0.579;
  - CNN not better than volume;
  - operating points did not transfer;
  - CLIP zero-shot at chance;
  - no probe better than volume.

**The locked CNNs are not re-scored on UCLA.**

## 1. Design overview

```mermaid
flowchart LR
    D["PI-CAI development pool<br/>1,031 patients, 5 locked folds"] --> S["Select & lock<br/>(development CV only)"]
    S --> T["PI-CAI research test<br/>444, already observed:<br/>one logged look per locked config"]
    T --> U["UCLA external_primary (750)<br/>new models only, one look,<br/>if approved"]
    T --> F["UCSF ProstateMR<br/>UNOPENED; only after role,<br/>DUA and locked protocol"]
    C["Locked CNNs (existing)"] -.->|"stored predictions only,<br/>no re-scoring"| U
```
*Original diagram.*

**Fairness principles. They apply to every model class.**
1. **Same development data.**
   - Every supervised head is trained only on the PI-CAI development pool,
     with the same patient-level 5 folds (`picai_dev_cv5_v1`).
   - Repeat exams of one patient are always in the same fold.
2. **Same patients at evaluation.**
   - Every model is scored on the same locked cohort.
   - The shared bootstrap resamples are reused (seed 20261224).
3. **Same image preparation where the model allows it.**
   - Preprocessing-v1 crop.
   - Gland-mask slice rule: slices with ≥ 10% of the largest gland-slice area.
   - No lesion mask is ever used.
   - Native-input models (§4) use their documented input, recorded as a
     deviation.
4. **Same tuning budget.**
   - Every frozen encoder gets the identical probe grid and the identical
     selection rule (§5).
   - No encoder gets extra tuning because it looked promising.
5. **Same reporting.**
   - Negative and null results are reported with the same prominence as
     positive ones.

## 2. Existing foundation (not repeated)

| Component | Source | Use in S01 |
|---|---|---|
| E1 3D CNN: HBV and full bpMRI, 3 seeds, locked refits; HBV method C fold models | D-24.14, D-24.24, D-24.25 | **Conventional comparator.** Internal results as reported. UCLA results from the **stored** v1 predictions only |
| Threshold-correction result: HBV → method C; full bpMRI → method A | D-24.24 | Defines the CNN operating points used for comparison |
| External evaluation v1 (UCLA, one look) | D-24.26 | Reference result |
| `clip-bench-v1`: OpenCLIP and BiomedCLIP; zero-shot and probe; dev and test | VLM_BENCHMARK_RESULTS.md | Locked baseline for the CLIP class. Not re-run on PI-CAI |
| `clip-bench-v2-medsiglip` config and adapter (prepared, not run) | ENCODER_VLM_BENCHMARK_PREPARATION.md §5 | MedSigLIP arm |
| Gland-volume baseline (score = −mL; sign fixed on PI-CAI development data) | EXTERNAL_EVALUATION_PROTOCOL.md §4 | Primary comparator |
| Mask-source finding: PI-CAI and UCLA volumes not shown comparable (C4) | D-24.23 | No combined volume + model predictor is transferred across cohorts |

## 3. Training-data provenance and eligibility

**Provenance classes** (from ENCODER_VLM_BENCHMARK_PREPARATION.md §2 and
UCSF_DATASET_FEASIBILITY.md §4):

| Class | Meaning | Allowed for that cohort? |
|---|---|---|
| CONFIRMED in training | A source names the cohort as training or pretraining data | **No.** Reported, if at all, only under that label |
| POSSIBLE (patient-level route) | A plausible undisclosed route, e.g. anonymised sites with affiliated authors | **No**, unless the authors clarify |
| Insufficient disclosure / NOT INDICATED | Not named, but training data are only partly disclosed | Yes, labelled "no documented overlap; training data partly undisclosed" |
| Figure-level only | At most a few published 2D figures (PMC-OA, web) | Yes, with that note |
| VERIFIED ABSENT | An exhaustive public list excludes the cohort | Yes |

**Candidate models and current eligibility.** Every status must be re-checked
at the pinned revision before any run.

| Arm | Model | PI-CAI development (probe training) | UCLA | UCSF | Licence / access | Current status |
|---|---|---|---|---|---|---|
| Conventional | E1 3D CNN (ours) | trained on it | eligible (already evaluated) | eligible | ours | locked |
| General vision FM | **DINOv2 ViT-B/14** (natural images) | eligible (no medical data documented; to verify) | eligible | eligible | Apache-2.0 per Meta repository (**to verify**) | proposed; not in `models.csv` yet |
| General vision FM (optional) | DINOv3 | to verify | to verify | to verify | custom licence (**to verify before use**) | optional |
| General CLIP | OpenCLIP ViT-B/16 (LAION-2B) | eligible (figure-level only) | eligible | eligible | per checkpoint (open) | v1 done on PI-CAI |
| Medical CLIP | BiomedCLIP | eligible (figure-level only) | eligible | eligible | MIT, research use | v1 done on PI-CAI |
| Medical CLIP | MedSigLIP-448 | insufficient disclosure | insufficient disclosure | figure-level only | HAI-DEF terms, gated (**the lead accepts, not the agent**) | prepared; blocked on HF access |
| MRI FM (optional) | MRI-CORE | not documented | not documented | NOT INDICATED (Duke only) | Apache-2.0 | optional; needs a provenance check |
| Prostate FM | ProViCNet | **unknown** (paper says external use only; code and checkpoint names suggest training) | used as an **external test** in its paper (not training) | NOT INDICATED | MIT | **blocked** until provenance is clarified (email drafted, not sent) |
| Prostate FM | ProFound | **CONFIRMED** in pretraining | unknown (TCIA collections unnamed; high risk) | POSSIBLE (low) | **no weights licence** | **deferred**. Even if licensed, PI-CAI probe training would be confounded, so it could only be assessed on UCSF |
| Prostate FM | Triad | CONFIRMED | CONFIRMED | VERIFIED ABSENT | MIT repository | **excluded** (PI-CAI and UCLA) |
| Prostate FM | EmbeddingProstate | — | — | POSSIBLE (highest concern) | weights not released | **not available** |
| Prostate model | Park et al. 2026 | — | fine-tuned on UCLA | trained on UCSF | public | **excluded** for both external cohorts |
| Prostate model | PI-CAI-2B / SCARLET-1 | trained on PI-CAI-type data | UCLA Medical Center in training | UCSF in training | not checked | **excluded** |

**Consequence (stated up front).** No prostate-specific foundation model is
eligible today for a clean PI-CAI → UCLA comparison. The prostate-FM arm is
therefore **conditional**:
- ProViCNet enters only if the provenance question is resolved.
- ProFound enters only if a weights licence appears, and then only as a
  UCSF-only frozen-feature analysis, trained on a non-PI-CAI source. That
  analysis is not specified here.

If no prostate FM becomes eligible, S01 reports this as a finding about the
field: provenance disclosure is not enough for independent evaluation.

**Excluded from S01:** generative VLMs (MedGemma, Gemma). They belong to S02
(visual understanding), which has its own prepared pilot.

## 4. Input representation and sequence coverage

| Representation | Applies to | Notes |
|---|---|---|
| R1: single sequence replicated to 3 channels (T2W, ADC or HBV) | 2D encoders (DINOv2, CLIP family, MRI-CORE) | As in `clip-bench-v1` |
| R2: RGB-mapped (R = T2W, G = HBV, B = ADC) | 2D encoders | An adaptation; these are not native multi-sequence inputs |
| R3: concatenation of the three R1 exam embeddings (T2W ‖ ADC ‖ HBV) | 2D encoders | **New in S01.** The only representation that gives the probe all three sequences without channel mixing |
| R4: native 3D multi-sequence input | ProViCNet, ProFound (if eligible); the CNNs | Documented model input. Deviations recorded |

- **Slice-to-exam aggregation:** the mean of slice embeddings, as in v1.
- **Image size:** 128 → each model's documented input size; each model's own
  normalisation.
- **Sequence-coverage rule.** A cohort is eligible for a representation only
  if every included exam has the needed sequences under the cohort's locked QA
  rules.
  - UCLA: high-b DWI is **calculated** (b ≈ 1400). This is a known shift.
  - UCSF: DWI is b600 **or** b1350 (§9). "HBV" is therefore not a single image
    type there.

## 5. Model selection (development CV only; fixed before any test look)

**Adaptation levels:**

| Level | Models | Training |
|---|---|---|
| Z: zero-shot | CLIP family only (OpenCLIP, BiomedCLIP, MedSigLIP) | None. Prompts, pair ensemble and aggregation exactly as in `clip-bench-v1` |
| P: frozen linear probe | Every eligible encoder | Logistic regression on exam embeddings |
| F: full training or fine-tuning | CNN only (already done) | **No fine-tuning of foundation models in S01 v1.** It would change the compute and leakage profile; it would be a separate proposal |

**Leakage-safe linear probing.** Everything that learns from data is fitted
**inside** the training folds.
- Standardisation is fitted on training folds only.
- So is any dimensionality reduction. None is planned; R3 has 3 × 512–1,152
  features, and L2 regularisation handles that.
- Class weighting: balanced.
- Regularisation strength C is chosen from the grid 0.001–10 (as in v1) by
  **nested** CV. The inner loop runs within each outer training fold, so the
  outer out-of-fold scores never influence C.
  - This tightens v1, which selected C on the same folds it reported.
  - v1 results stay as reported, labelled with their original design.
- The final probe is refitted on the whole development pool with the C chosen
  by inner CV on the whole pool.
- The **threshold** and the **Platt calibration** come from the nested
  out-of-fold scores (§7).
- No embedding, scaler or probe ever sees research-test or external data
  before its look.
- Patient-level folds only; no slice-level splitting.

**Selection of each model's primary representation** (one per encoder, to
limit multiplicity):
- The primary representation is whichever of R1–R4 has the highest
  development mean outer-fold AUROC.
- Ties within 0.005 go to the representation that uses fewer sequences, then
  to R1-HBV.
- All other representations are reported as exploratory.
- For OpenCLIP and BiomedCLIP, the selection is re-done with the nested
  design (development data only).

**Locking.**
- Each selected configuration gets a write-once lock before any test look.
- Locked: encoder revision hash, preprocessing hash, probe weights, threshold
  and Platt parameters, prompt set.
- This follows the existing lock mechanism (`outputs/locks/`).

## 6. Evaluation metrics

| Metric | Level | Notes |
|---|---|---|
| **AUROC** | Patient | Primary metric. CI from shared bootstrap resamples |
| AUPRC | Patient | Always with the chance level (prevalence) |
| Sensitivity, specificity, PPV, NPV | Patient | At the locked threshold (§7). PPV and NPV also at illustrative prevalences of 0.28 and 0.51 (Bayes' rule; scenarios only) |
| Calibration | Patient | §7 |
| Internal → external change | Patient | Descriptive: development CV, then research test, then external |
| Correlation with gland volume | Patient | Spearman; exploratory (Q8) |

The csPCa definition is ISUP grade group ≥ 2, as in each cohort's locked
label rule. Negatives are GG0–1. Their composition is reported, because GG1
negatives were the hard case at UCLA.

## 7. Calibration and threshold procedures

- **Calibration** uses the locked Platt parameters from development
  out-of-fold scores. It is reported per cohort:
  - Brier score;
  - ECE (10 quantile bins);
  - calibration intercept and slope;
  - a reliability table.

  **No recalibration on external outcomes.** The prevalence difference
  (0.28 vs about 0.5) is reported as the expected cause of shifted
  calibration-in-the-large.
- **Threshold (probes and zero-shot).** The rule is the one used for the CNN
  ("method A"): the lowest development out-of-fold threshold giving
  sensitivity ≥ 0.90. It is applied unchanged.
- **CNN thresholds:** as locked. HBV method A plus method C (secondary);
  full bpMRI method A.
- **Interpretation rule** (from protocol v0.3): a sensitivity gain is never
  reported as an improvement without the specificity change.
- **Label-free shift diagnostic** (allowed; no outcomes used): the
  distribution of external scores compared with research-test scores, for
  every model.

## 8. Interpretable comparators

| Comparator | PI-CAI | UCLA | UCSF | Rule |
|---|---|---|---|---|
| Gland volume (score = −mL) | AI mask (Bosma22b) | semi-automatic mask (`gland_volume_ml`) | curator mask (NN-predicted, radiologist-edited), or the provided volume (method unknown) | **Primary comparator.** Rank-based AUROC within each cohort. No cross-cohort cut-off |
| PSA density | provided (451 missing) | **computed** as PSA ÷ `gland_volume_ml` (89 PSA missing) | provided (`PSA_density_ng/ml2`; method unknown) | Secondary. Complete-case subset, with missingness reported. Rank-based only |
| PSA | provided | provided | **not available** | Exploratory |
| Radiologist score | PI-RADS | UCLA suspicion score (1–5) | per-lesion PI-RADS | **Context only.** Not image-only; the reference standard partly depends on it |

**Not done:**
- No combined volume + model predictor is transferred across cohorts, because
  volume methods differ (D-24.23).
- No PSA-density cut-off (e.g. 0.15) is applied, and **no new threshold is
  proposed**.

## 9. UCSF ProstateMR as a new independent validation cohort (assessment only)

This is a documentation-only assessment from public descriptions. The dataset
is **not downloaded**, and its published outcome tables are **not read or
used**.

| Aspect | Assessment |
|---|---|
| Independence from our models | Strong. A different country, vendor (GE only), coil practice and b-values, and never used by us |
| Independence from candidate encoders | Eligible: OpenCLIP, BiomedCLIP, MedSigLIP (figure-level), DINOv2 (to verify), Triad (VERIFIED ABSENT, but excluded for other reasons). **Not eligible:** PI-CAI-2B, Park et al. (CONFIRMED); EmbeddingProstate (POSSIBLE) |
| Population | All men had a suspicious MRI and a fusion biopsy. MRI-negative men are probably absent. **Prior prostate cancer is included.** Proposed: primary analysis excludes men flagged with prior cancer, if the flag exists; a sensitivity analysis includes them. To be locked before download |
| Repeat exams | 973 exams / 921 patients. Rule: earliest exam per patient |
| Sequences | T2W, ADC, DWI, already registered to T2W; some arrays normalised by the curators. Needs a new documented adapter (HDF5) |
| DWI b-value | b600 **or** b1350. HBV-based models: primary on all exams; label-free stratification by b-value pre-declared |
| Volume / PSA density | Volume method unknown (probably from the report); PSA density provided; raw PSA absent |
| Reference standard | Targeted plus systematic biopsy, one GU pathologist; no follow-up or prostatectomy |
| Storage and compute | About 1.6 TB zip, up to about 3.2 TB while extracting. D: had 6.0 TB free (2026-12-25). No cloud |
| Access | UCSF Ci2 portal; a human reads and accepts the DUA. **No request until the role is approved** |

**Verdict:** UCSF **could** serve as a second, cleaner external cohort for:
- the locked CNNs;
- the eligible frozen-encoder arms.

It would be cleaner than UCLA because:
- the project has not seen its outcomes;
- its scanner domain is distinct.

Main limitations:
- spectrum: no MRI-negative men; prior cancer is present;
- the b-value mix;
- the pre-processed arrays.

Conditions: UCSF_DATASET_FEASIBILITY.md §6. They must all be met before
download.

**Note on UCLA.** UCLA is no longer a naive cohort for this team: its
aggregate results for CNNs and volume are known. All S01 choices are fixed on
PI-CAI development data only. A new look at UCLA by new models is
legitimate only as a separately pre-specified evaluation (AGENTS.md); the
lead must approve it.

## 10. Approval gates (nothing advances without the named approval)

| Gate | What | Who |
|---|---|---|
| G0 | Approve this protocol (or a revised version) | Lead |
| G1 | Licence checks recorded for DINOv2 (and DINOv3 / MRI-CORE if used); `models.csv` updated | Agent (documentation) after G0 |
| G2 | HF access for MedSigLIP: terms accepted by the lead's own account | Lead |
| G3 | Development-CV runs (embeddings, nested probes, zero-shot); then locks | Lead approval of the run |
| G4 | One logged look at the PI-CAI research test per locked configuration | Lead |
| G5 | One pre-specified look at UCLA `external_primary` for the **new** model arms. The protocol is re-locked with the final model list first. Confirm that paired comparison against the **stored** CNN predictions is acceptable (no CNN inference) | Lead |
| G6 | UCSF: role approval → registry/DECISIONS update → human DUA acceptance → download to D: → label-free QA and adapter → cohort lock → one look | Lead at each step |
| G7 | ProViCNet: only if provenance is resolved (the email is the lead's decision) | Lead |

## 11. Deviations and reporting

- Every deviation from this protocol is logged with a date and reason
  **before** the affected result is computed.
- Results are labelled **[P]** primary, **[S]** secondary, **[X]**
  exploratory or **[PH]** post hoc.
- Reporting follows TRIPOD+AI and CLAIM 2024 items for model description,
  data and calibration. The aim is completeness; it is not a quality claim.
