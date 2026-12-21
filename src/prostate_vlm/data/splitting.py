"""Reproducible patient-level splits, split manifests and leakage checks.

The *patient* is the unit of splitting: every exam, sequence, slice and lesion
of a patient lands in the same split. Manifests are JSON files containing the
generation parameters, a SHA-256 of their own content (for tamper/drift
detection) and the assignments. Manifests contain patient IDs and are written
under the git-ignored data root -- never commit them.
"""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

MANIFEST_VERSION = "1.0"
ROLE_DEVELOPMENT = "development"
ROLE_EXTERNAL_TEST = "external_test"


@dataclass(frozen=True)
class SplitUnit:
    """One exam with the attributes the splitter needs."""

    dataset: str
    patient_id: str
    exam_id: str
    stratum: str = "all"  # e.g. "csPCa=True"; patient stratum = max over exams

    @property
    def patient_key(self) -> str:
        return f"{self.dataset}:{self.patient_id}"

    @property
    def exam_key(self) -> str:
        return f"{self.dataset}:{self.patient_id}:{self.exam_id}"


def _patient_strata(units: Iterable[SplitUnit]) -> dict[str, str]:
    """Patient stratum: the lexicographically largest exam stratum (so a patient
    with any positive exam is stratified as positive when strata are
    "csPCa=False"/"csPCa=True")."""
    strata: dict[str, str] = {}
    for u in units:
        cur = strata.get(u.patient_key)
        strata[u.patient_key] = u.stratum if cur is None else max(cur, u.stratum)
    return strata


def assign_patient_folds(units: Sequence[SplitUnit], n_folds: int, seed: int) -> dict[str, int]:
    """Stratified assignment of patients to ``n_folds`` folds (deterministic).

    Within each stratum, patients are shuffled with ``seed`` and dealt round-robin,
    starting at the currently smallest fold so fold sizes stay balanced.
    """
    if n_folds < 2:
        raise ValueError("n_folds must be >= 2")
    strata = _patient_strata(units)
    by_stratum: dict[str, list[str]] = defaultdict(list)
    for patient, s in strata.items():
        by_stratum[s].append(patient)
    rng = np.random.default_rng(seed)
    fold_sizes = [0] * n_folds
    assignment: dict[str, int] = {}
    for s in sorted(by_stratum):
        patients = sorted(by_stratum[s])
        rng.shuffle(patients)
        start = int(np.argmin(fold_sizes))
        for i, p in enumerate(patients):
            k = (start + i) % n_folds
            assignment[p] = k
            fold_sizes[k] += 1
    return assignment


@dataclass
class SplitManifest:
    name: str
    seed: int
    strategy: str
    parameters: dict[str, Any]
    # exam_key -> split name ("train", "val", "test", "fold0", ..., "external_test")
    assignments: dict[str, str]
    roles: dict[str, str] = field(default_factory=dict)  # dataset -> role
    created_utc: str = field(
        default_factory=lambda: datetime.now(UTC).isoformat(timespec="seconds")
    )
    version: str = MANIFEST_VERSION

    def content_hash(self) -> str:
        """Hash of everything that defines the split (not the creation time)."""
        payload = json.dumps(
            {
                "name": self.name,
                "seed": self.seed,
                "strategy": self.strategy,
                "parameters": self.parameters,
                "assignments": dict(sorted(self.assignments.items())),
                "roles": dict(sorted(self.roles.items())),
                "version": self.version,
            },
            sort_keys=True,
        )
        return hashlib.sha256(payload.encode()).hexdigest()

    def counts(self) -> dict[str, dict[str, int]]:
        exams: dict[str, int] = defaultdict(int)
        patients: dict[str, set[str]] = defaultdict(set)
        for exam_key, split in self.assignments.items():
            exams[split] += 1
            patients[split].add(exam_key.rsplit(":", 1)[0])
        return {s: {"exams": exams[s], "patients": len(patients[s])} for s in sorted(exams)}

    def split_of_patient(self) -> dict[str, set[str]]:
        out: dict[str, set[str]] = defaultdict(set)
        for exam_key, split in self.assignments.items():
            out[exam_key.rsplit(":", 1)[0]].add(split)
        return out

    def save(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "version": self.version,
            "name": self.name,
            "seed": self.seed,
            "strategy": self.strategy,
            "parameters": self.parameters,
            "roles": self.roles,
            "created_utc": self.created_utc,
            "counts": self.counts(),
            "sha256": self.content_hash(),
            "assignments": dict(sorted(self.assignments.items())),
        }
        path.write_text(json.dumps(data, indent=1), encoding="utf-8")
        return path

    @classmethod
    def load(cls, path: str | Path, verify: bool = True) -> SplitManifest:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        m = cls(
            name=data["name"],
            seed=data["seed"],
            strategy=data["strategy"],
            parameters=data["parameters"],
            assignments=data["assignments"],
            roles=data.get("roles", {}),
            created_utc=data.get("created_utc", ""),
            version=data.get("version", MANIFEST_VERSION),
        )
        if verify and m.content_hash() != data.get("sha256"):
            raise ValueError(f"split manifest {path} hash mismatch: file was modified")
        return m


