# S05 limitations (known in advance)

**Status: PROPOSED (2026-12-25).**

1. **Confounded axes at UCLA.** Acquisition, mask source, reference
   standard, prevalence and negative spectrum all differ at once. S05 cannot
   attribute the external decline to any single cause, and it will not try.
2. **Exploratory by design.** Case review and stratified analyses generate
   hypotheses. Many strata are examined, so some apparent patterns will be
   chance. Every examined stratum is reported, not only the striking ones.
3. **UCLA is already observed.** Reviewing UCLA cases (if approved) uses up
   UCLA as a confirmatory cohort for these mechanisms. Confirmation needs
   untouched data, which the project does not yet have approved.
4. **Small subgroups.** At UCLA, 1.5 T, non-Siemens, 2D T2W and
   systematic-only subgroups have fewer than 20 patients per class.
5. **Reference-standard limits.**
   - PI-CAI negatives include 468 MRI-negative men without biopsy.
   - UCLA negatives are biopsy-only and GG1-rich.
   - Lesion-level truth at UCLA exists only as biopsy targets.
6. **Quality labels are moderately reproducible** (PI-QUAL κ about
   0.5–0.7). Automated descriptors are proxies, not validated labels.
7. **Zone information** for PI-CAI comes from AI zonal masks (verified only
   on a sample). UCLA has no zonal masks.
8. **Calculated vs acquired high-b (H5)** cannot be tested with current data:
   each cohort has only one type.
9. **One model family.** Findings concern the locked 3D CNNs. They may not
   apply to other architectures or to readers.
10. **Reader bias.** Unblinded second-pass attributions are subjective, and
    readers may favour plausible stories. The blinded first pass and the
    control strata reduce, but do not remove, this.
11. **Literature gaps.** No peer-reviewed study of misregistration effects
    on csPCa AI was found. The evidence on quality effects is mixed.
