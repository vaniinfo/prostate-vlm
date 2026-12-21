"""Tests for prostate_vlm.data on synthetic PI-CAI-like data (no patient data)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

sitk = pytest.importorskip("SimpleITK")
pytest.importorskip("scipy")

from prostate_vlm.data import io, picai, sequences, text  # noqa: E402
from prostate_vlm.data import preprocessing as pp  # noqa: E402
from prostate_vlm.data import splitting as sp  # noqa: E402
from prostate_vlm.data import validation as val  # noqa: E402
from prostate_vlm.data import views as vw  # noqa: E402
from prostate_vlm.data.contract import ExamRecord, read_records, write_records  # noqa: E402
from prostate_vlm.data.synthetic import make_fake_picai  # noqa: E402


@pytest.fixture(scope="module")
def fake_root(tmp_path_factory) -> Path:
    return make_fake_picai(tmp_path_factory.mktemp("picai"))


@pytest.fixture(scope="module")
def records(fake_root):
    recs, summary = picai.build_records(fake_root)
    assert summary["unparsed_files"] == []
    return {r.exam_id: r for r in recs}


# ----------------------------------------------------------------- sequences


def test_picai_filename_parsing():
    pid, sid, m = sequences.parse_picai_filename("99417_9900424_adc.mha")
    assert (pid, sid, m.sequence, m.source) == ("99417", "9900424", "ADC", "filename_convention")
    assert sequences.parse_picai_filename("99417_9900424_xyz.mha")[2].ambiguous
    assert sequences.parse_picai_filename("notes.txt") is None


@pytest.mark.parametrize(
    ("desc", "b", "iop", "expected"),
    [
        ("t2_tse_tra", None, [1, 0, 0, 0, 1, 0], "T2W"),
        ("t2_tse_sag", None, [0, 1, 0, 0, 0, -1], "T2W_SAG"),
        ("ep2d_diff_tra_ADC", None, None, "ADC"),
        ("ep2d_diff_b1400", 1400, None, "HBV"),
        ("ep2d_diff_b50", 50, None, "DWI"),
        ("localizer", None, None, "UNKNOWN"),
        ("t2 dwi mixed", None, None, "UNKNOWN"),  # several families -> flagged, not guessed
        # descriptions seen in Prostate-MRI-US-Biopsy (TCIA/IDC v26)
        ("t2_spc_rst_axial obl_Prostate", None, [1, 0, 0, 0, 0.97, -0.24], "T2W"),
        ("AX_T2", None, None, "T2W"),
        ("ep2d-advdiff-3Scan-4bval_spair_std_ADC_DFC_MIX", None, None, "ADC"),
        ("ep2d-advdiff-3Scan-4bval_spair_std_CALC_BVAL", None, None, "HBV"),
        ("ep2d-advdiff-3Scan-b value 1400", None, None, "HBV"),
        ("ep2d_diff_b0_100_400_800", None, None, "DWI"),
        ("eDWI 3 b-value 50,400,1400", None, None, "DWI"),
    ],
)
def test_dicom_sequence_identification(desc, b, iop, expected):
    m = sequences.identify_from_dicom(series_description=desc, b_value=b, image_orientation=iop)
    assert m.sequence == expected, m.reason


@pytest.mark.parametrize(
    ("desc", "protocol", "b", "expected"),
    [
        # exam-level protocol names must not override the series description
        ("AX FSE T2 SMALL", "<DYNAMIC PROSTATE W/>", None, "T2W"),
        ("_CALC_BVAL", "LAMC DYNAMIC PROSTATE W/", None, "HBV"),
        ("sDWI B2000 PACS ONLY", "sDWI B2000 PACS ONLY", 2000, "HBV"),
        # multi-b series with b-values not individually prefixed: left unidentified
        ("Ax FOCUS 50 800 1500", "PROSTATE-C3", 1500, "UNKNOWN"),
        # protocol name still used when the description says nothing
        ("series 5", "t2_tse_tra", None, "T2W"),
    ],
)
def test_dicom_description_before_protocol(desc, protocol, b, expected):
    m = sequences.identify_from_dicom(desc, protocol, b_value=b)
    assert m.sequence == expected, m.reason


def test_dicom_image_type_takes_precedence():
    m = sequences.identify_from_dicom("ep2d diff", image_type=["DERIVED", "PRIMARY", "ADC"])
    assert m.sequence == "ADC" and "ImageType" in m.reason
    m = sequences.identify_from_dicom("whatever", image_type="DERIVED\\PRIMARY\\CALC_BVALUE")
    assert m.sequence == "HBV"


# ----------------------------------------------------------------- marksheet / contract


def test_gleason_to_isup():
    expected = {"0+0": 0, "3+3": 1, "3+2": 1, "3+4": 2, "4+3": 3, "4+4": 4, "5+3": 4, "4+5": 5}
    for g, isup in expected.items():
        assert picai.gleason_to_isup(g) == isup


def test_lesion_isup_alignment_skips_na():
    row = {"lesion_PIRADS": "4,2,N/A", "lesion_GS": "N/A,3+3,4+4", "lesion_ISUP": "1,4"}
    lesions, problems = picai.parse_lesions(row)
    assert problems == []
    assert [x.isup for x in lesions] == [None, 1, 4]
    assert lesions[0].isup_status == "not_sampled"
    assert lesions[2].pirads is None and lesions[2].pirads_status == "not_identified_on_mri"


def test_lesion_isup_inconsistency_is_flagged():
    _, problems = picai.parse_lesions(
        {"lesion_PIRADS": "4", "lesion_GS": "3+4", "lesion_ISUP": "3"}
    )
    assert problems and "Gleason" in problems[0]


def test_records_contract(records):
    pos = records["9900000"]
    assert pos.validate() == []
    assert pos.case_cspca is True and pos.case_isup == 2
    assert pos.label_provenance == "histopathology"
    assert pos.max_pirads == 4  # radiology, separate from pathology
    assert pos.missing_sequences == []
    assert len(pos.mask_lesions) == 1 and pos.mask_lesions[0].label_meaning == "ISUP 2"
    neg_mri = records["9900001"]
    assert neg_mri.label_provenance == "mri_negative_no_histopathology"
    assert neg_mri.histopath_type is None and neg_mri.mask_lesions == []
    assert records["9900002"].psad is None and records["9900002"].psad_status == "not_reported"
    for r in records.values():
        assert r.validate() == [], r.key
        assert not any(f.startswith("unreadable") for f in r.qa_flags)
        lesion_ann = [a for a in r.annotations if a.kind == "lesion_mask"]
        assert lesion_ann[0].matches_reference_grid is True


def test_records_roundtrip(records, tmp_path):
    path = write_records(records.values(), tmp_path / "exams.jsonl")
    back = list(read_records(path))
    assert [b.to_dict() for b in back] == [r.to_dict() for r in records.values()]


def test_contract_rejects_inconsistent_label():
    r = ExamRecord("x", "1", "2", case_isup=1, case_cspca=True, cspca_definition="d")
    assert any("inconsistent" in p for p in r.validate())


# ----------------------------------------------------------------- preprocessing


def _load(fake_root, rec):
    imgs = {k: io.read_image(fake_root / s.path) for k, s in rec.sequences.items()}
    ann = {a.kind: io.read_image(fake_root / a.path) for a in rec.annotations}
    return imgs, ann


def test_resample_mask_keeps_labels(fake_root, records):
    rec = records["9900003"]
    _, ann = _load(fake_root, rec)
    grid = pp.make_reference_grid(ann["lesion_mask"], (1.0, 1.0, 3.0))
    out = io.to_array(pp.resample_to_reference(ann["lesion_mask"], grid, "nearest"))
    assert set(np.unique(out)) <= {0, 3}


def test_preprocess_exam_shapes_and_adc_raw(fake_root, records):
    rec = records["9900000"]
    imgs, ann = _load(fake_root, rec)
    cfg = pp.PreprocessConfig(target_spacing_xyz=(1.0, 1.0, 3.0), crop_size_xyz=(48, 48, 12))
    out = pp.preprocess_exam(imgs, cfg, ann["lesion_mask"], ann["gland_mask"], rec.key)
    assert out.image.shape == (3, 12, 48, 48)
    assert out.channels == ["T2W", "HBV", "ADC"] and out.available.all()
    assert out.adc_raw is not None and out.adc_raw.max() > 1000  # original units kept
    assert 0.0 <= out.image[2].min() and out.image[2].max() <= 1.0  # normalized channel
    assert out.lesion_mask.any() and set(np.unique(out.lesion_mask)) <= {0, 2}
    assert len(out.provenance["alignment"]) == 2


def test_preprocess_missing_sequence_is_masked(fake_root, records):
    rec = records["9900000"]
    imgs, _ = _load(fake_root, rec)
    del imgs["HBV"]
    cfg = pp.PreprocessConfig(target_spacing_xyz=None, estimate_alignment=False)
    out = pp.preprocess_exam(imgs, cfg)
    assert out.available.tolist() == [True, False, True]
    assert not out.image[1].any()


def test_preprocess_adc_negative_background_set_to_zero(fake_root, records):
    """GE-style ADC background fill (-256) must not appear in adc_raw."""
    rec = records["9900000"]
    imgs, _ = _load(fake_root, rec)
    adc = sitk.Cast(imgs["ADC"], sitk.sitkFloat32)
    arr = sitk.GetArrayFromImage(adc)
    arr[:, :, :5] = -256.0
    neg = sitk.GetImageFromArray(arr)
    neg.CopyInformation(adc)
    imgs["ADC"] = neg
    cfg = pp.PreprocessConfig(target_spacing_xyz=None, estimate_alignment=False)
    assert pp.preprocess_exam(imgs, cfg).adc_raw.min() >= 0.0
    cfg.adc_negative_to_zero = False
    assert pp.preprocess_exam(imgs, cfg).adc_raw.min() < 0.0


def test_preprocess_is_reproducible(fake_root, records, tmp_path):
    rec = records["9900003"]
    imgs, ann = _load(fake_root, rec)
    cfg = pp.PreprocessConfig(target_spacing_xyz=(1.0, 1.0, 3.0), estimate_alignment=False)
    a = pp.preprocess_exam(imgs, cfg, ann["lesion_mask"], ann["gland_mask"])
    b = pp.preprocess_exam(imgs, cfg, ann["lesion_mask"], ann["gland_mask"])
    assert io.array_sha256(a.image) == io.array_sha256(b.image)
    a.save(tmp_path / "x.npz")
    c = pp.PreprocessedExam.load(tmp_path / "x.npz")
    np.testing.assert_array_equal(a.image, c.image)
    assert c.provenance["config"]["target_spacing_xyz"] == [1.0, 1.0, 3.0]


def test_misalignment_detected(tmp_path):
    shifted = make_fake_picai(tmp_path / "shifted", shift_adc_mm=6.0)
    recs, _ = picai.build_records(shifted)
    rec = recs[0]
    qa = val.qa_exam_images(rec, shifted)
    shift = qa.metrics["alignment_ADC"]["shift_mm"]
    assert shift is not None and shift > 3.0, qa.metrics["alignment_ADC"]


def test_intensity_stats_fit_records_keys():
    stats = pp.IntensityStats.fit({"T2W": [np.ones(4), np.zeros(4)]}, ["d:p:2", "d:p:1"])
    assert stats.fitted_on == ["d:p:1", "d:p:2"] and stats.mean["T2W"] == 0.5


# ----------------------------------------------------------------- QA


def test_qa_on_clean_data(fake_root, records):
    qas = [val.qa_exam_images(r, fake_root, alignment=False) for r in records.values()]
    assert all(q.worst != "error" for q in qas), [i for q in qas for i in q.issues]
    summary = val.summarize(qas)
    # identical synthetic geometry but different noise -> no duplicates
    assert summary["duplicate_groups"] == 0


def test_qa_flags_missing_and_duplicates(fake_root, records):
    rec = ExamRecord.from_dict(records["9900000"].to_dict())
    del rec.sequences["T2W"]
    rec.missing_sequences = ["T2W"]
    qa = val.qa_record(rec)
    assert qa.worst == "error"
    dups = val.find_duplicates({"a": {"T2W": "h1"}, "b": {"T2W": "h1"}, "c": {"T2W": "h2"}})
    assert dups == [["a/T2W", "b/T2W"]]


# ----------------------------------------------------------------- splitting / leakage


def _units(n=200):
    units = []
    for p in range(n):
        for e in range(1 + (p % 7 == 0)):  # some patients have 2 exams
            units.append(sp.SplitUnit("ds", f"p{p}", f"e{p}_{e}", f"csPCa={p % 3 == 0}"))
    return units


def test_split_patient_level_and_reproducible(tmp_path):
    units = _units()
    m1 = sp.make_development_split(units, seed=7)
    m2 = sp.make_development_split(units, seed=7)
    assert m1.assignments == m2.assignments
    assert sp.make_development_split(units, seed=8).assignments != m1.assignments
    report = sp.check_leakage(m1)
    assert report.passed, report.summary_lines()
    counts = m1.counts()
    assert set(counts) == {"train", "val", "test"}
    assert 30 <= counts["test"]["patients"] <= 50  # ~1/5 of 200
    # stratification: positive share similar in every split
    pos = {s: [] for s in counts}
    for u in units:
        pos[m1.assignments[u.exam_key]].append(u.stratum.endswith("True"))
    shares = [np.mean(v) for v in pos.values()]
    assert max(shares) - min(shares) < 0.1
    path = m1.save(tmp_path / "split.json")
    assert sp.SplitManifest.load(path).assignments == m1.assignments


def test_manifest_tamper_detected(tmp_path):
    m = sp.make_development_split(_units(20), seed=1)
    path = m.save(tmp_path / "s.json")
    data = json.loads(path.read_text())
    key = next(iter(data["assignments"]))
    data["assignments"][key] = "train" if data["assignments"][key] != "train" else "test"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="hash mismatch"):
        sp.SplitManifest.load(path)


def test_leakage_checks_fail_when_they_should():
    m = sp.make_development_split(_units(50), seed=1)
    keys = sorted(m.assignments)
    train = next(k for k in keys if m.assignments[k] == "train")
    test = next(k for k in keys if m.assignments[k] == "test")
    # same patient in two splits
    bad = sp.SplitManifest(
        **{
            **m.__dict__,
            "assignments": {
                **m.assignments,
                "ds:p0:extra": "test" if m.assignments["ds:p0:e0_0"] != "test" else "train",
            },
        }
    )
    assert not sp.check_leakage(bad).checks["patient_in_single_split"]["passed"]
    # duplicate image across splits
    r = sp.check_leakage(m, exam_content_hashes={train: ["h"], test: ["h"]})
    assert not r.checks["duplicate_images_across_splits"]["passed"]
    # statistics fitted on test data
    r = sp.check_leakage(m, fitted_on=[train, test])
    assert not r.checks["statistics_fitted_on_train_only"]["passed"]
    # cross-dataset link (e.g. PROSTATEx case == PI-CAI exam) split apart
    r = sp.check_leakage(m, cross_dataset_links={train: test})
    assert not r.checks["cross_dataset_overlap"]["passed"]


def test_external_test_isolated():
    m = sp.make_development_split(_units(20), seed=1)
    sp.add_external_test(m, [sp.SplitUnit("ext", "q1", "x1")])
    assert sp.check_leakage(m).passed
    m.assignments["ext:q1:x1"] = "train"
    assert not sp.check_leakage(m).checks["external_test_isolated"]["passed"]


# ----------------------------------------------------------------- views


def test_patient_detection_refuses_lesion_mask():
    img = np.zeros((3, 10, 8, 8), np.float32)
    lesion = np.zeros((10, 8, 8), np.uint8)
    lesion[4, 2:4, 2:4] = 1
    with pytest.raises(vw.LeakageError):
        vw.views_for_exam(img, vw.EvaluationSetting.PATIENT_DETECTION, lesion_mask=lesion)
    with pytest.raises(vw.LeakageError):
        vw.select_slices(10, vw.EvaluationSetting.PATIENT_DETECTION, "lesion", lesion_mask=lesion)
    with pytest.raises(vw.LeakageError):
        vw.lesion_centred_view(img, [4, 2, 2, 5, 4, 4], setting=vw.EvaluationSetting.ANATOMY_VQA)
    views = vw.views_for_exam(img, vw.EvaluationSetting.PATIENT_DETECTION, "2.5d", context=1)
    assert len(views) == 10 and views[0].array.shape == (9, 8, 8) and not views[0].oracle


def test_lesion_view_is_marked_oracle():
    img = np.random.default_rng(0).normal(size=(3, 10, 32, 32)).astype(np.float32)
    v = vw.lesion_centred_view(img, [4, 10, 10, 6, 14, 14], size_yx=(16, 16), depth=3)
    assert v.oracle and v.array.shape == (3, 3, 16, 16)
    # bbox ends are exclusive: centre (z, y, x) = (4, 11, 11) -> output centre (1, 8, 8)
    np.testing.assert_array_equal(v.array[:, 1, 8, 8], img[:, 4, 11, 11])


# ----------------------------------------------------------------- annotation-derived text

FORBIDDEN = [
    "hypointens",
    "restricted diffusion",
    "enhanc",
    "extraprostatic",
    "extracapsular",
    "peripheral zone",
    "transition zone",
    "report",
]


def test_text_never_invents_features(records):
    for rec in records.values():
        for variant in text.TEXT_VARIANTS:
            for seed in range(3):
                t = text.generate(rec, variant, seed).text.lower()
                assert not any(w in t for w in FORBIDDEN), t


def test_text_traceability_and_separation(records):
    t = text.generate(records["9900000"], "full")
    assert all(s.source_fields for s in t.statements)
    pirads = [s for s in t.statements if s.concept in ("max_pirads", "lesion_pirads")]
    assert pirads and all(s.evidence == "radiology" for s in pirads)
    assert all("ISUP" not in s.text for s in pirads)
    assert any(s.concept == "case_isup" and s.evidence == "pathology" for s in t.statements)


def test_text_target_free_has_no_outcome(records):
    for rec in records.values():
        t = text.generate(rec, "target_free")
        concepts = {s.concept for s in t.statements}
        assert not concepts & text.TARGET_CONCEPTS
        low = t.text.lower()
        assert "isup" not in low and "cspca" not in low and "biopsy" not in low
        assert "pi-rads" not in low and "ucla" not in low  # suspicion scores leak the label


def test_text_missing_is_not_negative(records):
    t = text.generate(records["9900002"], "full")
    psad = [s for s in t.statements if s.concept == "psad"]
    assert psad and psad[0].status == "not_available" and "not available" in psad[0].text
    neg = text.generate(records["9900001"], "full").text
    assert "MRI" in neg and "histopathology" not in neg.replace("(no histopathology)", "")


def test_paraphrases_share_canonical_key(records):
    rec = records["9900003"]
    a, b = text.generate(rec, "full", 0), text.generate(rec, "full", 1)
    assert a.text != b.text and a.canonical_key == b.canonical_key
    stats = text.duplicate_text_stats(
        [text.generate(r, "radiology_only") for r in records.values()]
    )
    assert stats["n_texts"] == len(records)


def test_one_exam_per_patient():
    units = [
        sp.SplitUnit("d", "p1", "a"),
        sp.SplitUnit("d", "p1", "b"),
        sp.SplitUnit("d", "p2", "c"),
    ]
    m = sp.SplitManifest("m", 0, "manual", {}, {u.exam_key: "test" for u in units})
    kept, dropped = sp.one_exam_per_patient(
        m, "test", {"d:p1:a": "2020-05-01", "d:p1:b": "2019-01-01"}
    )
    assert kept == ["d:p1:b", "d:p2:c"] and dropped == ["d:p1:a"]


def test_grid_match_tolerates_float_noise_only():
    a = sitk.Image([100, 100, 20], sitk.sitkUInt8)
    a.SetSpacing([0.5, 0.5, 3.0])
    b = sitk.Image(a)
    d = np.array(a.GetDirection()).reshape(3, 3)
    theta = 4e-4  # rad, like NIfTI quaternion rounding
    rot = np.array([[1, -theta, 0], [theta, 1, 0], [0, 0, 1]])
    b.SetDirection((rot @ d).ravel().tolist())
    assert io.grids_match(a, b)
    c = sitk.Image(a)
    c.SetOrigin([0.5, 0, 0])  # one voxel shift
    assert not io.grids_match(a, c)
    assert io.grid_displacement_mm(a, sitk.Image([10, 10, 2], sitk.sitkUInt8)) == float("inf")


def test_official_picai_folds_loader(tmp_path):
    folds = [["99000_9900000", "99003_9900003"], ["99001_9900001", "99003_9900004"]]
    for k in range(5):
        subjects = folds[k] if k < 2 else []
        (tmp_path / f"ds-config-valid-fold-{k}.json").write_text(
            json.dumps({"subject_list": subjects})
        )
    m = sp.official_picai_folds(tmp_path)
    assert m.assignments["picai:99003:9900004"] == "fold1"
    # patient 99003 has exams in two official folds -> reported, not silently moved
    rep = sp.check_leakage(m)
    assert not rep.checks["patient_in_single_split"]["passed"]
    (tmp_path / "ds-config-valid-fold-4.json").write_text(
        json.dumps({"subject_list": ["99000_9900000"]})
    )
    with pytest.raises(ValueError):
        sp.official_picai_folds(tmp_path)
