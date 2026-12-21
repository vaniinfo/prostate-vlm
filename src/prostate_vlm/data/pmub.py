"""Prostate-MRI-US-Biopsy (TCIA, UCLA) adapter -> :class:`ExamRecord`.

External test set (role ``external_test``). Verification of access, contents
and caveats: docs/EXTERNAL_DATASET_VERIFICATION.md. Source: TCIA
doi:10.7937/TCIA.2020.A61IOC1A (CC BY 4.0), downloaded from NCI IDC (MR series
and the IDC DICOM-SEG conversions of the MR STL contours).

Paths in records produced here are relative to the **data root** (they point
into both ``raw/`` and ``interim/``), so pass ``data_root`` as the base
directory to QA and preprocessing.

Label rules (documented in docs/DATASETS_PHASE2.md, all are choices, not facts):

* Exam = MR study; its T2W series UID is the key the biopsy sheet links to.
* Exam label = max ISUP grade group over the cores of the **earliest biopsy
  session 0-180 days after the MRI** (sessions = US series; dates from IDC).
  Exams without such a session get no label (``case_cspca=None``).
* UCLA 1-5 target scores are kept as ``other_score`` (scale "UCLA"); they are
  never written into the PI-RADS fields.
* Target ROI masks mark *suspicious regions*, not pathology-confirmed cancer.
"""

from __future__ import annotations

import csv
import logging
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np

from prostate_vlm.data import sequences as seqs
from prostate_vlm.data.contract import (
    AnnotationRecord,
    ClinicalLesion,
    ExamRecord,
    SequenceRecord,
)
from prostate_vlm.data.picai import gleason_to_isup, mask_components

logger = logging.getLogger(__name__)

DATASET = "prostate_mri_us_biopsy"
RAW_SUBDIR = Path("raw") / DATASET
SERIES_SUBDIR = RAW_SUBDIR / "series"
MASK_SUBDIR = Path("interim") / DATASET / "masks"
BIOPSY_SHEET = "TCIA-Biopsy-Data_2020-07-14.xlsx"
TARGET_SHEET = "Target-Data_2019-12-05-2.xlsx"
CSPCA_DEFINITION = (
    "Prostate-MRI-US-Biopsy (this project): max ISUP grade group >= 2 over all cores "
    "(fusion-targeted/prior-positive + systematic) of the earliest biopsy session "
    "0-180 days after the MRI; no unbiopsied negatives exist in this dataset"
)
LABEL_WINDOW_DAYS = (0, 180)


def long_path(p: str | Path) -> str:
    """Windows paths > 260 chars need the ``\\\\?\\`` prefix for os/io calls."""
    s = str(Path(p).resolve())
    if sys.platform == "win32" and not s.startswith("\\\\?\\"):
        return "\\\\?\\" + s
    return s


# --------------------------------------------------------------------------- reorganize


