# S03 proposed architecture: claim-level, evidence-grounded verification

**Status: PROPOSED, draft v0.1 (2026-12-25). Not implemented, not tested, not
validated.**
- **This is a research design, not a clinical decision-support system.**
- Nothing here is to be used for patient care.
- No implementation is authorised by this document.

**Relationship to earlier work:**
- It extends the
  [R05 candidate framework](../../reviews/R05_reporting_and_verification/CANDIDATE_VERIFICATION_FRAMEWORK.md).
- Its principles are conceptually inspired by the team's separate,
  unpublished chest X-ray work (see
  [LITERATURE_EVIDENCE.md](LITERATURE_EVIDENCE.md)). That work's approved
  documentation has not been provided yet. The differences will be logged
  when it is.

## 1. Why prostate MRI needs a different design from chest X-ray

| Chest X-ray (2D, one image) | Prostate MRI (what changes) |
|---|---|
| One image per study | 3D volumes; several sequences (T2W, DWI, ADC), each with its own geometry |
| Location = lung zone | Location = side × zone (PZ/TZ/…) × level × sector; the zone changes the scoring rule |
| Few measurements | Volume, PSA density, lesion size on a zone-dependent sequence, ADC values |
| Evidence from one image | Evidence must be on the **right sequence** and **aligned** across sequences |

## 2. Pipeline

```mermaid
flowchart TB
    subgraph G["Generator side (untrusted)"]
      GEN["AI-generated findings<br/>(e.g. S02 VLM descriptions)"] --> SPLIT["1. Claim splitting<br/>(one statement = one claim)"]
      SPLIT --> PARSE["2. Attribute parsing<br/>(K1–K7 fields)"]
    end
    subgraph E["Evidence side (claim-blinded, computed first)"]
      IMG["MRI exam<br/>T2W · high-b DWI · ADC"] --> QC["0. Input checks<br/>sequence metadata (E6)<br/>registration (E7)"]
      QC --> EV["3. Evidence collection<br/>gland + zonal masks (E2, E3)<br/>lesion candidates (E4)<br/>measurements (E5)"]
      EV --> STORE["Evidence record<br/>frozen + hashed<br/>BEFORE claims are read"]
    end
    PARSE --> MATCH["4. Matching<br/>claim attributes vs evidence<br/>(tolerances from CLAIM_TAXONOMY §3)"]
    STORE --> MATCH
    PARSE --> TXT["3b. Text-only checks<br/>PSAD arithmetic, PI-RADS rule logic,<br/>internal contradiction"]
    MATCH --> LAB["5. Verdict per attribute and claim<br/>SUPPORTS / UNCERTAIN /<br/>REFUTES / INSUFFICIENT<br/>+ evidence trail + flags"]
    TXT --> LAB
    LAB --> REP["6. Report-level checks<br/>possible omissions, overconfidence"]
    REF["Reference standard<br/>(expert masks, reader consensus)<br/>EVALUATION ONLY"] -.->|"never an input"| EVAL["Evaluation<br/>(EVALUATION_PLAN.md)"]
    REP --> EVAL
```
*Original diagram, made for this proposal.*

## 3. Claim-blinded evidence collection

**Meaning:** evidence (steps 0 and 3) is computed **for the whole exam,
without reading any claim**.

**Procedure:**
1. Run input checks and all evidence sources on every exam.
2. Save the evidence record (masks, candidates, measurements, quality flags)
   with a hash and a timestamp.
3. Only then parse the claims and match them (step 4).

**Why:** if evidence collection could see the claim, it could look only where
the claim points ("confirmation search"). A claim of "left PZ lesion" would
make the system search the left PZ harder than elsewhere.

**Allowed exception:**
- Step 4 may *look up* evidence at the claimed location.
- It may not *create* new evidence there. For example, it cannot lower a
  detection threshold in the claimed region.

## 4. Evidence sources and their trust levels

Full detail is in [REFERENCE_REQUIREMENTS.md](REFERENCE_REQUIREMENTS.md).

