"""Lock the external cohort definitions (write-once) before any external evaluation.

Records the content hash and counts (no exam keys) of the primary external
cohort (180-day window), the secondary robustness cohort and the pre-specified
90/365-day sensitivity cohorts in ``configs/locks/external_cohorts_v1.lock.json``
(committed). Any later external evaluation must call
``verify_cohort_definition`` against this file.
"""

from __future__ import annotations

from pathlib import Path

from prostate_vlm.evaluation.cohorts import PRIMARY_EXTERNAL, load_cohorts, lock_cohort_definitions

ROOT = Path(__file__).resolve().parents[1]
NAMES = ["external_primary", "external_secondary", "external_primary_90d", "external_primary_365d"]


def main() -> None:
    co = load_cohorts(ROOT / "data/splits/eval_cohorts_v1.json")
    path = lock_cohort_definitions(
        ROOT / "configs/locks/external_cohorts_v1.lock.json",
        [co[n] for n in NAMES],
        PRIMARY_EXTERNAL,
        notes=(
            "Primary: complete usable bpMRI, unambiguous label, earliest eligible exam per "
            "patient, biopsy within 180 days after MRI (csPCa = grade group >= 2; negative = "
            "no csPCa, not no cancer). Secondary: T2W + unambiguous label (robustness). "
            "90d/365d: pre-specified sensitivity analyses. Locked before any model was "
            "evaluated on external data; external results may not change these definitions."
        ),
    )
    print(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
