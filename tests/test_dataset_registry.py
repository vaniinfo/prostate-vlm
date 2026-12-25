"""The dataset registry Markdown must match its CSV source of truth."""

import csv
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = {
    "id",
    "dataset_name",
    "source_institution",
    "official_url",
    "publication",
    "size_publisher",
    "imaging",
    "annotation",
    "ground_truth",
    "clinical_variables",
    "text_availability",
    "access",
    "license",
    "overlap",
    "research_suitability",
    "project_role",
    "local_status",
    "local_measured",
    "verification_sources",
    "verified_on",
}


def test_registry_markdown_in_sync_with_csv():
    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts/build_dataset_registry.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0, r.stdout + r.stderr


def test_registry_csv_columns_and_unique_ids():
    with (ROOT / "docs/DATASET_REGISTRY.csv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert REQUIRED <= set(rows[0])
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        assert r["project_role"].strip(), r["id"]
        assert r["verified_on"].strip(), r["id"]
