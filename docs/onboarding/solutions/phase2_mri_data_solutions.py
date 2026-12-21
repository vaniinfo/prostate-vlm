"""Reference solution for exercise P1 "Your first prostate MRI exam" -- MENTORS ONLY.

Instructions: docs/onboarding/HANDS_ON_EXERCISES.md (section P1).
Starter version: docs/onboarding/exercises/phase2_mri_data.py

Run from the repository root:

    .venv/Scripts/python docs/onboarding/solutions/phase2_mri_data_solutions.py
    # optional, only if you have downloaded PI-CAI (see Module 9):
    .venv/Scripts/python docs/onboarding/solutions/phase2_mri_data_solutions.py \
        --picai-root <data_root>/raw/picai --n-cases 2

By default the data are SYNTHETIC geometric phantoms made by
``prostate_vlm.data.synthetic.make_fake_picai`` in a temporary folder that is
deleted at the end. They copy the PI-CAI file layout and the voxel spacing of
real bpMRI, but they are NOT MRI and say nothing about real patients.

Figures go to ``--out`` (default ``outputs/onboarding/phase2``), which Git
ignores. With ``--picai-root`` the figures show real patient images: keep them
on your computer, never commit or share them.
"""

from __future__ import annotations

import argparse
import tempfile
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from prostate_vlm.data import io, picai, sequences  # noqa: E402
from prostate_vlm.data import preprocessing as pp  # noqa: E402
from prostate_vlm.data import splitting as sp  # noqa: E402
from prostate_vlm.data.synthetic import make_fake_picai  # noqa: E402
from prostate_vlm.data.visualization import checkerboard, qa_figure  # noqa: E402

# --------------------------------------------------------------------------- helpers (given)


def prepare_records(picai_root: Path | None, n_cases: int, tmp: Path):
    """Return (raw_root, records). Synthetic phantoms unless ``picai_root`` is given."""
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
    """Read every sequence and annotation of one exam record as SimpleITK images."""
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
    """Part 1: header geometry and array layout of one volume."""
    arr = io.to_array(img)
    info = {
        "size_xyz": img.GetSize(),
        "spacing_xyz": img.GetSpacing(),
        "origin_mm": img.GetOrigin(),
        "direction": img.GetDirection(),
        "array_shape_zyx": arr.shape,
        "dtype": str(arr.dtype),
    }
    print(f"[P1.1] {name}: size (x, y, z)        = {info['size_xyz']}")
    print(
        f"[P1.1] {name}: spacing (x, y, z) mm  = {tuple(round(s, 3) for s in info['spacing_xyz'])}"
    )
    print(f"[P1.1] {name}: origin (mm)           = {tuple(round(o, 2) for o in info['origin_mm'])}")
    print(f"[P1.1] {name}: direction (3x3)       = {tuple(round(d, 3) for d in info['direction'])}")
    print(f"[P1.1] {name}: orientation code      = {io.image_geometry(img).orientation}")
    print(f"[P1.1] {name}: NumPy array [z, y, x] = {info['array_shape_zyx']} {info['dtype']}")
    # index -> physical point: the corner voxel sits exactly at the origin
    print(f"[P1.1] {name}: voxel (0, 0, 0) is at {img.TransformIndexToPhysicalPoint((0, 0, 0))} mm")
    return info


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
    """Part 2: name -> sequence via the PI-CAI filename convention, then the DICOM heuristic."""
    found = {}
    for p in sorted(file_paths):
        parsed = sequences.parse_picai_filename(p)
        if parsed is None:
            print(f"[P1.2] {p.name}: does not follow <patient>_<study>_<seq>.mha -> skipped")
            continue
        patient, study, match = parsed
        print(
            f"[P1.2] {p.name:28s} -> patient {patient}, study {study}, "
            f"{match.sequence:4s} ({match.reason})"
        )
        if not match.ambiguous:
            found[match.sequence] = p
    missing = [s for s in sequences.BPMRI if s not in found]
    print(f"[P1.2] bpMRI complete: {not missing}  (missing: {missing})")

    print("[P1.2] DICOM header heuristic (used when there is no naming convention):")
    for desc, b in DICOM_EXAMPLES:
        m = sequences.identify_from_dicom(series_description=desc, b_value=b)
        flag = "FLAGGED for a human" if m.ambiguous else "ok"
        print(f"[P1.2]   {desc!r:36s} b={b!s:5s} -> {m.sequence:8s} {flag}: {m.reason}")
    return found


# --------------------------------------------------------------------------- P3 dimensions


