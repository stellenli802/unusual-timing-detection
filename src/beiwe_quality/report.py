"""Write modular output folders that a study analyst can inspect directly."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def write_tables(output_dir: str | Path, **tables: pd.DataFrame) -> None:
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(target / f"{name}.csv", index=False)


def write_manifest(output_dir: str | Path, values: dict) -> None:
    Path(output_dir, "analysis_manifest.json").write_text(json.dumps(values, indent=2), encoding="utf-8")
