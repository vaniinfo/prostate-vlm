# Future experiment (proposal only): sequence-specific encoders and late fusion

Status (2026-12-24): **proposal, not approved, not run.** The locked CNN
evaluation plan (HBV primary, 12 locked configurations) is unchanged. Late
fusion is **not** promoted to primary (decision D-24.15, confirmed by the
lead).

## 1. What we observed (exploratory, development data only)

In protocol-v2 cross-validation, we averaged the out-of-fold logits of the
three single-sequence CNNs (T2W, ADC, HBV) from the same seed. This "late
fusion" beat the 3-channel CNN ("early fusion") on the same patients:

| Seed | Late fusion pooled OOF AUROC (95% CI) | Early fusion (T2W+HBV+ADC) | DeLong p |
|---|---|---|---|
| 42 | 0.734 (0.699–0.767) | 0.700 | 0.043 |
| 43 | 0.736 (0.701–0.769) | 0.682 | 0.0004 |
| 44 | 0.724 (0.689–0.759) | 0.703 | 0.16 |

**Why this is not evidence for selecting late fusion:**
- **Not pre-declared.** Late fusion was not a candidate in the selection
  rule. Choosing it after seeing it win is selection after the fact.
- **Not a fair comparison.** It averages three models, so it uses 3× the
  parameters and compute and includes an ensembling effect. A 3-seed ensemble
  of one input might gain similarly; this was not tested.
- **Small margin.** It is about 0.01 above the selected HBV model (0.715
  pooled OOF), well inside the patient-sampling CI (about ± 0.035).

## 2. Hypotheses worth testing later

- **H-F1.** One shared 3-channel stem uses each sequence less well than
  separate encoders do. Reason: the sequences have different contrast,
  resolution and noise, and the shared stem mixes them at the first layer.
- **H-F2.** The late-fusion gain is mostly an ensembling effect, not a
  fusion effect.
- **H-F3.** Sequence-specific encoders with a learned fusion head (mid
  fusion) match or beat late averaging at lower cost.

## 3. Sketch of a pre-declared design (for a future approval)

| Item | Proposal |
|---|---|
| Data | Same development pool and the same 5 folds (`picai_dev_cv5_v1`). No test or external data for selection. |
| Arms | (a) early fusion (existing); (b) late fusion: mean of single-sequence logits; (c) late fusion with weights fitted in inner CV; (d) sequence-specific encoders + learned fusion head; (e) **control**: a 3-seed ensemble of the best single input, to separate ensembling from fusion |
| Seeds | ≥ 3, same as protocol v2 |
| Selection | Pre-declared rule and tolerance, as in EVALUATION_PROTOCOL §4.3. Compute-matched comparison reported alongside. |
| Reporting | Biopsy-verified subset, gland-volume comparator and compute, as for every v2 result |
| Test use | Only after a new lock and the lead's approval; listed in the registry as another look at the already-observed test set |
| Cost (estimate) | (b), (c) and (e) reuse existing OOF logits: CPU only, minutes. (d) needs new training: about 3–6 GPU-hours for 3 seeds. |

Arms (b), (c) and (e) need no new training. If approved, they are the
cheapest first step.