def part3_compare_grids(images: dict) -> dict[str, tuple[float, ...]]:
    """Part 3: size, spacing, physical extent and voxel volume per sequence."""
    print(f"[P1.3] {'seq':4s} {'size (x,y,z)':16s} {'spacing mm':20s} {'extent mm':22s} voxel mm^3")
    extents = {}
    for name in ("T2W", "HBV", "ADC"):
        if name not in images:
            continue
        g = io.image_geometry(images[name])
        extents[name] = g.physical_extent_mm
        vox = float(np.prod(g.spacing))
        print(
            f"[P1.3] {name:4s} {str(g.size):16s} {str(g.spacing):20s} "
            f"{str(tuple(round(e, 1) for e in g.physical_extent_mm)):22s} {vox:.3f}"
        )
    if "T2W" in images and "ADC" in images:
        ratio = np.prod(images["ADC"].GetSpacing()) / np.prod(images["T2W"].GetSpacing())
        print(f"[P1.3] one ADC voxel covers the volume of {ratio:.0f} T2W voxels")
    return extents


# --------------------------------------------------------------------------- P4 slices


def part4_corresponding_slices(images: dict, masks: dict, out_dir: Path, title: str) -> Path:
    """Part 4: put HBV/ADC on the T2W grid and show the same anatomical slice."""
    t2w, adc = images["T2W"], images["ADC"]
    # Same physical point -> different voxel index in each sequence
    centre_idx = [s // 2 for s in t2w.GetSize()]
    point = t2w.TransformIndexToPhysicalPoint(centre_idx)
    adc_idx = adc.TransformPhysicalPointToIndex(point)
    rounded = tuple(round(c, 2) for c in point)
    print(f"[P1.4] T2W voxel {tuple(centre_idx)} = {rounded} mm = ADC voxel {adc_idx}")

    adc_on_t2w = pp.resample_to_reference(adc, t2w, "linear")
    print(
        f"[P1.4] ADC resampled onto the T2W grid: size {adc_on_t2w.GetSize()}, "
        f"same grid as T2W: {io.same_grid(adc_on_t2w, t2w)}"
    )
    path = out_dir / "p4_corresponding_slices.png"
    qa_figure(
        images,
        lesion_mask=masks.get("lesion_mask"),
        gland_mask=masks.get("gland_mask"),
        title=title,
        out_path=path,
    )
    print(f"[P1.4] QA figure (T2W | HBV | ADC | checkerboard) -> {path}")
    return path


def part4b_resampling_is_not_registration(out_dir: Path, tmp: Path) -> Path:
    """Part 4b (synthetic only): ADC shifted by 6 mm, as if the patient moved."""
    root = make_fake_picai(tmp / "moved", shift_adc_mm=6.0)
    t2w = io.read_image(root / "images/99000/99000_9900000_t2w.mha")
    adc = io.read_image(root / "images/99000/99000_9900000_adc.mha")
    adc_on_t2w = pp.resample_to_reference(adc, t2w, "linear")
    z = t2w.GetSize()[2] // 2
    a = io.to_array(t2w)[z]
    b = io.to_array(adc_on_t2w)[z]

    def norm(x):
        return (x - x.min()) / max(float(x.max() - x.min()), 1e-6)

    fig, axes = plt.subplots(1, 2, figsize=(7, 3.6))
    axes[0].imshow(checkerboard(norm(a), norm(b)), cmap="gray")
    axes[0].set_title("checkerboard T2W/ADC (moved)", fontsize=9)
    axes[1].imshow(norm(a), cmap="gray")
    axes[1].contour(norm(b) < 0.5, levels=[0.5], colors="cyan", linewidths=0.8)
    axes[1].set_title("ADC gland edge (cyan) on T2W", fontsize=9)
    for ax in axes:
        ax.axis("off")
    fig.suptitle("Synthetic phantom: ADC acquired 6 mm to the side", fontsize=9)
    fig.tight_layout()
    path = out_dir / "p4_misaligned_checkerboard.png"
    fig.savefig(path, dpi=110)
    plt.close(fig)
    res = pp.estimate_misalignment(t2w, adc, moving_name="ADC")
    print(f"[P1.4] moved phantom: estimated rigid shift {res.shift_mm} mm (expected about 6)")
    print(f"[P1.4] misaligned checkerboard -> {path}")
    return path


# --------------------------------------------------------------------------- P5 overlay


def part5_overlay_lesion(images: dict, masks: dict, out_dir: Path) -> Path | None:
    """Part 5: lesion contour on T2W and ADC; nearest vs linear interpolation of a mask."""
    if "lesion_mask" not in masks:
        print("[P1.5] this exam has no expert lesion mask -> nothing to overlay")
        return None
    t2w, adc, lesion = images["T2W"], images["ADC"], masks["lesion_mask"]
    print(f"[P1.5] lesion mask on the T2W grid: {io.same_grid(lesion, t2w)}")
    values = sorted(int(v) for v in np.unique(io.to_array(lesion)))
    print(f"[P1.5] lesion mask values: {values}  (PI-CAI resampled masks: 2-5 = ISUP grade)")

    # Mask onto the coarse ADC grid: nearest keeps labels valid, linear invents new ones
    near = np.unique(io.to_array(pp.resample_to_reference(lesion, adc, "nearest")))
    lin = np.unique(io.to_array(pp.resample_to_reference(lesion, adc, "linear")))
    print(f"[P1.5] mask -> ADC grid, nearest neighbour: values {near.tolist()}")
    print(f"[P1.5] mask -> ADC grid, linear           : values {lin.tolist()}  <-- invented labels")

    # Put the mask on the T2W grid (a no-op for PI-CAI "resampled" masks; needed for
    # masks stored on another grid). Nearest neighbour, for the reason shown above.
    les = io.to_array(pp.resample_to_reference(lesion, t2w, "nearest"))
    if not les.any():
        print("[P1.5] lesion mask is empty (csPCa-negative exam)")
        return None
    z = int(les.reshape(les.shape[0], -1).sum(1).argmax())
    t2 = io.to_array(t2w)[z]
    ad = io.to_array(pp.resample_to_reference(adc, t2w, "linear"))[z]
    fig, axes = plt.subplots(1, 2, figsize=(7, 3.6))
    for ax, img, name in ((axes[0], t2, "T2W"), (axes[1], ad, "ADC on T2W grid")):
        lo, hi = np.percentile(img, [1, 99])
        ax.imshow(img, cmap="gray", vmin=lo, vmax=hi)
        ax.contour(les[z] > 0, levels=[0.5], colors="red", linewidths=1.0)
        ax.set_title(f"{name}, slice {z}", fontsize=9)
        ax.axis("off")
    fig.tight_layout()
    path = out_dir / "p5_lesion_overlay.png"
    fig.savefig(path, dpi=110)
    plt.close(fig)
    print(f"[P1.5] lesion is largest on T2W slice {z}; overlay -> {path}")
    return path


# --------------------------------------------------------------------------- P6 splitting


def part6_leaky_exam_split(units: list[sp.SplitUnit], seed: int = 0) -> sp.SplitManifest:
    """Part 6a (wrong on purpose): shuffle *exams* and cut 60/20/20."""
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(units))
    n = len(units)
    assignments = {}
    for rank, i in enumerate(order):
        split = "train" if rank < 0.6 * n else "val" if rank < 0.8 * n else "test"
        assignments[units[i].exam_key] = split
    return sp.SplitManifest("leaky", seed, "random_exams", {}, assignments)