def reorganize_idc_download(idc_dir: str | Path, data_root: str | Path) -> Path:
    """Move IDC's ``<collection>/<PatientID>/<StudyUID>/<MOD>_<SeriesUID>/`` folders to
    short paths ``raw/<dataset>/series/<NNNN>/<MOD>_<uid suffix>/`` (file contents
    untouched) and write ``series_index.csv`` mapping every folder to its UIDs.
    Needed because the IDC paths exceed the Windows 260-character limit, which
    GDCM/SimpleITK cannot read. Idempotent: already-moved series are kept.
    """
    data_root = Path(data_root)
    dst_root = data_root / SERIES_SUBDIR
    index_path = data_root / RAW_SUBDIR / "series_index.csv"
    rows: dict[str, dict[str, Any]] = {}
    if index_path.is_file():
        with index_path.open(encoding="utf-8") as f:
            rows = {r["series_uid"]: r for r in csv.DictReader(f)}
    src_coll = Path(long_path(Path(idc_dir) / DATASET))
    if src_coll.is_dir():
        for patient_dir in sorted(src_coll.iterdir()):
            patient = patient_dir.name
            num = patient.rsplit("-", 1)[-1]
            for study_dir in sorted(patient_dir.iterdir()):
                for src in sorted(study_dir.iterdir()):
                    modality, uid = src.name.split("_", 1)
                    if uid in rows:
                        continue
                    dst = dst_root / num / f"{modality}_{uid[-12:]}"
                    if dst.exists():
                        raise FileExistsError(f"{dst} exists for a different series")
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    n = sum(1 for _ in src.iterdir())
                    src.rename(long_path(dst))
                    rows[uid] = {
                        "patient_id": patient,
                        "study_uid": study_dir.name,
                        "series_uid": uid,
                        "modality": modality,
                        "path": dst.relative_to(data_root).as_posix(),
                        "n_files": n,
                    }
    index_path.parent.mkdir(parents=True, exist_ok=True)
    with index_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f, ["patient_id", "study_uid", "series_uid", "modality", "path", "n_files"]
        )
        w.writeheader()
        w.writerows(sorted(rows.values(), key=lambda r: (r["patient_id"], r["path"])))
    return index_path


