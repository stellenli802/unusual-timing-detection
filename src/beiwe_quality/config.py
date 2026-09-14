"""Read and validate the small JSON study configuration used by the CLI."""

from __future__ import annotations

import json
from pathlib import Path


REQUIRED_COLUMNS = {"instance_id", "participant_id", "question_id", "duration_seconds"}


def load_config(path: str | Path) -> dict:
    config_path = Path(path)
    config = json.loads(config_path.read_text(encoding="utf-8"))
    columns = config.get("columns", {})
    missing = REQUIRED_COLUMNS.difference(columns)
    if missing:
        raise ValueError(f"config.columns is missing canonical mappings: {sorted(missing)}")
    if "input_csv" not in config:
        raise ValueError("config must include input_csv")
    config["_config_path"] = str(config_path.resolve())
    return config