def part6_patient_split(units: list[sp.SplitUnit], seed: int = 0) -> sp.SplitManifest:
    """Part 6b (right): stratified patient-level split with the project splitter."""
    return sp.make_development_split(units, seed=seed, n_folds=5, test_folds=(0,), val_folds=(1,))


def part6_report(records) -> None:
    units = simulated_cohort()
    n_pat = len({u.patient_key for u in units})
    print(f"[P1.6] simulated cohort: {len(units)} exams from {n_pat} patients")
    for name, manifest in (
        ("exam-level (leaky)", part6_leaky_exam_split(units)),
        ("patient-level", part6_patient_split(units)),
    ):
        report = sp.check_leakage(manifest)
        print(f"[P1.6] {name}: {'PASS' if report.passed else 'FAIL'}")
        for line in report.summary_lines():
            print(f"[P1.6]     {line}")
    first, second = part6_patient_split(units), part6_patient_split(units)
    print(f"[P1.6] same seed -> same split hash: {first.content_hash() == second.content_hash()}")
    print(f"[P1.6] patient-level counts: {first.counts()}")

    # The exams on disk: a patient with two exams must stay together
    real_units = [
        sp.SplitUnit(r.dataset, r.patient_id, r.exam_id, f"csPCa={r.case_cspca}") for r in records
    ]
    manifest = part6_patient_split(real_units)
    by_patient: dict[str, list[str]] = {}
    for u in real_units:
        by_patient.setdefault(u.patient_id, []).append(manifest.assignments[u.exam_key])
    for pid, splits in by_patient.items():
        if len(splits) > 1:
            print(f"[P1.6] patient {pid} has {len(splits)} exams -> splits {splits}")


# --------------------------------------------------------------------------- main


def main() -> None:
    ap = argparse.ArgumentParser(description="Exercise P1: your first prostate MRI exam")
    ap.add_argument("--picai-root", type=Path, default=None, help="<data_root>/raw/picai")
    ap.add_argument("--n-cases", type=int, default=2, help="exams to read with --picai-root")
    ap.add_argument("--out", type=Path, default=Path("outputs/onboarding/phase2"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()

    with tempfile.TemporaryDirectory() as tmp_name:
        tmp = Path(tmp_name)
        root, records = prepare_records(args.picai_root, args.n_cases, tmp)
        rec = pick_exam(records)
        images, masks = load_exam(root, rec)
        print(f"[data] exam {rec.key}: csPCa={rec.case_cspca}, sequences {sorted(images)}")

        part1_describe_image(images["T2W"], "T2W")
        files = [root / s.path for s in rec.sequences.values()]
        part2_identify_sequences(files)
        part3_compare_grids(images)
        part4_corresponding_slices(images, masks, args.out, rec.key)
        if args.picai_root is None:
            part4b_resampling_is_not_registration(args.out, tmp)
        part5_overlay_lesion(images, masks, args.out)
        part6_report(records)

    print(f"[done] {time.perf_counter() - t0:.1f} s; figures in {args.out}")


if __name__ == "__main__":
    main()
