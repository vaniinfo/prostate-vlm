# External cohort validation (Prostate-MRI-US-Biopsy)

Status: Phase 3 follow-up (2026-12-21).

- **Script:** `scripts/external_cohorts.py`.
- **Aggregate report:** `outputs/reports/prostate_mri_us_biopsy/external_cohorts_v1.json`.
- **Per-exam cohort file:** `data/splits/external_cohorts_v1.json`. It
  contains patient identifiers, so it is local only and never committed.

**What this cohort is for.** It is used only for the final external
evaluation. It never drives model, prompt, threshold or preprocessing choices
(see [EVALUATION_PROTOCOL.md](EVALUATION_PROTOCOL.md)). It is also not yet
locked: the lock is created only after all development choices are frozen.

## 1. Reconciling the "six unusable-DWI exams" with the Phase 2 cohort of 764

Phase 2 flagged about six exams with a non-diagnostic DWI acquisition, by
visual QA. That flag was informal. In Phase 3 we replaced it with objective,
label-independent rules, computed from QA metrics only.

| Sequence | Usable when | Unusable categories |
|---|---|---|
| T2W | present and readable | missing |
| ADC | present; field of view ≥ 50% of the T2W grid; ≤ 30% of gland voxels are zero; gland median ADC in [400, 2500] × 10⁻⁶ mm²/s | missing, `fov<50%`, `no_signal` (zero fraction > 30%), `implausible_values` (median outside range), `unchecked` (no gland mask, which only happens when T2W is missing) |
| HBV | present; field of view ≥ 50%; the paired ADC is not `no_signal` | missing, `fov<50%`, `dwi_non_diagnostic` |

**Why HBV follows the ADC.** HBV and ADC come from the same diffusion
acquisition. When the ADC shows the no-signal pattern, the whole DWI
acquisition is treated as non-diagnostic. An ADC that is wrong only in its
values (a unit or scaling problem) does not make the HBV unusable.

**Counts over all 1,037 exams.**

| Sequence | Usable | Missing | Other unusable |
|---|---|---|---|
| T2W | 1,016 | 21 | – |
| HBV | 990 | 39 | 5 non-diagnostic DWI, 3 FOV < 50% |
| ADC | 981 | 25 | 5 no signal, 3 FOV < 50%, 3 implausible values, 20 unchecked |

- 970 exams have all three sequences usable.
- **The "six" exams.** Under the objective rules, the informal "six" are:
  - 5 `no_signal` exams, where both ADC and HBV are unusable;
  - 1 exam whose gland median ADC was 323, which falls under
    `implausible_values`. Only its ADC is unusable.

**Reconciliation with the 764 patients selected in Phase 2.**

| Step | Patients |
|---|---|
| Phase 2 selection (earliest exam with T2W and a label in 180 days) | 764 |
| − ADC no signal + HBV non-diagnostic (both unusable) | −4 |
| − ADC and HBV both FOV < 50% | −3 |
| − ADC implausible values (HBV usable) | −3 |
| − label ambiguous (see §3) | −5 |
| + same patient's later exam becomes the earliest eligible exam | +1 |
| **Primary cohort (180 days)** | **750** |

The 10 exams with unusable sequences were therefore all in the Phase 2
selection. They are excluded from the primary cohort and kept in the
secondary cohort if their label is unambiguous.

## 2. Reference standard, interval direction and multiple biopsies

**Reference standard.**
- The label comes from MRI/US fusion and/or systematic biopsy cores in the
  dataset's biopsy table. Cores are linked to the MRI through the series UID.
- The label is csPCa = grade group ≥ 2, taking the maximum over all cores of
  the biopsy session.
- There is no prostatectomy reference in this dataset.

**Interval direction.**
- The interval is gap = biopsy session date − MRI date.
- Over all 1,263 linked sessions:

  | When the biopsy took place | Sessions |
  |---|---|
  | before the MRI | 0 |
  | on the MRI day | 0 |
  | 1–90 days after | 893 |
  | 91–180 days after | 67 |
  | 181–365 days after | 140 |
  | more than 365 days after | 163 |

  Every biopsy follows the MRI.

**Multiple biopsies.** Within the window, the *earliest* biopsy session after
the MRI defines the label. Later sessions (often surveillance) are ignored for
that exam.

**Multiple exams per patient.** The earliest eligible exam is used, so each
cohort has exactly one exam per patient.

**What "negative" means.**
- Negative means **no csPCa** (grade group 0 or 1), *not* "no cancer".
- In the 180-day primary cohort, the 368 negatives are 168 grade group 0 and
  200 grade group 1. More than half of the "negative" patients have low-grade
  cancer.
- Any text, prompt or metric that treats "negative" as "no cancer" is wrong
  for this dataset.

## 3. Ambiguous labels

- A negative label is **ambiguous** when the deciding session contains a core
  with cancer reported (cancer length or % cancer > 0) but no Gleason grade.
  That cancer could be grade group ≥ 2.
- In the biopsy sheet:
  - 24,783 cores, of which 19,710 have a blank Gleason grade (almost all of
    them benign);
  - 46 blank-Gleason cores report % cancer > 0, and 36 of these report
    cancer length > 0.
- This produces **7 ambiguous negative labels**, the same in all three
  windows. They are excluded from both cohorts. We do not guess their grade.

## 4. Biopsy-window sensitivity analysis

**Rules for this analysis.**
- Windows are counted from the MRI date.
- Exams must have a T2W.
- The window was **not** chosen from model performance. No model has been
  evaluated on this cohort.
- 180 days remains the provisional primary window.

