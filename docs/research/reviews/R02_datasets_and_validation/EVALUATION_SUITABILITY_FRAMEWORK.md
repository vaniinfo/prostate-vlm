# R02 framework: does a dataset support an independent evaluation? (draft v0.1)

**Status: proposed framework for review.**
- The criteria come from problems we documented ourselves (marked **M**) and
  from published guidance. The citations will be attached from the
  literature inventory. Until then, each criterion lists its basis.
- The applied ratings in §3 are **our assessment from registry facts
  (exploratory)**. They are not published findings.

**Main idea.** Independence is a property of a **model–dataset–claim**
triple:
- the *model* matters, because pretraining exposure depends on the model;
- the *claim* matters, because a reference standard adequate for
  segmentation may be useless for csPCa.

## 1. Criteria

| # | Criterion | Question | Basis |
|---|---|---|---|
| E1 | Institutional independence | Is the evaluation data from institutions not used in development? | Standard external-validation definition (TRIPOD+AI; citation to attach) |
| E2 | Patient-level independence | Are any patients shared with the development data, including through nested collections or aliases? | M: PROSTATEx ⊂ PI-CAI (328 vs 344 conflicting) |
| E3 | Pretraining independence | Was the evaluation data (or its parent collection) used to pretrain or fine-tune **this** model? Is the model's training data disclosed at all? | M: training-data overlap reviews; UCSF in PI-CAI-2B; UCLA in Triad/VoxForge/PI-CAI-2B |
| E4 | Reference-standard adequacy | Are positives **and** negatives verified to the level the claim needs (histopathology for csPCa; follow-up for MRI-negatives)? | M: PI-CAI 468 negatives without histology; 7 ambiguous UCLA negatives |
| E5 | Spectrum transparency | Is the negative population (imaging-only, biopsied benign/GG1, template-mapped) documented so results can be interpreted? | M: UCLA negatives > 50% GG1 |
| E6 | Repeated-exam handling | Are repeat exams identifiable, so evaluation can be patient-level? | M: 23 PI-CAI patients with 2–3 exams; UCSF 973 exams / 921 patients (P) |
| E7 | Acquisition documentation | Are vendor, field strength, coil and b-value (acquired vs calculated) known per exam? | M: UCLA "3 T Siemens" text vs 1.5 T, GE and Philips imports; calculated b1400 |
| E8 | Annotation–task fit | Do annotations match the task (masks vs boxes vs points), and were they made blind to outcome? | P: UCSF boxes drawn with biopsy knowledge; UCLA ROIs are targets, not cancers |
| E9 | Text authenticity (VLM only) | Is there genuine report text, or only text templated from labels (leakage risk)? | M: templated text collapses (68 distinct texts for 1,037 UCLA exams) |
| E10 | Access and licence stability | Can others obtain the same data under stable terms? | P: BIMCV suspended; QIN-PROSTATE retired; Prostate158 conflicting |

## 2. What each model class needs

| Criterion | Conventional AI (trained by us) | Foundation model (pretrained by others) | Vision–language model |
|---|---|---|---|
| E1, E2 | Required | Required | Required |
| E3 | Usually satisfied (we control the training data) | **Required; often undeterminable** (undisclosed pretraining) | **Required; often undeterminable** |
| E4, E5 | Required for csPCa claims | Required | Required |
| E6 | Required | Required | Required |
| E7 | Needed to interpret domain shift | Needed | Needed |
| E8 | Needed for lesion-level claims | Needed | Needed for grounding claims |
| E9 | Not applicable | Not applicable | **Required** for any language claim |
| E10 | Needed for reproducibility | Needed | Needed |

## 3. Applied to key collections (our assessment from registry facts; exploratory)

✔ = supports, ◐ = partly or with conditions, ✘ = does not support,
? = unknown. Ratings are for a csPCa classification claim, with the model
developed on PI-CAI.

| Collection | E2 | E3 (example models) | E4 | E5 | E6 | E7 | E8 | E9 | E10 | Overall: CNN / FM / VLM |
|---|---|---|---|---|---|---|---|---|---|---|
| PI-CAI public | ✘ for PI-CAI-trained models (it is the development set) | ✘ Triad, ProFound | ◐ (imaging-only negatives) | ✔ | ✔ | ◐ (no vendor tags in .mha) | ✔ | ✘ | ✔ | internal only |
| UCLA (Prostate-MRI-US-Biopsy) | ✔ | ✘ Triad, VoxForge, PI-CAI-2B; ProViCNet evaluated on it | ✔ biopsy-verified | ✔ (biopsied spectrum) | ✔ | ◐ (calculated b1400, mixed imports) | ◐ (targets ≠ cancers) | ✘ | ✔ | ✔ / ◐ / ✘ |
| UCSF ProstateMR (unopened) | ✔ | ✘ PI-CAI-2B, Park et al.; ? EmbeddingProstate | ✔ biopsy-verified | ◐ (MRI-positive only) | ✔ | ◐ (b600/1350 mix) | ◐ (boxes with biopsy knowledge) | ✘ | ◐ (DUA unread) | ✔ / ◐ / ✘ |
| PROSTATEx | ✘ (inside PI-CAI) | ✘ via PI-CAI | ◐ | ◐ | ✔ | ✔ | ◐ (points) | ✘ | ✔ | ✘ for PI-CAI-trained models |
| Prostate158 | ✔ | ? | ◐ (GG ≥ 1 definition) | ? | ✔ | ◐ | ✔ | ✘ | ◐ (conflicting access) | ◐ / ? / ✘ |
| PROMIS | ✔ | ? (ProFound private UCL data possible) | ✔ (template mapping) | ✔ | ✔ | ? | ? | ◐ (report forms; needs inspection) | ◐ (application) | ✔ / ? / ◐ |

**Observation (exploratory).** We found no public prostate MRI collection
that supports independent evaluation of a vision–language model's
**language** claims (E9). PROMIS report forms and PROSTATE-DIAGNOSIS report
fields are the only candidates, and both are uninspected.