def make_development_split(
    units: Sequence[SplitUnit],
    seed: int,
    n_folds: int = 5,
    test_folds: Sequence[int] = (0,),
    val_folds: Sequence[int] = (1,),
    name: str = "dev",
) -> SplitManifest:
    """train/val/test split by grouping patient folds (stratified, patient-level)."""
    folds = assign_patient_folds(units, n_folds, seed)
    if set(test_folds) & set(val_folds):
        raise ValueError("test and val folds overlap")
    assignments = {}
    for u in units:
        k = folds[u.patient_key]
        assignments[u.exam_key] = (
            "test" if k in test_folds else "val" if k in val_folds else "train"
        )
    return SplitManifest(
        name=name,
        seed=seed,
        strategy="stratified_patient_folds",
        parameters={
            "n_folds": n_folds,
            "test_folds": list(test_folds),
            "val_folds": list(val_folds),
        },
        assignments=assignments,
        roles={u.dataset: ROLE_DEVELOPMENT for u in units},
    )


def make_cv_split(
    units: Sequence[SplitUnit], seed: int, n_folds: int = 5, name: str = "cv"
) -> SplitManifest:
    folds = assign_patient_folds(units, n_folds, seed)
    return SplitManifest(
        name=name,
        seed=seed,
        strategy="stratified_patient_folds_cv",
        parameters={"n_folds": n_folds},
        assignments={u.exam_key: f"fold{folds[u.patient_key]}" for u in units},
        roles={u.dataset: ROLE_DEVELOPMENT for u in units},
    )


def official_picai_folds(
    splits_dir: str | Path, dataset: str = "picai", name: str = "picai_official_folds5"
) -> SplitManifest:
    """The PI-CAI challenge's 5 cross-validation folds (``picai_baseline``
    ``splits/picai/ds-config-valid-fold-<k>.json``) as a manifest.

    Exams are assigned ``fold<k>`` exactly as published; nothing is moved. Use
    :func:`check_leakage` to see whether a patient's exams fall in different
    folds. Raises if an exam is listed in more than one fold.
    """
    import json

    splits_dir = Path(splits_dir)
    assignments: dict[str, str] = {}
    for k in range(5):
        cfg = json.loads(
            (splits_dir / f"ds-config-valid-fold-{k}.json").read_text(encoding="utf-8")
        )
        for subject in cfg["subject_list"]:
            pid, sid = subject.split("_")
            key = f"{dataset}:{pid}:{sid}"
            if key in assignments:
                raise ValueError(f"{subject} listed in {assignments[key]} and fold{k}")
            assignments[key] = f"fold{k}"
    return SplitManifest(
        name=name,
        seed=-1,
        strategy="official_picai_challenge_folds",
        parameters={"source": "DIAGNijmegen/picai_baseline splits/picai", "n_folds": 5},
        assignments=assignments,
        roles={dataset: ROLE_DEVELOPMENT},
    )


def add_external_test(manifest: SplitManifest, units: Iterable[SplitUnit]) -> SplitManifest:
    """Mark a whole dataset as external test. Its exams can never be train/val."""
    for u in units:
        manifest.assignments[u.exam_key] = ROLE_EXTERNAL_TEST
        manifest.roles[u.dataset] = ROLE_EXTERNAL_TEST
    return manifest


