"""Starter code for exercise P1 "Your first prostate MRI exam" (Phase 2 data skills).

Instructions: docs/onboarding/HANDS_ON_EXERCISES.md (section P1).

1. Install the imaging extra once:  pip install -e ".[dev,imaging,viz]"
2. Run from the repository root:

       python docs/onboarding/exercises/phase2_mri_data.py

   Unfinished parts print TODO; finished parts print their results.
3. Replace each ``raise NotImplementedError`` with your code, one part at a time.

DATA. By default the script builds SYNTHETIC phantoms with
``prostate_vlm.data.synthetic.make_fake_picai`` in a temporary folder (deleted
at the end). They copy the PI-CAI file names and the voxel spacing of real
biparametric MRI, but they are simple geometric shapes: NOT MRI, and nothing
learned from them applies to patients.

If your mentor has approved it and you have downloaded PI-CAI (Module 9), you
can run the same code on a few real exams:

       python docs/onboarding/exercises/phase2_mri_data.py \
           --picai-root <data_root>/raw/picai --n-cases 2

Figures go to ``--out`` (default ``outputs/onboarding/phase2``), which Git
ignores. Real-data figures show patient images: never commit or share them.
"""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save figures to files instead of opening windows
import matplotlib.pyplot as plt  # noqa: E402, F401  (you will need plt)
import numpy as np  # noqa: E402

from prostate_vlm.data import io, picai, sequences  # noqa: E402, F401
from prostate_vlm.data import preprocessing as pp  # noqa: E402, F401
from prostate_vlm.data import splitting as sp  # noqa: E402
from prostate_vlm.data.synthetic import make_fake_picai  # noqa: E402
from prostate_vlm.data.visualization import checkerboard, qa_figure  # noqa: E402, F401

# --------------------------------------------------------------------------- helpers (given)
# You do not need to change these. Read them: they show how the data package is used.


def prepare_records(picai_root: Path | None, n_cases: int, tmp: Path):
    """Return (raw_root, records). Synthetic phantoms unless ``picai_root`` is given.

    A *record* (``prostate_vlm.data.contract.ExamRecord``) describes one exam:
    patient ID, exam ID, the file of each sequence, the labels and the masks.
    """
    if picai_root is None:
        root = make_fake_picai(tmp / "picai")
        print(f"[data] synthetic phantoms written to a temporary folder ({root.name}/)")
        print("[data] REMINDER: geometric phantoms, not MRI. No medical conclusions.")
        records, _ = picai.build_records(root)
        return root, records
    found, _ = picai.scan_images(picai_root / "images")
    cases = sorted(found)[:n_cases]
    if not cases:
        raise SystemExit(f"No PI-CAI .mha files found under {picai_root / 'images'}")
    records, _ = picai.build_records(picai_root, cases=cases)
    print(f"[data] real PI-CAI: {len(records)} exam(s). Figures contain patient images.")
    return picai_root, records


def load_exam(root: Path, record) -> tuple[dict, dict]:
    """Read every sequence and annotation of one exam as SimpleITK images.

    Returns ``(images, masks)``: ``images["T2W"]``, ``images["HBV"]``,
    ``images["ADC"]``; ``masks["lesion_mask"]`` (expert) and ``masks["gland_mask"]`` (AI).
    """
    images = {seq: io.read_image(root / s.path) for seq, s in record.sequences.items()}
    masks = {}
    for ann in record.annotations:
        # keep the first (preferred) file of each kind; skip AI-derived lesion masks
        if ann.kind == "lesion_mask" and ann.origin != "human_expert":
            continue
        if ann.kind not in masks:
            masks[ann.kind] = io.read_image(root / ann.path)
    return images, masks


def pick_exam(records):
    """An exam with T2W + HBV + ADC, preferring a csPCa-positive one with an expert mask."""
    complete = [r for r in records if not r.missing_sequences]
    if not complete:
        raise SystemExit("None of the selected exams has all of T2W, HBV and ADC.")
    for r in complete:
        if r.case_cspca and r.mask_lesions:
            return r
    return complete[0]


def simulated_cohort(n_patients: int = 100, seed: int = 0) -> list[sp.SplitUnit]:
    """Split units for a made-up cohort: about 15% of patients have two exams.
    IDs are invented (SIM-xxx); there is no image behind them."""
    rng = np.random.default_rng(seed)
    units = []
    for i in range(n_patients):
        pid = f"SIM-{i:03d}"
        positive = rng.random() < 0.28
        for e in range(2 if rng.random() < 0.15 else 1):
            units.append(sp.SplitUnit("sim", pid, f"{pid}-E{e}", f"csPCa={positive}"))
    return units


