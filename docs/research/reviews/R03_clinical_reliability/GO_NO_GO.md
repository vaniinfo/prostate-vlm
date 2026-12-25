# R03 potential contribution and go/no-go recommendation (scoping stage, 2026-12-25)

**Status: PROPOSED, for the lead's decision. This file makes no novelty
claim.**

## 1. Is a systematic review or quantitative synthesis feasible?

| Possible synthesis | Feasible? | Why |
|---|---|---|
| Pooled internal → external AUROC drop | **No, not as the primary analysis** | Enough studies give a same-metric pair (25), but "internal" means different things (cross-validation, held-out set, challenge test, training performance). Tasks differ (patient vs lesion level; restricted populations). Reference standards differ. Cohorts are reused (PROSTATEx is the "external" set in at least 6 studies). No study reports the variance of the difference. Differences in case mix get mixed up with true transfer loss. It would add little to the pooled external AUCs that already exist |
| Pooled calibration | **No** | Only 5 of 67 studies report any calibration measure, and they use different measures. At most 2 are external and multi-site |
| Threshold transfer | **Descriptive table only** | 17 qualify, but 9 are vendor categories with different meanings. Only 8 academic models used a probability threshold set in advance |
| Clinical comparators | **Narrative only** | 9 of 67 studies |
| Prospective evidence | **Nothing to synthesise** | 1 prospective study, 4 partly prospective |

## 2. Potential contribution (not verified as new)

A reporting audit of reliability practice since Rouvière 2023:
- calibration in 7% of studies;
- a threshold set in advance in 16% of academic models;
- a clinical baseline in 13%;
- prospective designs in 1.5%;
- confusion of terms between calibration and threshold resetting;
- public collections reused as the "external" test set.

**Overlap with existing reviews is MEDIUM–HIGH** (see
[EXISTING_REVIEW_OVERLAP.md](EXISTING_REVIEW_OVERLAP.md)).

## 3. Recommendation

1. **Quantitative systematic review or meta-analysis: NO-GO.**
2. **Preferred: merge R03 into R02** as a "validation and reliability
   reporting" chapter.
   - R02 already covers reference standards, leakage, overlapping collections
     and generalizability.
   - The audit counts above fit naturally beside R02's dataset taxonomy.
   - Merging avoids competing head-on with Rouvière 2023 and the ESUR report.
   - The R04 "incremental value over simple comparators" question would join
     the same chapter (see the
     [R04 recommendation](../R04_quantitative_imaging/EXISTING_REVIEWS_AND_RECOMMENDATION.md)).
3. **Add a short section to R01** on evaluation standards for foundation
   models and VLMs: calibration and external testing are rarely reported.
4. **Standalone R03: a weak, conditional go only.** It would need all of the
   following:
   1. The full texts of Rouvière 2023, Gete 2026 and Pakpoor 2026 confirm that
      they do not already tabulate calibration, threshold transfer and
      clinical comparators.
   2. The search is extended to Embase and Web of Science, with dual
      screening.
   3. The review is framed as a reporting audit against TRIPOD+AI and
      PROBAST+AI, not as an accuracy review.

## 4. Our own findings

The project's PI-CAI → UCLA results may be used as **motivation** in an
introduction, labelled as the project's own data. They are not evidence from
the published literature, and they are not counted anywhere in this review.
They include:
- the external AUROC drop;
- the threshold instability (D-24.18);
- the gland-volume baseline.
