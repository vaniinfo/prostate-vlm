"""Download the MR series and expert DICOM-SEG masks of TCIA Prostate-MRI-US-Biopsy
from NCI Imaging Data Commons (IDC). Ultrasound series (~68 GB) are skipped.

Licence: CC BY 4.0 (TCIA). Cite doi:10.7937/TCIA.2020.A61IOC1A and the IDC.
Verification of access, contents and caveats: docs/EXTERNAL_DATASET_VERIFICATION.md.

Usage:
    python scripts/download_prostate_mri_us_biopsy.py            # dry run: counts and size
    python scripts/download_prostate_mri_us_biopsy.py --download

Data goes to ``<data_root>/raw/prostate_mri_us_biopsy/dicom`` (git-ignored).
Requires ``pip install idc-index``.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime

from prostate_vlm.utils.config import load_config
from prostate_vlm.utils.paths import ProjectPaths

QUERY = """
SELECT SeriesInstanceUID, Modality, series_size_MB
FROM index
WHERE collection_id = 'prostate_mri_us_biopsy'
  AND (Modality = 'MR'
       OR (Modality = 'SEG' AND analysis_result_id = 'prostate_mri_us_biopsy_dicom_annotations'))
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", default="configs/base.yaml")
    ap.add_argument("--download", action="store_true", help="actually download (default: dry run)")
    args = ap.parse_args()

    from idc_index import IDCClient

    paths = ProjectPaths.from_config(load_config(args.config))
    out = paths.raw / "prostate_mri_us_biopsy"
    client = IDCClient()
    sel = client.sql_query(QUERY)
    summary = {
        "idc_index_version": getattr(client, "get_idc_version", lambda: "unknown")(),
        "n_series": int(len(sel)),
        "series_by_modality": sel.Modality.value_counts().to_dict(),
        "size_gb": round(float(sel.series_size_MB.sum()) / 1024, 2),
        "query": " ".join(QUERY.split()),
        "utc": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    print(json.dumps(summary, indent=2))
    if not args.download:
        print("dry run; pass --download to fetch")
        return
    (out / "dicom").mkdir(parents=True, exist_ok=True)
    (out / "download_manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    client.download_from_selection(
        downloadDir=str(out / "dicom"),
        seriesInstanceUID=list(sel.SeriesInstanceUID),
        use_s5cmd_sync=True,
    )


if __name__ == "__main__":
    main()