| Code | Source | Kind | Trust tier at the start |
|---|---|---|---|
| E1 | Expert csPCa lesion masks (PI-CAI) | Reference annotation | **R: evaluation only.** Never an input to the verifier, except in the clearly labelled "oracle" ablation (§6). |
| E2 | Whole-gland segmentation (AI; e.g. PI-CAI Bosma22b, or another validated model) | AI model output | U → V after local validation |
| E3 | Zonal PZ/TZ segmentation (AI; e.g. PI-CAI HeviAI23, Yuan23) | AI model output | U → V after local validation |
| E4 | Lesion candidate detector | AI model output | U. Becomes V only if trained **without the evaluation patients** and validated on them with a pre-set sensitivity and false-positive rate. |
| E5 | Measurements computed from E2–E4 and image values (volume, ellipsoid, diameter, median ADC, relative signal) | Deterministic computation | Inherits the tier of the mask it uses |
| E6 | Sequence and orientation metadata (file type, direction matrix, b-value, spacing) | Acquisition record | V (exact) |
| E7 | Cross-sequence registration check (gland-mask overlap between T2W and ADC; mutual information) | Deterministic computation | V once its tolerance is set |
| E8 | Other VLMs (not the generator) answering S02-style questions | AI model output | **U always in v1.** S02 has not shown grounding, so E8 can only add UNCERTAIN, never SUPPORTS or REFUTES. |

**Tier rule:** only **tier V** evidence can produce SUPPORTS or REFUTES. Tier
U evidence can only produce UNCERTAIN or add a flag.

## 5. Preventing circular verification

**Circular verification** means the system that wrote a claim also decides
whether the claim is true. A report-generation model that "confirms its own
findings" adds no independent check.

| Rule | What it prevents |
|---|---|
| **I1. Different system.** The generator (its weights, prompts, internal states, attention maps, log-probabilities, self-rated confidence) is never an evidence source. | Self-confirmation |
| **I2. Different training data where it matters.** An evidence model (E2–E4) must not have been trained on the evaluation patients. PI-CAI-distributed AI masks were produced by models trained on PI-CAI data, so this must be checked per source, and it is reported. | Evidence that has memorised the answer |
| **I3. No shared backbone.** An evidence model that shares an encoder with the generator (e.g. a MedSigLIP-based detector verifying MedGemma, which builds on MedSigLIP features) is tier U at most. | Correlated errors |
| **I4. Evidence frozen before claims are read** (§3) | Confirmation search |
| **I5. The reference standard is never evidence.** E1 and reader consensus are used only to evaluate the verifier. | Measuring the verifier against its own input |
| **I6. Claim sources are independent of the reference.** Synthetic true and false claims are generated from E1 for *evaluation*, and the verifier never sees E1 (§6 of [EVALUATION_PLAN.md](EVALUATION_PLAN.md)). | Leakage of the answer key |
| **I7. Readers are blinded** to verifier verdicts when producing references | Anchoring |

## 6. Ablations that make the design testable

| Ablation | Purpose |
|---|---|
| **Image-blind verifier** (text and priors only: e.g. "most lesions are in the PZ") | Shows how much the image evidence adds. RadMatch showed image-blind baselines can be strong. |
| **Oracle evidence** (E1 expert masks used as evidence; labelled "oracle, not deployable") | An upper bound for the matching logic alone, separating logic errors from evidence errors |
| **No quality checks** (E6, E7 removed) | Shows how much the sequence and registration checks matter |
| **Tier-U-only evidence** (E8 VLMs only) | Shows what happens when VLMs "check" each other |

## 7. What is deliberately out of scope

- Not a clinical decision-support system. No user interface, no deployment,
  and no output to clinicians.
- No generation or reconstruction of radiology reports. Claims for testing
  come from annotations (synthetic, labelled as such) or from S02 VLM outputs.
  Real reports need an approved institutional agreement.
- No pathology prediction. Verdicts concern image fidelity only.
- No sharing of patient images.