def one_exam_per_patient(
    manifest: SplitManifest, split: str, exam_dates: Mapping[str, str]
) -> tuple[list[str], list[str]]:
    """For evaluation splits: keep one exam per patient (the earliest by
    ``exam_dates[exam_key]``, ties broken by exam key). Returns (kept, dropped)."""
    by_patient: dict[str, list[str]] = defaultdict(list)
    for k, s in manifest.assignments.items():
        if s == split:
            by_patient[k.rsplit(":", 1)[0]].append(k)
    kept, dropped = [], []
    for exams in by_patient.values():
        exams.sort(key=lambda k: (exam_dates.get(k, "9999"), k))
        kept.append(exams[0])
        dropped.extend(exams[1:])
    return sorted(kept), sorted(dropped)


# --------------------------------------------------------------------------- leakage checks


@dataclass
class LeakageReport:
    passed: bool
    checks: dict[str, dict[str, Any]]

    def summary_lines(self) -> list[str]:
        return [
            f"[{'PASS' if c['passed'] else 'FAIL'}] {name}: {c.get('detail', '')}"
            for name, c in self.checks.items()
        ]


def check_leakage(
    manifest: SplitManifest,
    exam_content_hashes: Mapping[str, Iterable[str]] | None = None,
    cross_dataset_links: Mapping[str, str] | None = None,
    fitted_on: Iterable[str] | None = None,
    training_splits: Iterable[str] = ("train",),
) -> LeakageReport:
    """Run all leakage checks on a manifest.

    Args:
        manifest: the split to check.
        exam_content_hashes: exam_key -> voxel-content hashes of its images; two
            exams in different splits sharing a hash are duplicate images.
        cross_dataset_links: known identity links between datasets
            (e.g. PROSTATEx case -> PI-CAI exam key), checked for split conflicts.
        fitted_on: exam keys used to fit any preprocessing statistic; all must be
            in ``training_splits``.
    """
    checks: dict[str, dict[str, Any]] = {}
    training_splits = set(training_splits)

    # 1. No patient in more than one split.
    multi = {p: sorted(s) for p, s in manifest.split_of_patient().items() if len(s) > 1}
    checks["patient_in_single_split"] = {
        "passed": not multi,
        "detail": f"{len(multi)} patients in >1 split",
        "examples": dict(list(multi.items())[:5]),
    }

    # 2. External test data never in train/val.
    ext_datasets = {d for d, r in manifest.roles.items() if r == ROLE_EXTERNAL_TEST}
    bad_ext = [
        k
        for k, s in manifest.assignments.items()
        if k.split(":", 1)[0] in ext_datasets and s != ROLE_EXTERNAL_TEST
    ]
    checks["external_test_isolated"] = {
        "passed": not bad_ext,
        "detail": f"{len(bad_ext)} external exams assigned to development splits",
    }

    # 3. Duplicate image content across splits.
    if exam_content_hashes is not None:
        owner: dict[str, set[str]] = defaultdict(set)
        for exam_key, hashes in exam_content_hashes.items():
            for h in hashes:
                owner[h].add(exam_key)
        dup_groups = [sorted(v) for v in owner.values() if len(v) > 1]
        cross = [g for g in dup_groups if len({manifest.assignments.get(k, "?") for k in g}) > 1]
        checks["duplicate_images_across_splits"] = {
            "passed": not cross,
            "detail": f"{len(dup_groups)} duplicate groups, {len(cross)} spanning splits",
            "examples": cross[:5],
        }

    # 4. Known cross-dataset identities (e.g. PROSTATEx inside PI-CAI).
    if cross_dataset_links is not None:
        conflicts = []
        for a, b in cross_dataset_links.items():
            sa, sb = manifest.assignments.get(a), manifest.assignments.get(b)
            if sa is not None and sb is not None and sa != sb:
                conflicts.append((a, b, sa, sb))
        checks["cross_dataset_overlap"] = {
            "passed": not conflicts,
            "detail": f"{len(conflicts)} linked exams in different splits",
            "examples": conflicts[:5],
        }

    # 5. Fitted preprocessing statistics only from training data.
    if fitted_on is not None:
        outside = [k for k in fitted_on if manifest.assignments.get(k) not in training_splits]
        checks["statistics_fitted_on_train_only"] = {
            "passed": not outside,
            "detail": f"{len(outside)} non-training exams used for fitting",
        }

    return LeakageReport(all(c["passed"] for c in checks.values()), checks)