| | 90 days | **180 days (primary)** | 365 days |
|---|---|---|---|
| Exams labelled (of 1,016 with T2W) | 892 | 952 | 984 |
| Exams with no biopsy in window | 124 | 64 | 32 |
| Ambiguous negative labels | 7 | 7 | 7 |
| Labelled exams, complete usable bpMRI | 849 | 901 | 931 |
| **Primary patients** | 711 | **750** | 771 |
| csPCa+ / csPCa− patients | 362 / 349 | **382 / 368** | 390 / 381 |
| Prevalence | 0.509 | **0.509** | 0.506 |
| Negatives: grade group 0 / 1 | 162 / 187 | 168 / 200 | 176 / 205 |
| MRI → biopsy gap, median (IQR) | 18 d (8–35) | 20.5 d (9–42) | 21 d (9–46) |
| Gap, max | 90 d | 177 d | 330 d |
| Sampling: systematic + fusion / fusion only / systematic only | 618 / 80 / 13 | 649 / 86 / 15 | 666 / 90 / 15 |
| Secondary patients (csPCa+) | 746 (387) | 793 (413) | 816 (423) |
| Label changes vs 180 d on the 180-day primary patients | 0 | – | 0 |

**Interpretation.**
- The window changes the cohort size (711–771), but not the prevalence or any
  label.
- The 90-day cohort is a strict subset with identical labels.
- The 365-day cohort adds 21 patients whose first biopsy came 6–12 months
  after the MRI. The images of those patients are the least time-matched.
- 180 days is a reasonable primary. 90 days and 365 days will be reported as
  sensitivity analyses at the final external evaluation, using the same
  locked model.

## 5. Final cohorts (180-day window)

| Cohort | Definition | Patients | csPCa+ | Prevalence | Content hash |
|---|---|---|---|---|---|
| `external_primary` | usable T2W + HBV + ADC, unambiguous label, earliest eligible exam per patient | 750 | 382 | 0.509 | `bd4867ba63e89fd1` |
| `external_secondary` | T2W + unambiguous label, earliest per patient; other sequences may be missing or unusable (robustness only) | 793 | 413 | 0.521 | `0a47297d5611a083` |

**Exclusions from the external primary cohort, over all 842 patients.**
- no exam with T2W;
- no biopsy within 180 days;
- an ambiguous label;
- no exam with complete usable bpMRI.

Each patient's exclusion reason is recorded in the local cohort file.

**Prevalence difference.**
- PI-CAI development cohorts have csPCa prevalence of about 0.28. The
  external primary cohort has 0.51.
- AUROC does not depend on prevalence. PPV, NPV, AUPRC and threshold-based
  accuracy do.
- These metrics are therefore also reported at a fixed reference prevalence.
  The rules are in [EVALUATION_PROTOCOL.md](EVALUATION_PROTOCOL.md) §4.

## 6. Crop-coverage limitations and pre-specified sensitivity analyses (2026-12-22)

**How coverage was measured.** Coverage is the fraction of a mask's voxels
that fall inside the model crop. It is measured exactly, by mapping voxel
centres, with no resampling.

**Exams below 0.9, in cohorts that are actually evaluated:**

| Dataset | Mask | Coverage | Size | csPCa | Cohorts |
|---|---|---|---|---|---|
| PI-CAI | AI gland masks (Yuan23 / HeviAI23) | 0.821 / 0.911 | very large gland (~149 mL) | negative | research train; development pool (CV training and held-out side). **Not** in the research test cohort. |
| Prostate-MRI-US-Biopsy | biopsy-target annotation | 0.882 (gland coverage 1.0) | 73 mL target | negative | external primary, secondary, 90 d, 365 d |
| Prostate-MRI-US-Biopsy | biopsy-target annotation | 0.896 (gland coverage 0.925) | 0.8 mL target | positive | external primary, secondary, 90 d, 365 d |

The failed PI-CAI exam (coverage 0.0) is already excluded from every cohort.

**Can these cases affect evaluation?**
- **PI-CAI exam.** It contributes 1 of 1,031 patients to the CV held-out pool
  and 1 of 883 training patients, and it does not affect the test cohort. Its
  effect on any AUROC is bounded by one negative patient. With 739 negatives,
  that is at most about 0.0014.
- **External exams.** In both, at least 88% of the target is inside the crop,
  so the image evidence is largely present. One negative (of 368) and one
  positive (of 382) bound the effect on AUROC at about 1/368 + 1/382 ≈ 0.005.

**Pre-specified sensitivity analyses.** These are reported next to the primary
results. They are never used to choose models.
1. **PI-CAI.** Exclude exams with **AI** gland coverage < 0.9 by either mask.
   This uses only the image and the AI masks, with no annotation or label, so
   it could also be applied at inference.
2. **External.** Exclude exams with gland coverage < 0.95 *or* target coverage
   < 0.9. The target masks are annotations, not outcome labels, but they are
   not available at inference. So this analysis is descriptive only and does
   not define the primary cohort.

The primary cohorts stay as locked
(`configs/locks/external_cohorts_v1.lock.json`).

## 7. Cohort-definition lock

The external cohort definitions were locked on 2026-12-22, before any model
was evaluated on external data. The lock file stores hashes and counts only:

| Cohort | Patients | csPCa+ | Hash (16) |
|---|---|---|---|
| `external_primary` (180 d) | 750 | 382 | `bd4867ba63e89fd1` |
| `external_secondary` | 793 | 413 | `0a47297d5611a083` |
| `external_primary_90d` | 711 | 362 | `054e826ebc16a84b` |
| `external_primary_365d` | 771 | 390 | `7968f6564b264514` |

- Any external evaluation must pass `verify_cohort_definition` against this
  lock.
- External results may not change these definitions.
- The 90- and 365-day cohorts are used only as pre-specified sensitivity
  analyses.
