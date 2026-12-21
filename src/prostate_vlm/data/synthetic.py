"""Synthetic PI-CAI-like dataset (no patient data) for tests, exercises and demos.

The images are simple geometric phantoms, NOT realistic MRI; never use them
to claim anything about model performance on real data.

Builds ``<root>/images/<pid>/<pid>_<sid>_{t2w,hbv,adc}.mha`` and
``<root>/labels/repo/...`` with a marksheet, expert lesion masks and AI gland
masks. Geometry mimics real bpMRI: T2W 0.5x0.5x3 mm, HBV/ADC 2x2x3 mm.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

MARKSHEET_COLUMNS = [
    "patient_id",
    "study_id",
    "mri_date",
    "patient_age",
    "psa",
    "psad",
    "prostate_volume",
    "histopath_type",
    "lesion_PIRADS",
    "lesion_GS",
    "lesion_ISUP",
    "case_ISUP",
    "case_csPCa",
    "center",
]

# (patient, study, positive, row overrides)
CASES = [
    (
        "99000",
        "9900000",
        True,
        {
            "histopath_type": "MRBx",
            "lesion_PIRADS": "4,2",
            "lesion_GS": "3+4,N/A",
            "lesion_ISUP": "2",
            "case_ISUP": "2",
        },
    ),
    (
        "99001",
        "9900001",
        False,
        {
            "histopath_type": "",
            "lesion_PIRADS": "2",
            "lesion_GS": "",
            "lesion_ISUP": "",
            "case_ISUP": "0",
        },
    ),
    (
        "99002",
        "9900002",
        False,
        {
            "histopath_type": "SysBx",
            "lesion_PIRADS": "3",
            "lesion_GS": "3+3",
            "lesion_ISUP": "1",
            "case_ISUP": "1",
            "psad": "",
        },
    ),
    (
        "99003",
        "9900003",
        True,
        {
            "histopath_type": "SysBx+MRBx",
            "lesion_PIRADS": "5,N/A",
            "lesion_GS": "4+3,3+4",
            "lesion_ISUP": "3,2",
            "case_ISUP": "3",
        },
    ),
    # same patient, second exam (must stay in the same split)
    (
        "99003",
        "9900004",
        False,
        {
            "histopath_type": "",
            "lesion_PIRADS": "",
            "lesion_GS": "",
            "lesion_ISUP": "",
            "case_ISUP": "0",
        },
    ),
]


def _image(sitk, size_xyz, spacing, origin, arr):
    img = sitk.GetImageFromArray(arr)
    img.SetSpacing(spacing)
    img.SetOrigin(origin)
    return img


def make_fake_picai(root: Path, seed: int = 0, shift_adc_mm: float = 0.0) -> Path:
    import SimpleITK as sitk

    rng = np.random.default_rng(seed)
    labels = root / "labels" / "repo"
    (labels / "clinical_information").mkdir(parents=True)
    rows = []
    for pid, sid, positive, over in CASES:
        row = {c: "" for c in MARKSHEET_COLUMNS}
        row.update(
            patient_id=pid,
            study_id=sid,
            mri_date="2020-01-01",
            patient_age="65",
            psa="8.1",
            psad="0.15",
            prostate_volume="54",
            center="RUMC",
            case_csPCa="YES" if positive else "NO",
        )
        row.update(over)
        rows.append(row)

        # T2W: 0.5 x 0.5 x 3 mm, 128 x 128 x 16 -> 64 x 64 x 48 mm FOV
        zz, yy, xx = np.mgrid[0:16, 0:128, 0:128]
        gland = ((zz - 8) / 6) ** 2 + ((yy - 64) / 40) ** 2 + ((xx - 64) / 44) ** 2 <= 1
        t2 = 200 + 300 * gland + rng.normal(0, 10, gland.shape)
        lesion = ((zz - 8) / 2) ** 2 + ((yy - 80) / 8) ** 2 + ((xx - 50) / 8) ** 2 <= 1
        t2 = np.where(lesion, 250, t2).astype(np.float32)
        origin = (-32.0, -32.0, -24.0)
        t2w = _image(sitk, None, (0.5, 0.5, 3.0), origin, t2)
        # HBV/ADC: 2 x 2 x 3 mm, 32 x 32 x 16 on the same physical extent
        z2, y2, x2 = np.mgrid[0:16, 0:32, 0:32]
        sh = shift_adc_mm / 2.0
        g2 = ((z2 - 8) / 6) ** 2 + ((y2 - 16) / 10) ** 2 + ((x2 - 16 - sh) / 11) ** 2 <= 1
        l2 = ((z2 - 8) / 2) ** 2 + ((y2 - 20) / 2) ** 2 + ((x2 - 12.5 - sh) / 2) ** 2 <= 1
        adc = np.where(g2, 1400, 2800) - 700 * l2 + rng.normal(0, 20, g2.shape)
        hbv = np.where(g2, 40, 10) + 60 * l2 + rng.normal(0, 2, g2.shape)
        o2 = (-31.25, -31.25, -24.0)  # voxel centres consistent with the T2W FOV
        d = root / "images" / pid
        d.mkdir(parents=True, exist_ok=True)
        sitk.WriteImage(t2w, str(d / f"{pid}_{sid}_t2w.mha"))
        sitk.WriteImage(
            _image(sitk, None, (2.0, 2.0, 3.0), o2, hbv.astype(np.float32)),
            str(d / f"{pid}_{sid}_hbv.mha"),
        )
        sitk.WriteImage(
            _image(sitk, None, (2.0, 2.0, 3.0), o2, adc.astype(np.float32)),
            str(d / f"{pid}_{sid}_adc.mha"),
        )

        case = f"{pid}_{sid}"
        ldir = labels / "csPCa_lesion_delineations" / "human_expert" / "resampled"
        ldir.mkdir(parents=True, exist_ok=True)
        isup = int(over["case_ISUP"]) if positive else 0
        mask = (lesion * isup).astype(np.uint8) if positive else np.zeros_like(lesion, np.uint8)
        m = sitk.GetImageFromArray(mask)
        m.CopyInformation(t2w)
        sitk.WriteImage(m, str(ldir / f"{case}.nii.gz"))
        gdir = labels / "anatomical_delineations" / "whole_gland" / "AI" / "Bosma22b"
        gdir.mkdir(parents=True, exist_ok=True)
        g = sitk.GetImageFromArray(gland.astype(np.uint8))
        g.CopyInformation(t2w)
        sitk.WriteImage(g, str(gdir / f"{case}.nii.gz"))

    with (labels / "clinical_information" / "marksheet.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=MARKSHEET_COLUMNS)
        w.writeheader()
        w.writerows(rows)
    return root
