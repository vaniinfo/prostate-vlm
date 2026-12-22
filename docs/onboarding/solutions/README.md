# Solutions — INSTRUCTOR / MENTOR ONLY

> **Students:** please close this folder. The exercises are designed so that the struggle *is* the learning. If you are stuck, ask your mentor for a hint instead.

## Visibility warning — please read

**The Prostate-VLM GitHub repository is public.** If this `solutions/` folder is committed and pushed, **anyone, including every student, can read it**. Placing it in a folder labelled "instructor-only" is an honour system, not access control.

Options for the project lead to choose from:

| Option | Separation | Effort |
|---|---|---|
| A. Keep `solutions/` in a **separate private repository** that only mentors can access, and remove it from this repo | Real | Low: move the folder once |
| B. Keep `solutions/` **out of Git entirely** (e.g. add `docs/onboarding/solutions/` to `.gitignore` and share files privately) | Real, but easy to lose | Low |
| C. Commit it here and rely on the honour system | None | None |

Option A is recommended. This decision belongs to the project lead and has deliberately not been made in these files.

## Contents

| File | What it is |
|---|---|
| [`EXERCISE_SOLUTIONS.md`](EXERCISE_SOLUTIONS.md) | For every exercise B1–A6, P1, P2 and P3: approach, where the code is, the output we actually observed, and a grading rubric. Also includes B6's model written answer. |
| [`beginner_solutions.py`](beginner_solutions.py) | Runnable reference for B1–B5 (about 2 s on CPU) |
| [`intermediate_solutions.py`](intermediate_solutions.py) | Runnable reference for I1–I7 (about 10 s on CPU) |
| [`advanced_solutions.py`](advanced_solutions.py) | Runnable reference for A1–A6, including the 6-run ablation (about 25 s on CPU) |
| [`phase2_mri_data_solutions.py`](phase2_mri_data_solutions.py) | Runnable reference for the project-data exercise P1 (about 2–7 s on CPU; builds its own synthetic PI-CAI-like phantoms, optional `--picai-root`) |
| [`phase3_evaluation_solutions.py`](phase3_evaluation_solutions.py) | Runnable reference for the project-evaluation exercise P2 (about 5 s on CPU, 11 s with the CNN part; all data synthetic and generated in memory; part 9 needs PyTorch + MONAI, or use `--skip-cnn`) |
| [`phase3_validation_solutions.py`](phase3_validation_solutions.py) | Runnable reference for the project-validation exercise P3 (about 26 s on CPU; all data synthetic and generated in memory; needs PyTorch because `prostate_vlm.training.cv` imports it) |
| Knowledge-check answer key | Maintained separately in this folder by the curriculum maintainers |

Run them from the repository root:

```bash
python docs/onboarding/exercises/synthetic_prostate.py --out data/synthetic_onboarding --nifti --mha
python docs/onboarding/solutions/beginner_solutions.py --data data/synthetic_onboarding
python docs/onboarding/solutions/intermediate_solutions.py --data data/synthetic_onboarding
python docs/onboarding/solutions/advanced_solutions.py            # generates 300 patients in memory
python docs/onboarding/solutions/phase2_mri_data_solutions.py     # P1; needs the imaging extra
python docs/onboarding/solutions/phase3_evaluation_solutions.py   # P2; add --skip-cnn without PyTorch/MONAI
python docs/onboarding/solutions/phase3_validation_solutions.py   # P3; needs PyTorch
```

All outputs go to `outputs/onboarding/` (ignored by Git). The scripts are seeded. On CPU with torch 2.16, we got identical numbers on repeated runs. Other torch versions or GPUs may differ in the last decimals.

## How to grade

1. **Process over numbers.** A student whose numbers differ but who can explain *why* (different pooling, a different but valid split, another seed) has met the objective.
2. **Check the non-negotiables.** These are the habits that matter on real data:
   - patient-level splitting (I7, I1, I2, A3–A6);
   - preprocessing statistics (scaler, vocabulary) fitted on training data only;
   - metrics reported together with *n*, the unit of analysis (patient or slice) and the chance level;
   - no claims stronger than the evidence (A5, A6);
   - no data or outputs committed (`git status` before every commit).
3. **Use the rubric** in `EXERCISE_SOLUTIONS.md`: *Meets*, *Partially meets*, *Not yet*. "Not yet" is normal on a first attempt; return it with one concrete hint.
4. **Ask one "why" question per exercise**, for example: "Why does `BCEWithLogitsLoss` need `pos_weight` here?" The answer tells you more than the code does.
5. **Language check.** The synthetic text is *templated, annotation-derived report-like text*. If a student calls it "radiology reports" in written work, correct it. The distinction matters for how the project's results may be described.

## Maintenance

If `synthetic_prostate.py` changes (constants, prevalence, random-draw order), the expected outputs in `HANDS_ON_EXERCISES.md` and `EXERCISE_SOLUTIONS.md` will change. Re-run all three scripts and update both documents in the same pull request.
