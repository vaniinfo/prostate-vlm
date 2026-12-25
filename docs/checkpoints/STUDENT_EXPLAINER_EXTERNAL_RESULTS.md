# What happened when we tested our model at another hospital?

*A plain-language explanation of the checkpoint 5 results, for the student
team. The detailed numbers are in
[PHASE_3_CHECKPOINT_5_REPORT.md](PHASE_3_CHECKPOINT_5_REPORT.md).*

## The short version

Our model looked decent on the data it came from: a score of about **0.71**
on PI-CAI, a public dataset from hospitals in the Netherlands. On patients
from a completely different hospital (UCLA, in the USA), it scored only
**0.58**. A coin flip scores 0.50. Prostate size alone scored **0.61** at UCLA,
a little better than our model.

That is disappointing, but it is a **real and important scientific result**.
It is exactly why we tested at another hospital.

## What the scores mean

The score is the **AUROC**. Take one patient who has significant cancer and
one who doesn't. AUROC is the chance that the model gives the cancer patient
the higher score.

| AUROC | Meaning |
|---|---|
| 0.50 | No better than guessing |
| 0.58 | Our model at UCLA: slightly better than guessing |
| 0.61 | Prostate size alone at UCLA |
| 0.71 | Our model on the Dutch PI-CAI data |
| about 0.70 | UCLA radiologists' own lesion score on these patients (not a fair comparison, explained below) |

The ± and the "CI" (confidence interval) show how sure we are. Our score at
UCLA could plausibly be anywhere from about 0.54 to 0.61.

## Why did the score drop?

We can't prove which reason matters most, but several things changed at
once:

1. **Different scanners and settings.** The "HBV" images (a special kind of
   MRI that highlights dense tissue) were made differently at UCLA. To the
   model, they "look" different, even where a human reader might not notice
   much difference. Our check showed the model's raw scores at UCLA were shifted
   upwards compared with the Dutch data.
2. **Harder patients.** At UCLA, many patients without significant cancer
   still had *low-grade* cancer (grade group 1). Telling grade 1 apart from
   grade 2+ is much harder than telling cancer apart from healthy tissue. In
   the Dutch data, most negatives were benign.
3. **More cancer overall.** About half of the UCLA patients had significant
   cancer, against about a quarter in PI-CAI. That doesn't change AUROC
   much, but it does break the model's "probabilities".

## The two "alarm" settings (method A and method C)

A model also needs a **cut-off**: above it, we say "flag this patient". We
set the cut-off in advance to catch 90% of cancers.

| | Catches cancers (sensitivity) | Correctly clears healthy (specificity) | Patients flagged |
|---|---|---|---|
| Method A (one model, its own cut-off) | 92% | 12% | about 90% |
| Method C (5 smaller models averaged) | 96% | 6% | about 95% |

- Method C catches a few more cancers, but only because it flags almost
  **everyone**.
- An alarm that goes off for 95 out of 100 people isn't useful, even if it
  catches nearly every cancer.
- **Lesson:** never look at sensitivity alone. Always check specificity too.

## Did we do anything wrong?

No. We did what good research requires:

- **We fixed everything before looking.** The models, cut-offs and
  statistics were all decided and "locked" with digital fingerprints before
  the UCLA data was used. That way, nobody can accuse us of tweaking things
  to look better.
- **We looked once**, and we are not allowed to re-tune the models on UCLA
  now. Doing so would make the UCLA test meaningless.
- **We are reporting the bad news in full.** Many published medical-AI
  papers only test on data from the same hospital. Our result shows why that
  can be misleading.

## Why isn't the UCLA radiologist score a fair comparison?

The doctors chose where to put the biopsy needles partly *because* of their
own lesion scores. So their score helped decide the "right answer" we test
against. It is useful context, but not a fair race.

## What happens next?

Your project lead will decide. Possible directions:

- study how to make the model more robust to scanner differences, using only
  the training data, and then test again in a new, pre-planned way;
- run the planned tests of the newer vision-language models (MedSigLIP,
  MedGemma). These will get their **own** pre-planned rules. The CNN's UCLA
  result does not decide what we do with them.
- talk with the radiologist about what a useful model would actually need to
  do.

## Key words

| Term | Meaning |
|---|---|
| **External validation** | Testing on data from a different place than the training data |
| **Domain shift** | When new data "looks" different to the model (other scanners, settings) |
| **Pre-registration / lock** | Writing down the plan before seeing results, so results can't steer it |
| **Sensitivity / specificity** | How many sick people are caught / how many healthy people are correctly cleared |
| **Gland volume** | The size of the prostate. Larger prostates are less often cancerous in these data, so size alone is a surprisingly strong baseline. |
