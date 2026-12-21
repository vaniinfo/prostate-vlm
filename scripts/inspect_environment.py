"""Inspect hardware/software and write docs/ENVIRONMENT.md (+ optional JSON).

Usage:
    python scripts/inspect_environment.py
    python scripts/inspect_environment.py --json outputs/environment.json
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

from prostate_vlm.utils.config import load_config
from prostate_vlm.utils.environment import collect_environment, environment_to_markdown
from prostate_vlm.utils.log import setup_logging
from prostate_vlm.utils.paths import ProjectPaths, project_root

logger = logging.getLogger("inspect_environment")


def main() -> None:
    root = project_root()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=root / "configs" / "base.yaml")
    parser.add_argument("--markdown", type=Path, default=root / "docs" / "ENVIRONMENT.md")
    parser.add_argument("--json", type=Path, default=None, help="Optional JSON output path")
    args = parser.parse_args()

    setup_logging()
    paths = ProjectPaths.from_config(load_config(args.config))
    info = collect_environment(
        {"project": paths.root, "data_root": paths.data_root, "output_root": paths.output_root}
    )

    args.markdown.parent.mkdir(parents=True, exist_ok=True)
    args.markdown.write_text(environment_to_markdown(info), encoding="utf-8")
    logger.info("Wrote %s", args.markdown)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(info, indent=2), encoding="utf-8")
        logger.info("Wrote %s", args.json)

    t = info["torch"]
    if not t["installed"]:
        logger.warning("PyTorch is not installed in this environment")
    elif not t["cuda_available"]:
        logger.warning("CUDA not available to PyTorch (build: %s)", t["cuda_build"])
    for gpu in info["gpus"]:
        if gpu["memory_free_gib"] < 4:
            logger.warning(
                "GPU %s has only %.1f GiB free; another process is holding VRAM",
                gpu["name"],
                gpu["memory_free_gib"],
            )


if __name__ == "__main__":
    main()
