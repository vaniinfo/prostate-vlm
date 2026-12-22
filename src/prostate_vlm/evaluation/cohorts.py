"""Locked evaluation cohorts and the external-evaluation lock.

Cohorts are written once by ``scripts/make_eval_cohorts.py`` to
``data/splits/eval_cohorts_<v>.json`` (git-ignored: contains exam keys). Each
cohort has a content hash, so every result can name exactly what it was
computed on, and comparable experiments can be checked to use the same cohort.

External evaluation is guarded: :func:`lock_external_protocol` records, *before*
any external result exists, the model reference, the decision threshold (chosen
on development data), the preprocessing version and the external cohort hash.
:func:`require_external_lock` refuses to run unless a matching lock exists.
Locks contain no patient data and are meant to be committed.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

PRIMARY_EXTERNAL = "external_primary"


class ProtocolError(RuntimeError):
    """Raised when an evaluation would violate the locked protocol."""


@dataclass(frozen=True)
class Cohort:
    name: str
    exam_keys: tuple[str, ...]
    labels: tuple[int, ...]  # 1 = csPCa
    role: str  # "development" | "external_test"
    protocol: str  # "research_split" | "official_folds" | "external"
    description: str = ""

    @property
    def patient_keys(self) -> tuple[str, ...]:
        return tuple(k.rsplit(":", 1)[0] for k in self.exam_keys)

    @property
    def prevalence(self) -> float:
        return sum(self.labels) / len(self.labels) if self.labels else float("nan")

    def content_hash(self) -> str:
        payload = json.dumps([self.name, list(self.exam_keys), list(self.labels)])
        return hashlib.sha256(payload.encode()).hexdigest()

    def label_of(self) -> dict[str, int]:
        return dict(zip(self.exam_keys, self.labels, strict=True))


def save_cohorts(cohorts: list[Cohort], path: str | Path, meta: dict[str, Any]) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "meta": meta,
        "cohorts": {
            c.name: {
                "role": c.role,
                "protocol": c.protocol,
                "description": c.description,
                "sha256": c.content_hash(),
                "exams": [[k, y] for k, y in zip(c.exam_keys, c.labels, strict=True)],
            }
            for c in cohorts
        },
    }
    path.write_text(json.dumps(data, indent=0), encoding="utf-8")
    return path


def load_cohorts(path: str | Path, verify: bool = True) -> dict[str, Cohort]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    out = {}
    for name, c in data["cohorts"].items():
        co = Cohort(
            name,
            tuple(k for k, _ in c["exams"]),
            tuple(int(y) for _, y in c["exams"]),
            c["role"],
            c["protocol"],
            c.get("description", ""),
        )
        if verify and co.content_hash() != c["sha256"]:
            raise ProtocolError(f"cohort {name} changed since it was written")
        out[name] = co
    return out


def check_same_cohort(*results: dict[str, Any]) -> None:
    """Comparable results must carry the same cohort name and hash."""
    keys = {(r["cohort"], r["cohort_sha256"]) for r in results}
    if len(keys) != 1:
        raise ProtocolError(f"results computed on different cohorts: {sorted(keys)}")


# ------------------------------------------------------------- external lock
def lock_external_protocol(
    lock_dir: str | Path,
    experiment_id: str,
    model_ref: str,
    threshold: float,
    preprocessing_version: str,
    cohort: Cohort,
    notes: str = "",
) -> Path:
    """Freeze everything that decides external results, before seeing them."""
    if cohort.role != "external_test":
        raise ProtocolError("lock only external cohorts")
    lock_dir = Path(lock_dir)
    lock_dir.mkdir(parents=True, exist_ok=True)
    path = lock_dir / f"{experiment_id}.json"
    if path.exists():
        raise ProtocolError(f"lock already exists for {experiment_id}; locks are write-once")
    path.write_text(
        json.dumps(
            {
                "experiment_id": experiment_id,
                "model_ref": model_ref,
                "threshold": threshold,
                "preprocessing_version": preprocessing_version,
                "cohort": cohort.name,
                "cohort_sha256": cohort.content_hash(),
                "locked_utc": datetime.now(UTC).isoformat(timespec="seconds"),
                "notes": notes,
            },
            indent=1,
        ),
        encoding="utf-8",
    )
    return path


def require_external_lock(
    lock_dir: str | Path,
    experiment_id: str,
    model_ref: str,
    threshold: float,
    preprocessing_version: str,
    cohort: Cohort,
) -> dict[str, Any]:
    path = Path(lock_dir) / f"{experiment_id}.json"
    if not path.exists():
        raise ProtocolError(
            f"no external lock for {experiment_id}: lock the protocol before external evaluation"
        )
    lock = json.loads(path.read_text(encoding="utf-8"))
    expected = {
        "model_ref": model_ref,
        "threshold": threshold,
        "preprocessing_version": preprocessing_version,
        "cohort": cohort.name,
        "cohort_sha256": cohort.content_hash(),
    }
    diff = {k: (lock.get(k), v) for k, v in expected.items() if lock.get(k) != v}
    if diff:
        raise ProtocolError(f"external evaluation differs from the lock: {diff}")
    return lock


# ------------------------------------------------- cohort-definition lock
def lock_cohort_definitions(
    path: str | Path, cohorts: list[Cohort], primary: str, notes: str = ""
) -> Path:
    """Write-once lock of external cohort *definitions* (hashes and counts only,
    no exam keys), created before any model is evaluated on them. The file is
    safe to commit."""
    path = Path(path)
    if path.exists():
        raise ProtocolError(f"{path} exists; cohort-definition locks are write-once")
    if any(c.role != "external_test" for c in cohorts):
        raise ProtocolError("only external cohorts are locked here")
    if primary not in {c.name for c in cohorts}:
        raise ProtocolError(f"primary cohort {primary!r} not among the locked cohorts")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "primary": primary,
                "locked_utc": datetime.now(UTC).isoformat(timespec="seconds"),
                "notes": notes,
                "cohorts": {
                    c.name: {
                        "sha256": c.content_hash(),
                        "n": len(c.exam_keys),
                        "pos": int(sum(c.labels)),
                        "description": c.description,
                    }
                    for c in cohorts
                },
            },
            indent=1,
        ),
        encoding="utf-8",
    )
    return path


def verify_cohort_definition(path: str | Path, cohort: Cohort) -> dict[str, Any]:
    """Raise ProtocolError unless ``cohort`` matches its locked definition."""
    lock = json.loads(Path(path).read_text(encoding="utf-8"))
    entry = lock["cohorts"].get(cohort.name)
    if entry is None:
        raise ProtocolError(f"{cohort.name} is not in the cohort-definition lock {path}")
    if entry["sha256"] != cohort.content_hash():
        raise ProtocolError(f"{cohort.name} differs from its locked definition")
    return entry
