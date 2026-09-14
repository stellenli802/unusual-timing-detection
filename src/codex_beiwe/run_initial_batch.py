#!/usr/bin/env python3
"""Download survey data and compute Forest survey stats for configured studies.

This intentionally downloads only survey_answers and survey_timings.  It does
not run GPS, communication, accelerometer, or thesis quality analyses.
"""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SRC_ROOT = ROOT.parent
FOREST_MANO = SRC_ROOT / "forest_mano"
sys.path.insert(0, str(FOREST_MANO))

import keyring_studies  # noqa: E402  # loads credential environment variables
import mano  # noqa: E402
from forest.sycamore.base import compute_survey_stats  # noqa: E402
from helper_functions import download_data  # noqa: E402


STUDIES = [
    {
        "study_name": "MGH Parks SMART COVID-19 Study",
        "study_id": "po9C2MYg8jZrySopcRFFFoBJ",
        "study_slug": "mgh_parks_smart_covid_19",
        "settings": "MGH_Parks_Smartphone-based_Metrics_to_Assess_Recovery_Trajectory_after_COVID-19__The_SMART_COVID-19_Study_surveys_and_settings.json",
        "intervention": "po9C2MYg8jZrySopcRFFFoBJ_intervention_data.json",
        "history": "po9C2MYg8jZrySopcRFFFoBJ_surveys_history_data.json",
    },
    {
        "study_name": "Helsinki University Vanhatalo Test Study",
        "study_id": "5a675c0f03d3c4678f9780a6",
        "study_slug": "helsinki_vanhatalo_test_study",
        "settings": "Helsinki_University_Vanhatalo_Test_Study_surveys_and_settings.json",
        "intervention": "5a675c0f03d3c4678f9780a6_intervention_data.json",
        "history": "5a675c0f03d3c4678f9780a6_surveys_history_data.json",
    },
    {
        "study_name": "UCSD Little RDS Study",
        "study_id": "5a3a862503d3c42e3217bb90",
        "study_slug": "ucsd_little_rds_study",
        "settings": "UCSD_Little_RDS_Study_surveys_and_settings.json",
        "intervention": "5a3a862503d3c42e3217bb90_intervention_data.json",
        "history": "5a3a862503d3c42e3217bb90_surveys_history_data.json",
    },
]

PENDING_STUDIES = [
    {
        "study_name": "phebe_1",
        "study_id": "rqgHQLEhm20NNj6DEh1OQ4eF",
        "study_slug": "phebe_1",
    },
    {
        "study_name": "BIDMC Torous ALZ",
        "study_id": "5a70aff503d3c468907c2f91",
        "study_slug": "bidmc_torous_alz",
    },
]


def copy_configs(study: dict[str, str]) -> dict[str, Path]:
    source = ROOT / "config"
    destination = ROOT / "studies" / study["study_slug"] / "config"
    destination.mkdir(parents=True, exist_ok=True)
    result: dict[str, Path] = {}
    for key, destination_name in [
        ("settings", "study_settings.json"),
        ("intervention", "interventions.json"),
        ("history", "survey_edits_history.json"),
    ]:
        path = source / study[key]
        if not path.is_file():
            raise FileNotFoundError(f"Missing {key} export for {study['study_name']}: {path}")
        copied = destination / destination_name
        shutil.copy2(path, copied)
        result[key] = copied
    return result


def write_study_manifest(study: dict[str, str], config_paths: dict[str, Path], start: str, end: str, state: str) -> None:
    study_root = ROOT / "studies" / study["study_slug"]
    study_root.mkdir(parents=True, exist_ok=True)
    manifest = {
        **study,
        "timezone": "America/New_York",
        "time_start": start,
        "time_end": end,
        "streams": ["survey_answers", "survey_timings"],
        "config_paths": {key: str(value) for key, value in config_paths.items()},
        "status": state,
        "excluded_analyses": ["gps", "communication", "accelerometer", "survey_quality"],
    }
    (study_root / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def update_batch_manifest(rows: list[dict[str, str]]) -> None:
    path = ROOT / "manifests" / "studies.csv"
    fields = [
        "study_name", "study_id", "study_slug", "time_start", "time_end", "timezone",
        "configuration_status", "data_status", "survey_stats_status", "notes",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run_study(study: dict[str, str], start: str, end: str, download: bool, survey_stats: bool) -> dict[str, str]:
    config_paths = copy_configs(study)
    study_root = ROOT / "studies" / study["study_slug"]
    raw = study_root / "raw_data"
    survey_output = study_root / "survey_output"
    (study_root / "logs").mkdir(parents=True, exist_ok=True)
    write_study_manifest(study, config_paths, start, end, "configured")

    data_status = "not_run"
    survey_stats_status = "not_run"
    if download:
        credentials = mano.keyring_from_env()
        download_data(
            credentials, study["study_id"], str(raw), "America/New_York", [], start, end,
            ["survey_answers", "survey_timings"],
        )
        data_status = "complete" if any(raw.iterdir()) else "no_data_returned"

    if survey_stats and data_status == "complete":
        compute_survey_stats(
            study_folder=str(raw),
            output_folder=str(survey_output),
            config_path=str(config_paths["settings"]),
            tz_str="America/New_York",
            users=None,
            start_date=start,
            end_date=end,
            interventions_filepath=str(config_paths["intervention"]),
            history_path=str(config_paths["history"]),
        )
        survey_stats_status = "complete"

    overall_status = "complete" if data_status == "complete" and survey_stats_status == "complete" else data_status
    write_study_manifest(study, config_paths, start, end, overall_status)
    return {
        "study_name": study["study_name"],
        "study_id": study["study_id"],
        "study_slug": study["study_slug"],
        "time_start": start,
        "time_end": end,
        "timezone": "America/New_York",
        "configuration_status": "complete",
        "data_status": data_status,
        "survey_stats_status": survey_stats_status,
        "notes": "survey_answers and survey_timings only; survey stats require downloaded participant folders",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-date", default="2016-03-01")
    parser.add_argument("--end-date", default=date.today().isoformat())
    parser.add_argument("--no-download", action="store_true")
    parser.add_argument("--no-survey-stats", action="store_true")
    args = parser.parse_args()
    rows = []
    for study in STUDIES:
        print(f"\n=== {study['study_name']} ({study['study_id']}) ===", flush=True)
        rows.append(run_study(study, args.start_date, args.end_date, not args.no_download, not args.no_survey_stats))
        update_batch_manifest(rows)
    for study in PENDING_STUDIES:
        study_root = ROOT / "studies" / study["study_slug"]
        (study_root / "config").mkdir(parents=True, exist_ok=True)
        (study_root / "raw_data").mkdir(exist_ok=True)
        (study_root / "logs").mkdir(exist_ok=True)
        (study_root / "manifest.json").write_text(json.dumps({
            **study,
            "status": "configuration_pending",
            "required_files": ["study_settings.json", "interventions.json", "survey_edits_history.json"],
        }, indent=2), encoding="utf-8")
        rows.append({
            "study_name": study["study_name"], "study_id": study["study_id"], "study_slug": study["study_slug"],
            "time_start": args.start_date, "time_end": args.end_date, "timezone": "unknown",
            "configuration_status": "pending", "data_status": "not_run", "survey_stats_status": "not_run",
            "notes": "Awaiting Study Settings, Intervention, and Survey Edits History JSON exports",
        })
    update_batch_manifest(rows)


if __name__ == "__main__":
    main()