# --------------------------------------------------------------------------- P1 load


def part1_describe_image(img, name: str = "T2W") -> dict:
    """Part 1: describe where a volume sits in physical space.

    Print and return a dict with: ``size_xyz`` (``img.GetSize()``), ``spacing_xyz``
    (``img.GetSpacing()``), ``origin_mm`` (``img.GetOrigin()``), ``direction``
    (``img.GetDirection()``) and ``array_shape_zyx`` (shape of ``io.to_array(img)``).
    Also print the physical position of voxel (0, 0, 0) with
    ``img.TransformIndexToPhysicalPoint((0, 0, 0))``.

    Question for your notes: why is the array shape the header size *reversed*?
    """
    raise NotImplementedError("P1.1")


# --------------------------------------------------------------------------- P2 sequences


DICOM_EXAMPLES = [
    # (SeriesDescription, b-value) -- typical strings, not taken from any patient
    ("t2_tse_tra", None),
    ("ep2d_diff_b50_400_800_tra_ADC", None),
    ("ep2d_diff_b1400_tra", 1400),
    ("ep2d_diff_b50_tra", 50),
    ("localizer", None),
    ("t2 dwi combined", None),
]


def part2_identify_sequences(file_paths: list[Path]) -> dict[str, Path]:
    """Part 2: which file is T2W, which is HBV (high-b DWI), which is ADC?

    a) For each path call ``sequences.parse_picai_filename(path)``. It returns
       ``None`` or ``(patient_id, study_id, match)``; ``match.sequence`` is e.g.
       ``"T2W"`` and ``match.reason`` says why. Return ``{sequence: path}``.
    b) Check that every name in ``sequences.BPMRI`` was found.
    c) For each ``(description, b)`` in ``DICOM_EXAMPLES`` call
       ``sequences.identify_from_dicom(series_description=..., b_value=...)`` and
       print ``m.sequence``, ``m.ambiguous`` and ``m.reason``. Which ones are
       flagged as UNKNOWN, and why is that better than a guess?
    """
    raise NotImplementedError("P1.2")


# --------------------------------------------------------------------------- P3 dimensions


def part3_compare_grids(images: dict) -> dict[str, tuple[float, ...]]:
    """Part 3: compare the voxel grids of T2W, HBV and ADC.

    For each sequence print size (x, y, z), spacing (mm), physical extent
    (size x spacing, in mm) and the volume of one voxel (mm^3). Hint:
    ``io.image_geometry(img)`` has ``.size``, ``.spacing`` and ``.physical_extent_mm``.
    Return ``{sequence: physical_extent_mm}``.

    Then print how many T2W voxels fit into one ADC voxel.
    """
    raise NotImplementedError("P1.3")


# --------------------------------------------------------------------------- P4 slices


def part4_corresponding_slices(images: dict, masks: dict, out_dir: Path, title: str) -> Path:
    """Part 4: show the *same anatomical slice* in T2W, HBV and ADC.

    a) Take the centre voxel of T2W (``[s // 2 for s in t2w.GetSize()]``), convert it
       to millimetres with ``t2w.TransformIndexToPhysicalPoint``, and convert that point
       back to an ADC voxel with ``adc.TransformPhysicalPointToIndex``. Print both indices.
    b) ``pp.resample_to_reference(adc, t2w, "linear")`` puts ADC on the T2W grid.
       Check the result with ``io.same_grid(resampled, t2w)``.
    c) Save a QA figure with ``qa_figure(images, lesion_mask=..., gland_mask=...,
       title=title, out_path=out_dir / "p4_corresponding_slices.png")`` and return the path.
       Look at the checkerboard panel: do the edges line up?
    """
    raise NotImplementedError("P1.4")


def part4b_resampling_is_not_registration(out_dir: Path, tmp: Path) -> Path:
    """Part 4b (synthetic only): what if the patient moved between sequences?

    ``make_fake_picai(tmp / "moved", shift_adc_mm=6.0)`` builds phantoms whose ADC is
    shifted 6 mm sideways. Resample that ADC onto its T2W grid, take the middle slice
    of both, and save ``checkerboard(t2w_slice, adc_slice)`` (normalise both to 0-1
    first) as ``out_dir / "p4_misaligned_checkerboard.png"``.
    Optional: ``pp.estimate_misalignment(t2w, adc)`` estimates the shift in mm.
    """
    raise NotImplementedError("P1.4b")


