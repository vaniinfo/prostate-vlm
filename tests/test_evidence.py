"""Integrity checks for the Phase 1 evidence tables (docs/evidence/*.json)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest

EVIDENCE_FILES = [
    "literature.json",
    "models.json",
    "datasets.json",
    "paired_data_sources.json",
    "dataset_overlaps.json",
]
SOURCE_FIELDS = ("doi_or_url", "official_url", "sources", "evidence_url", "source", "repo_url")


@pytest.fixture(scope="module")
def evidence_dir(repo_root: Path) -> Path:
    return repo_root / "docs" / "evidence"


@pytest.fixture(scope="module")
def builder(repo_root: Path) -> ModuleType:
    path = repo_root / "scripts" / "build_evidence_tables.py"
    spec = importlib.util.spec_from_file_location("build_evidence_tables", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _records(evidence_dir: Path, name: str) -> list[dict]:
    data = json.loads((evidence_dir / name).read_text(encoding="utf-8"))
    assert "verification_legend" in data and "caveat" in data
    return data["records"]


@pytest.mark.parametrize("name", EVIDENCE_FILES)
def test_every_record_has_a_source(evidence_dir: Path, name: str) -> None:
    for rec in _records(evidence_dir, name):
        assert any(rec.get(f) for f in SOURCE_FIELDS), f"{name}: record without source: {rec}"


@pytest.mark.parametrize("name", [n for n in EVIDENCE_FILES if n != "dataset_overlaps.json"])
def test_every_record_has_verification_status(evidence_dir: Path, name: str) -> None:
    for rec in _records(evidence_dir, name):
        assert rec.get("verification_status"), f"{name}: {rec.get('id') or rec.get('name')}"


@pytest.mark.parametrize("name", ["models.json", "datasets.json"])
def test_ids_unique(evidence_dir: Path, name: str) -> None:
    ids = [r["id"] for r in _records(evidence_dir, name)]
    assert len(ids) == len(set(ids))


def test_reference_key_dedupes_doi_and_arxiv(builder: ModuleType) -> None:
    a = {"doi_or_url": "https://doi.org/10.1038/S41746-026-02670-X", "title": "A"}
    b = {"doi_or_url": "10.1038/s41746-026-02670-x (PMID 1)", "title": "B"}
    assert builder.reference_key(a) == builder.reference_key(b)
    c = {"doi_or_url": "https://arxiv.org/abs/2611.35785", "title": "x"}
    d = {"doi_or_url": "", "venue": "arXiv:2611.35785 (cs.CV)", "title": "y"}
    assert builder.reference_key(c) == builder.reference_key(d) == "arxiv:2611.35785"


def test_build_references_merges_and_flags_unverified(builder: ModuleType, tmp_path: Path) -> None:
    recs = [
        {
            "id": "p1",
            "title": "T",
            "authors": "A",
            "year": 2026,
            "venue": "V",
            "doi_or_url": "10.1/x",
            "peer_review_status": "preprint",
            "verification_status": "unverified",
        },
        {
            "id": "p2",
            "title": "T",
            "authors": "A",
            "year": 2026,
            "venue": "V",
            "doi_or_url": "https://doi.org/10.1/x",
            "peer_review_status": "preprint",
            "verification_status": "verified_record",
            "lead_spot_check": "ok",
        },
        {
            "id": "p3",
            "title": "U",
            "authors": "B",
            "year": 2025,
            "venue": "W",
            "doi_or_url": "10.2/y",
            "peer_review_status": "peer_reviewed",
            "verification_status": "unverified",
        },
    ]
    out = tmp_path / "REFERENCES.md"
    assert builder.build_references(recs, out) == 2
    text = out.read_text(encoding="utf-8")
    assert "`p1`, `p2`" in text and "verified (record) ✔︎" in text
    assert "**UNVERIFIED**" in text  # p3 keeps its unverified flag