def read_series_index(data_root: str | Path) -> list[dict[str, str]]:
    with (Path(data_root) / RAW_SUBDIR / "series_index.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


# --------------------------------------------------------------------------- headers


def series_header(series_dir: Path) -> dict[str, Any]:
    """Header facts of one series (first file; no pixel data)."""
    import pydicom

    files = sorted(series_dir.glob("*.dcm"))
    d = pydicom.dcmread(files[0], stop_before_pixels=True)

    def g(k, default=None):
        v = getattr(d, k, default)
        return default if v is None else v

    out: dict[str, Any] = {
        "modality": g("Modality", ""),
        "series_description": str(g("SeriesDescription", "")),
        "protocol_name": str(g("ProtocolName", "")),
        "sequence_name": str(g("SequenceName", "")),
        "image_type": [str(x) for x in g("ImageType", [])],
        "mr_acquisition_type": str(g("MRAcquisitionType", "")),
        "field_strength_t": float(g("MagneticFieldStrength", 0) or 0) or None,
        "manufacturer": str(g("Manufacturer", "")),
        "model": str(g("ManufacturerModelName", "")),
        "b_value": float(d.DiffusionBValue) if "DiffusionBValue" in d else None,
        "image_orientation": [float(x) for x in g("ImageOrientationPatient", [])] or None,
        "pixel_spacing": [float(x) for x in g("PixelSpacing", [])] or None,
        "slice_thickness": float(g("SliceThickness", 0) or 0) or None,
        "series_number": int(g("SeriesNumber", 0) or 0),
        "study_date": str(g("StudyDate", "")),
        "n_files": len(files),
        "receive_coil": str(g("ReceiveCoilName", "")),
    }
    if out["modality"] == "SEG":
        refs = g("ReferencedSeriesSequence", [])
        out["referenced_series_uid"] = str(refs[0].SeriesInstanceUID) if refs else None
        out["segments"] = [
            {"number": int(s.SegmentNumber), "label": str(s.SegmentLabel)}
            for s in g("SegmentSequence", [])
        ]
    return out


def slice_spacing_check(series_dir: Path) -> dict[str, float]:
    """Slice positions along the slice normal from ImagePositionPatient of every
    file (GDCM order). Returns nominal (median) spacing and the largest deviation;
    a deviation > ~0.1 mm means missing or irregular slices, which SimpleITK
    tolerates silently (it only warns)."""
    import pydicom
    import SimpleITK as sitk

    files = sitk.ImageSeriesReader.GetGDCMSeriesFileNames(str(series_dir))
    pos, normal = [], None
    for f in files:
        d = pydicom.dcmread(f, stop_before_pixels=True)
        if normal is None:
            iop = np.asarray(d.ImageOrientationPatient, float)
            normal = np.cross(iop[:3], iop[3:])
        pos.append(float(np.dot(normal, np.asarray(d.ImagePositionPatient, float))))
    gaps = np.diff(np.sort(pos))
    if gaps.size == 0:
        return {"n": len(pos), "spacing": 0.0, "max_deviation": 0.0}
    nominal = float(np.median(gaps))
    return {
        "n": len(pos),
        "spacing": round(nominal, 4),
        "max_deviation": round(float(np.abs(gaps - nominal).max()), 4),
        "duplicates": int((gaps < 1e-3).sum()),
    }


def choose_series(candidates: list[dict[str, Any]]) -> tuple[dict[str, Any], str]:
    """Pick one series per sequence. Rule (documented, not a quality judgement):
    prefer descriptions without ``MIX`` (composed variants), then with ``DFC``
    (scanner distortion correction), then more slices, then the lowest series number."""

    def key(c):
        desc = c["series_description"].upper()
        return ("MIX" in desc, "DFC" not in desc, -c["n_files"], c["series_number"])

    ranked = sorted(candidates, key=key)
    why = (
        "single candidate"
        if len(ranked) == 1
        else (
            f"{len(ranked)} candidates; chose by rule (no MIX > DFC > more slices > lower number)"
        )
    )
    return ranked[0], why


# --------------------------------------------------------------------------- labels


def _gg(primary, secondary) -> int:
    if primary is None or secondary is None or np.isnan(primary) or np.isnan(secondary):
        return 0  # blank Gleason = benign core (TCIA biopsy sheet convention)
    return gleason_to_isup(f"{int(primary)}+{int(secondary)}")


def _parse_date(s: str) -> date | None:
    s = (s or "").strip().replace("-", "")
    return date(int(s[:4]), int(s[4:6]), int(s[6:8])) if len(s) >= 8 else None


def load_clinical_tables(data_root: str | Path) -> dict[str, Any]:
    """Biopsy cores, targets and US session dates (cached from IDC)."""
    import pandas as pd

    meta = Path(data_root) / RAW_SUBDIR / "metadata"
    cores = pd.read_excel(meta / BIOPSY_SHEET)
    targets = pd.read_excel(meta / TARGET_SHEET)
    sessions_csv = meta / "us_sessions_idc.csv"
    if not sessions_csv.is_file():
        from idc_index import IDCClient

        df = IDCClient().sql_query(
            "SELECT PatientID, SeriesInstanceUID, StudyDate FROM index "
            "WHERE collection_id='prostate_mri_us_biopsy' AND Modality='US'"
        )
        df.to_csv(sessions_csv, index=False)
    sessions = pd.read_csv(sessions_csv, dtype=str)
    us_date = {r.SeriesInstanceUID: _parse_date(r.StudyDate) for r in sessions.itertuples()}
    cores_by_mri: dict[str, list] = defaultdict(list)
    for r in cores.itertuples(index=False):
        uid = r[cores.columns.get_loc("Series Instance UID (MRI)")]
        if isinstance(uid, str) and uid:
            cores_by_mri[uid].append(r)
    targets_by_mri: dict[str, list] = defaultdict(list)
    for r in targets.itertuples(index=False):
        targets_by_mri[str(r.seriesInstanceUID_MR)].append(r)
    return {
        "cores_columns": list(cores.columns),
        "cores_by_mri": cores_by_mri,
        "targets_by_mri": targets_by_mri,
        "us_date": us_date,
    }


def exam_label(
    t2_uid: str,
    mri_date: date | None,
    tables: dict[str, Any],
    window_days: tuple[int, int] | None = None,
) -> dict[str, Any]:
    """Exam-level biopsy label from the cores linked (by MRI series UID) to this T2W.

    Sessions are grouped by ultrasound series; gap = session date - MRI date
    (positive = biopsy after MRI). The earliest session with ``lo <= gap <= hi``
    gives the label: max grade group over *all* its cores (targeted and
    systematic). ``window_days`` defaults to :data:`LABEL_WINDOW_DAYS`.
    """
    cols = tables["cores_columns"]
    ci = {c: i for i, c in enumerate(cols)}
    cores = tables["cores_by_mri"].get(t2_uid, [])
    out: dict[str, Any] = {"n_sessions": 0, "n_cores": 0, "status": "no_linked_biopsy"}
    if not cores:
        return out
    by_session: dict[str, list] = defaultdict(list)
    for r in cores:
        by_session[r[ci["Series Instance UID (US)"]]].append(r)
    out["n_sessions"] = len(by_session)
    dated = []
    for us_uid, rows in by_session.items():
        d = tables["us_date"].get(us_uid)
        gap = (d - mri_date).days if d and mri_date else None
        dated.append((gap, us_uid, rows))
    lo, hi = window_days or LABEL_WINDOW_DAYS
    in_window = sorted(
        (x for x in dated if x[0] is not None and lo <= x[0] <= hi), key=lambda x: x[0]
    )
    out["gaps_days"] = sorted(x[0] for x in dated if x[0] is not None)
    if not in_window:
        out["status"] = "no_biopsy_in_window"
        return out
    gap, us_uid, rows = in_window[0]
    ggs = [_gg(r[ci["Primary Gleason"]], r[ci["Secondary Gleason"]]) for r in rows]
    labels = {str(r[ci["Core Label"]]) for r in rows}
    targeted = "TARGET OR PRIOR POSITIVE" in labels
    systematic = bool(labels - {"TARGET OR PRIOR POSITIVE", "EXTRA"})
    psa = rows[0][ci["PSA (ng/mL)"]]
    vol = rows[0][ci["Prostate Volume (CC)"]]
    out.update(
        status="labelled",
        gap_days=gap,
        n_cores=len(rows),
        case_isup=max(ggs),
        histopath_type="+".join(
            x for x, ok in (("SysBx", systematic), ("FusionBx", targeted)) if ok
        ),
        any_session_max_isup=max(
            _gg(r[ci["Primary Gleason"]], r[ci["Secondary Gleason"]]) for r in cores
        ),
        psa=None if psa is None or (isinstance(psa, float) and np.isnan(psa)) else float(psa),
        prostate_volume=None
        if vol is None or (isinstance(vol, float) and np.isnan(vol))
        else float(vol),
    )
    return out


def target_lesions(t2_uid: str, tables: dict[str, Any]) -> tuple[list[ClinicalLesion], list[str]]:
    by_target: dict[int, list] = defaultdict(list)
    for r in tables["targets_by_mri"].get(t2_uid, []):
        by_target[int(r[2])].append(r)  # column order: score, ROI volume, Target No., ...
    lesions, flags = [], []
    for i, (tno, rows) in enumerate(sorted(by_target.items())):
        scores = sorted({int(r[0]) for r in rows})
        les = ClinicalLesion(
            index=i,
            pirads=None,
            pirads_status="not_available_in_dataset",
            gleason=None,
            gleason_status="not_available_in_dataset",
            isup=None,
            isup_status="not_available_in_dataset",
            other_score=max(scores),
            other_score_scale="UCLA 1-5 (not PI-RADS)",
            roi_volume_ml=float(rows[0][1]),
            notes=[f"target no. {tno}"],
        )
        if len(scores) > 1:
            les.notes.append(f"conflicting UCLA scores {scores}; kept max")
            flags.append(f"conflicting_ucla_scores:target{tno}")
        lesions.append(les)
    return lesions, flags


# --------------------------------------------------------------------------- masks


def _volume_channel_to_sitk(vol, channel: int):
    """highdicom ``Volume`` (array [slice, row, col, ch], affine (s, r, c) -> LPS)
    -> SimpleITK image (index x=col, y=row, z=slice) with the same geometry."""
    import SimpleITK as sitk

    aff = np.asarray(vol.affine, float)
    sp = np.linalg.norm(aff[:3, :3], axis=0)  # spacing of (slice, row, col)
    dirs = aff[:3, :3] / sp
    img = sitk.GetImageFromArray(np.ascontiguousarray(vol.array[..., channel]).astype(np.uint8))
    img.SetSpacing([float(sp[2]), float(sp[1]), float(sp[0])])
    img.SetDirection(np.stack([dirs[:, 2], dirs[:, 1], dirs[:, 0]], axis=1).ravel().tolist())
    img.SetOrigin(aff[:3, 3].tolist())
    return img


def seg_to_t2_mask(seg_dir: Path, t2_img) -> tuple[np.ndarray, list[dict], list[float]]:
    """DICOM-SEG -> ``[z, y, x]`` uint8 label map on the T2 grid (segment number as
    value), resampled in physical space (nearest neighbour). Also returns the
    segment descriptions and, per segment, the fraction of SEG voxels that land
    inside the T2 field of view (geometry check)."""
    import highdicom as hd

    from prostate_vlm.data.io import to_array
    from prostate_vlm.data.preprocessing import resample_to_reference

    seg = hd.seg.segread(next(seg_dir.glob("*.dcm")))
    numbers = list(seg.segment_numbers)
    vol = seg.get_volume(segment_numbers=numbers, combine_segments=False)
    out = np.zeros(t2_img.GetSize()[::-1], np.uint8)
    kept = []
    for k, num in enumerate(numbers):
        src = _volume_channel_to_sitk(vol, k)
        n_src = float(np.prod(src.GetSpacing())) * int((vol.array[..., k] > 0).sum())
        res = resample_to_reference(src, t2_img, "nearest", 0)
        arr = to_array(res)
        n_dst = float(np.prod(t2_img.GetSpacing())) * int((arr > 0).sum())
        kept.append(round(n_dst / n_src, 3) if n_src else 0.0)
        out[arr > 0] = num
    segs = [
        {"number": n, "label": str(seg.get_segment_description(n).segment_label)} for n in numbers
    ]
    return out, segs, kept


# --------------------------------------------------------------------------- records


def build_records(
    data_root: str | Path,
    patients: list[str] | None = None,
    convert_masks: bool = True,
    headers: dict[str, dict] | None = None,
) -> tuple[list[ExamRecord], dict[str, Any]]:
    """Build exam records. ``patients``: subset of PatientIDs (default: all)."""
    import SimpleITK as sitk

    from prostate_vlm.data import io

    data_root = Path(data_root)
    index = read_series_index(data_root)
    if patients is not None:
        wanted = set(patients)
        index = [r for r in index if r["patient_id"] in wanted]
    tables = load_clinical_tables(data_root)
    headers = headers if headers is not None else {}
    by_study: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in index:
        if r["series_uid"] not in headers:
            headers[r["series_uid"]] = series_header(data_root / r["path"])
        by_study[(r["patient_id"], r["study_uid"])].append({**r, **headers[r["series_uid"]]})

    records: list[ExamRecord] = []
    summary: dict[str, Any] = defaultdict(int)
    for (pid, study_uid), series in sorted(by_study.items()):
        rec = ExamRecord(dataset=DATASET, patient_id=pid, exam_id=study_uid[-12:])
        rec.notes.append(f"study_uid={study_uid}")
        mr = [s for s in series if s["modality"] == "MR"]
        segs = [s for s in series if s["modality"] == "SEG"]
        cands: dict[str, list] = defaultdict(list)
        for s in mr:
            m = seqs.identify_from_dicom(
                s["series_description"],
                s["protocol_name"],
                s["sequence_name"],
                s["image_type"],
                s["b_value"],
                s["image_orientation"],
            )
            s["match"] = m
            cands[m.sequence].append(s)
            if m.ambiguous:
                rec.qa_flags.append(f"unidentified_series:{s['series_description']}")
        t2 = None
        for seq_name in (seqs.T2W, seqs.HBV, seqs.ADC, seqs.DWI, seqs.T2W_SAG, seqs.T2W_COR):
            if seq_name not in cands:
                continue
            chosen, why = choose_series(cands[seq_name])
            if len(cands[seq_name]) > 1:
                rec.notes.append(f"{seq_name}: {why}")
                summary[f"multiple_candidates_{seq_name}"] += 1
            sr = SequenceRecord(
                sequence=seq_name, path=chosen["path"], identified_by="dicom_header"
            )
            try:
                sc = slice_spacing_check(data_root / chosen["path"])
                if sc["max_deviation"] > 0.1 or sc.get("duplicates"):
                    rec.qa_flags.append(
                        f"nonuniform_slices:{seq_name}:dev={sc['max_deviation']}mm"
                        f",dup={sc.get('duplicates', 0)}"
                    )
                img = io.read_dicom_series(data_root / chosen["path"])
                g = io.image_geometry(img)
                sr.size_xyz, sr.spacing_xyz = list(g.size), list(g.spacing)
                sr.origin, sr.direction = list(g.origin), list(g.direction)
                sr.orientation, sr.oblique_deg, sr.pixel_type = (
                    g.orientation,
                    g.oblique_deg,
                    g.pixel_type,
                )
                sr.readable = True
                if seq_name == seqs.T2W:
                    t2 = (chosen, img)
            except Exception as exc:
                sr.readable, sr.error = False, f"{type(exc).__name__}: {exc}"[:200]
                rec.qa_flags.append(f"unreadable:{seq_name}")
            rec.sequences[seq_name] = sr
            rec.acquisition[seq_name] = {
                k: chosen[k]
                for k in (
                    "series_description",
                    "manufacturer",
                    "model",
                    "field_strength_t",
                    "mr_acquisition_type",
                    "receive_coil",
                )
            } | {"identified": chosen["match"].reason}
        rec.missing_sequences = [s for s in seqs.BPMRI if s not in rec.sequences]
        # acquisition subgroups that differ from the dominant 3 T Siemens protocol
        for seq_name, acq in rec.acquisition.items():
            if acq.get("field_strength_t") and acq["field_strength_t"] < 2.0:
                rec.qa_flags.append(f"acquisition:{seq_name}:1.5T")
            if acq.get("manufacturer") and "SIEMENS" not in acq["manufacturer"].upper():
                rec.qa_flags.append(f"acquisition:{seq_name}:vendor={acq['manufacturer']}")
            if "endorectal" in acq.get("receive_coil", "").lower():
                rec.qa_flags.append(f"acquisition:{seq_name}:endorectal_coil")
        t2_acq = rec.acquisition.get(seqs.T2W, {}).get("mr_acquisition_type")
        if t2_acq == "2D":
            rec.qa_flags.append("acquisition:T2W:2D")
        rec.exam_date = mr[0]["study_date"] if mr else None

        if t2 is not None:
            t2_series, t2_img = t2
            lab = exam_label(t2_series["series_uid"], _parse_date(rec.exam_date or ""), tables)
            summary[f"label_{lab['status']}"] += 1
            if lab["status"] == "labelled":
                rec.case_isup = lab["case_isup"]
                rec.case_cspca = lab["case_isup"] >= 2
                rec.cspca_definition = CSPCA_DEFINITION
                rec.label_provenance = "histopathology"
                rec.histopath_type = lab["histopath_type"]
                rec.psa = lab["psa"]
                rec.psa_status = "reported" if rec.psa is not None else "not_reported"
                rec.prostate_volume_ml = lab["prostate_volume"]
                rec.prostate_volume_status = (
                    "reported" if rec.prostate_volume_ml is not None else "not_reported"
                )
                rec.notes.append(
                    f"label from session {lab['gap_days']} d after MRI, {lab['n_cores']} cores; "
                    f"max ISUP over all linked sessions = {lab['any_session_max_isup']}"
                )
                if lab["any_session_max_isup"] != lab["case_isup"]:
                    rec.qa_flags.append("label_differs_across_biopsy_sessions")
                if "FusionBx" in rec.histopath_type:
                    rec.notes.append("FusionBx cores are labelled 'TARGET OR PRIOR POSITIVE'")
            else:
                rec.qa_flags.append(f"label:{lab['status']}")
            rec.psad_status = "not_available_in_dataset"
            rec.lesions, flags = target_lesions(t2_series["series_uid"], tables)
            rec.qa_flags.extend(flags)

            # masks: IDC DICOM-SEG (prostate + lesion targets), rasterised on T2
            prostate, lesion_maps = None, []
            for s in segs:
                if s.get("referenced_series_uid") != t2_series["series_uid"]:
                    continue
                labels = " ".join(x["label"].lower() for x in s.get("segments", []))
                if "prostate" in labels:
                    prostate = s
                elif "lesion" in labels:
                    lesion_maps.append(s)
            if convert_masks and (prostate or lesion_maps):
                mdir = data_root / MASK_SUBDIR
                mdir.mkdir(parents=True, exist_ok=True)
                stem = f"{pid.rsplit('-', 1)[-1]}_{rec.exam_id}"
                if prostate is not None:
                    arr, _, kept = seg_to_t2_mask(data_root / prostate["path"], t2_img)
                    if min(kept) < 0.95:
                        rec.qa_flags.append(f"prostate_seg_volume_kept:{min(kept)}")
                    img = io.from_array((arr > 0).astype(np.uint8), t2_img)
                    p = mdir / f"{stem}_prostate.nii.gz"
                    sitk.WriteImage(img, str(p), True)
                    rec.annotations.append(
                        AnnotationRecord(
                            "gland_mask",
                            p.relative_to(data_root).as_posix(),
                            "idc/prostate_mri_us_biopsy_dicom_annotations (Eigen ProFuse STL)",
                            "human_expert",
                            "0 = outside, 1 = prostate (semi-automatic)",
                            "T2W",
                            list(img.GetSize()),
                            list(img.GetSpacing()),
                            True,
                        )
                    )
                if lesion_maps:
                    combined = None
                    targets = []
                    for k, s in enumerate(sorted(lesion_maps, key=lambda x: x["path"])):
                        arr, seginfo, kept = seg_to_t2_mask(data_root / s["path"], t2_img)
                        if min(kept) < 0.95:
                            rec.qa_flags.append(f"target_seg_volume_kept:{min(kept)}")
                        combined = np.zeros_like(arr) if combined is None else combined
                        combined[arr > 0] = k + 1
                        targets.append(seginfo[0]["label"] if seginfo else f"segment {k + 1}")
                    img = io.from_array(combined, t2_img)
                    p = mdir / f"{stem}_targets.nii.gz"
                    sitk.WriteImage(img, str(p), True)
                    rec.annotations.append(
                        AnnotationRecord(
                            "lesion_mask",
                            p.relative_to(data_root).as_posix(),
                            "idc/prostate_mri_us_biopsy_dicom_annotations (radiologist STL)",
                            "human_expert",
                            "k = suspicious target ROI (radiologist), NOT pathology-confirmed; "
                            f"segments in order: {targets}",
                            "T2W",
                            list(img.GetSize()),
                            list(img.GetSpacing()),
                            True,
                        )
                    )
                    rec.lesion_mask_source = "idc/prostate_mri_us_biopsy_dicom_annotations"
                    rec.mask_lesions = mask_components(
                        img, lambda v, t=targets: f"target ROI '{t[v - 1]}' (not pathology)"
                    )
                    rec.notes.append(
                        "mask value k = k-th lesion SEG; one ROI can form >1 connected component"
                    )
        else:
            rec.qa_flags.append("no_t2w")
        records.append(rec)
    summary["n_exams"] = len(records)
    summary["n_patients"] = len({r.patient_id for r in records})
    return records, dict(summary)
