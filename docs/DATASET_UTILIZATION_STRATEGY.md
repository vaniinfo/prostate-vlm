# Dataset utilization strategy (proposed — for review)

**Status: PROPOSED.** Nothing in this document is approved yet.
- New roles take effect only after the lead approves them and they are
  recorded in [DECISIONS.md](../DECISIONS.md) and
  [DATASET_REGISTRY.md](DATASET_REGISTRY.md).
- Existing locked roles stay as they are:
  - PI-CAI: development and internal test;
  - UCLA: the external test (used once) and reserved for pre-specified VLM
    evaluations.

**Guiding rules:**
1. **One dataset, one role per question.** A dataset used to choose a model
   cannot also test it.
2. **Unopened stays unopened** until its role and protocol are approved.
   **UCSF ProstateMR is kept as an unopened candidate validation cohort.**
3. **Check model exposure first.** No dataset counts as "external" for a
   model that saw it during training (see the overlap columns in the
   registry).
4. **Report each dataset separately.** Never pool external results.
5. **Prefer open licences** and locally processable data. No cloud upload of
   imaging.

## Recommendations by use

| # | Use | Recommended datasets | Why | Avoid / caveats |
|---|---|---|---|---|
| 1 | **Development and model selection** | **PI-CAI public** (`picai_dev_cv5_v1` folds) | Large, open, multi-centre, expert lesion masks, PI-RADS, PSA | Do not add PROSTATEx as "extra": it is already inside PI-CAI. MedRationale text is derived from PI-CAI, so it can't be used as an independent check. |
| 2 | **Internal testing** | **PI-CAI research test** (444 patients, already observed) | Same population as development, which suits internal estimates | It has been looked at, so new claims on it are exploratory. Do not re-run it for this work package. |
| 3 | **Independent external validation** | **UCLA**: done once for the CNNs; reserved for pre-specified VLM evaluations. **UCSF**: candidate *second* external cohort (unopened). Longer term: **PROMIS** (application needed) | Different country, vendor and selection. UCSF adds GE scanners, coil and b-value variety | UCSF: different population (biopsied MRI-positive only); PI-CAI-2B and Park et al. saw it; EmbeddingProstate is unclear. PROMIS: UCL; ProFound possibly overlaps. |
| 4 | **Segmentation and anatomy** | **PROMISE12** (open, Zenodo), **PROSTATE-3T / NCI-ISBI 2013**, **MSD Task05** (small), **Prostate158** (after the licence is clarified) | Public gland/zone masks for anatomy-stage questions | PROSTATEx-derived masks overlap PI-CAI. Count NCI-ISBI with its parents. UCSF has no zonal masks. |
| 5 | **VLM benchmarking** | PI-CAI (development and internal test; annotation-derived clinical text). UCLA only through a separately pre-specified protocol | Text must come from structured labels: none of these has real reports | Never call templated text "radiology reports". Check the encoder exposure tables first. |
| 6 | **Image–text representation learning** | No suitable open dataset with real reports was found. Candidates: MedRationale (if its text is released; PI-CAI-derived), PROMIS report forms (PDF; application), PROSTATE-DIAGNOSIS (small, old) | Real report text is the gap | Do not use UCSF: it has no reports. Any pretraining on PI-CAI makes PI-CAI non-external for that model. |
| 7 | **Future clinical collaboration** | A local hospital partner with reports and outcomes, under ethics approval. ProCAncer-I / EUCAIM federated access | Only route to real reports, PI-QUAL scores and follow-up | Needs IRB/ethics, data agreements, and probably a supervising clinician |

## UCSF: what would need to happen

See [UCSF_DATASET_FEASIBILITY.md §6](UCSF_DATASET_FEASIBILITY.md#6-conditions-before-ucsf-can-be-opened).
In short:
1. role approval;
2. a locked protocol written **before** download;
3. a human reads the DUA;
4. storage planned on D:;
5. a single look.

Its strongest use is a second external test of models that are **already
locked**. It is not a development set: using it for development would waste
its independence.

## Decisions requested from the lead

1. Accept the registry as authoritative (proposed D-24.27).
2. Confirm UCSF as an *unopened candidate* (no access request yet).
3. Choose whether PROMIS should be applied for (it needs a research
   application; a supervisor's support is likely needed).
4. Choose one segmentation set for anatomy-stage work (PROMISE12 is the
   simplest licence).