# --------------------------------------------------------------------------- P5 overlay


def part5_overlay_lesion(images: dict, masks: dict, out_dir: Path) -> Path | None:
    """Part 5: draw the expert lesion outline on T2W and ADC.

    a) Print the unique values of the lesion mask (``np.unique(io.to_array(mask))``).
       In PI-CAI "resampled" masks, 2-5 means the ISUP grade group of the lesion.
    b) Resample the mask onto the ADC grid twice, with ``"nearest"`` and with
       ``"linear"`` interpolation. Print the unique values of each. Which one
       invents label values that do not exist?
    c) Find the T2W slice with the most lesion voxels. Plot that slice of T2W and of
       ADC (resampled to T2W) side by side with ``plt.contour(lesion_slice > 0,
       levels=[0.5], colors="red")``. Save to ``out_dir / "p5_lesion_overlay.png"``.
    Return the path, or ``None`` if the exam has no lesion mask.
    """
    raise NotImplementedError("P1.5")


# --------------------------------------------------------------------------- P6 splitting


def part6_leaky_exam_split(units: list[sp.SplitUnit], seed: int = 0) -> sp.SplitManifest:
    """Part 6a (wrong on purpose): split *exams*, not patients.

    Shuffle the units with ``np.random.default_rng(seed).permutation(len(units))``,
    give the first 60% to "train", the next 20% to "val" and the rest to "test".
    Return ``sp.SplitManifest("leaky", seed, "random_exams", {}, assignments)`` where
    ``assignments`` maps ``unit.exam_key`` to the split name.
    """
    raise NotImplementedError("P1.6a")


def part6_patient_split(units: list[sp.SplitUnit], seed: int = 0) -> sp.SplitManifest:
    """Part 6b (right): use ``sp.make_development_split(units, seed=seed, n_folds=5,
    test_folds=(0,), val_folds=(1,))``. It keeps every exam of a patient together."""
    raise NotImplementedError("P1.6b")


def part6_report(records) -> None:
    """Part 6c (given): run the leakage checks on both splits."""
    units = simulated_cohort()
    n_pat = len({u.patient_key for u in units})
    print(f"[P1.6] simulated cohort: {len(units)} exams from {n_pat} patients")
    for name, make in (
        ("exam-level (leaky)", part6_leaky_exam_split),
        ("patient-level", part6_patient_split),
    ):
        try:
            manifest = make(units)
        except NotImplementedError:
            print(f"[P1.6] {name}: TODO - not implemented yet")
            continue
        report = sp.check_leakage(manifest)
        print(f"[P1.6] {name}: {'PASS' if report.passed else 'FAIL'}")
        for line in report.summary_lines():
            print(f"[P1.6]     {line}")
    # TODO (your notes): call part6_patient_split twice with the same seed and compare
    # .content_hash(). Then find the patient in `records` who has two exams and check
    # that both exams landed in the same split.


# --------------------------------------------------------------------------- main


def main() -> None:
    ap = argparse.ArgumentParser(description="Exercise P1: your first prostate MRI exam")
    ap.add_argument("--picai-root", type=Path, default=None, help="<data_root>/raw/picai")
    ap.add_argument("--n-cases", type=int, default=2, help="exams to read with --picai-root")
    ap.add_argument("--out", type=Path, default=Path("outputs/onboarding/phase2"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp_name:
        tmp = Path(tmp_name)
        root, records = prepare_records(args.picai_root, args.n_cases, tmp)
        rec = pick_exam(records)
        images, masks = load_exam(root, rec)
        print(f"[data] exam {rec.key}: csPCa={rec.case_cspca}, sequences {sorted(images)}")
        files = [root / s.path for s in rec.sequences.values()]

        steps = [
            ("P1.1", lambda: part1_describe_image(images["T2W"], "T2W")),
            ("P1.2", lambda: part2_identify_sequences(files)),
            ("P1.3", lambda: part3_compare_grids(images)),
            ("P1.4", lambda: part4_corresponding_slices(images, masks, args.out, rec.key)),
            ("P1.5", lambda: part5_overlay_lesion(images, masks, args.out)),
            ("P1.6", lambda: part6_report(records)),
        ]
        if args.picai_root is None:
            steps.insert(4, ("P1.4b", lambda: part4b_resampling_is_not_registration(args.out, tmp)))
        for name, step in steps:
            try:
                step()
                print(f"[{name}] done")
            except NotImplementedError:
                print(f"[{name}] TODO - not implemented yet")


if __name__ == "__main__":
    main()
