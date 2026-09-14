#!/usr/bin/env python3
"""Configuration-aware single-burst ALSFRS-R timing analysis for SMART 2.0.

The current ALSFRS-R form has one informational screen and 14 response items.
Because the cutting-food item is branched by feeding-tube use, a current-form
submission is complete when its 12 unconditional items and exactly one of the
two branch items are answered: 13 answers total. Earlier archived forms did not
have display logic, so every response item displayed in those forms is required.
The script resolves this directly from each archived survey configuration.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr


TARGET_SURVEY_ID = "Q1t0zpGcvjT4Y3XzTOfUZTjV"
SCHEDULE_TOLERANCE_DAYS = 7
TIMING_MATCH_TOLERANCE_MINUTES = 30
# Do not include the literal string "None": it is a valid ALSFRS-R response
# option for several respiratory items in Android timing exports.
NO_ANSWER_VALUES = {"", "NOT_PRESENTED", "NO_ANSWER_SELECTED", "NAN", "NA", "N/A"}


@dataclass(frozen=True)
class FormVersion:
    version_index: int
    archive_start: pd.Timestamp
    response_ids: tuple[str, ...]
    branch_ids: tuple[str, ...]
    nonbranch_ids: tuple[str, ...]
    question_text: dict[str, str]

    @property
    def expected_answer_count(self) -> int:
        # Only actual display logic creates a conditional branch. Earlier forms
        # contained two cutting-food questions with instructional wording, but no
        # `display_if`; both were displayed and therefore both are required.
        return len(self.nonbranch_ids) + (1 if self.branch_ids else 0)

    @property
    def form_label(self) -> str:
        return f"{self.expected_answer_count}-of-{len(self.response_ids)}"


def snake_case(value: str) -> str:
    value = str(value).strip().lower()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return re.sub(r"_+", "_", value).strip("_")


def parse_beiwe_filename_datetime(name: str) -> pd.Timestamp:
    stem = re.sub(r"_[2-9][0-9]*$", "", Path(name).stem)
    return pd.to_datetime(stem, format="%Y-%m-%d %H_%M_%S+00_00", errors="coerce", utc=True)


def is_real_answer(value: Any) -> bool:
    if value is None or pd.isna(value):
        return False
    return str(value).strip().upper() not in NO_ANSWER_VALUES


def is_information_item(question: dict[str, Any]) -> bool:
    return "info" in str(question.get("question_type", "")).lower()


def is_branch_item(question: dict[str, Any]) -> bool:
    return question.get("display_if") not in (None, {}, [])


def load_form_versions(history_path: Path) -> list[FormVersion]:
    history = json.loads(history_path.read_text(encoding="utf-8"))
    versions = history[TARGET_SURVEY_ID]
    result: list[FormVersion] = []
    for index, version in enumerate(versions, start=1):
        content = version["survey_json"]
        response = [item for item in content if item.get("question_id") and not is_information_item(item)]
        branch = [item for item in response if is_branch_item(item)]
        if len(branch) not in (0, 2):
            raise ValueError(
                f"ALSFRS-R history version {index} has {len(branch)} conditional items; expected zero or two."
            )
        response_ids = tuple(str(item["question_id"]) for item in response)
        branch_ids = tuple(str(item["question_id"]) for item in branch)
        result.append(
            FormVersion(
                version_index=index,
                archive_start=pd.to_datetime(version["archive_start"], utc=True),
                response_ids=response_ids,
                branch_ids=branch_ids,
                nonbranch_ids=tuple(question_id for question_id in response_ids if question_id not in branch_ids),
                question_text={str(item["question_id"]): str(item.get("question_text", "")).strip() for item in response},
            )
        )
    return sorted(result, key=lambda item: item.archive_start)


def version_for_time(versions: list[FormVersion], timestamp: pd.Timestamp) -> FormVersion:
    eligible = [version for version in versions if version.archive_start <= timestamp]
    return eligible[-1] if eligible else versions[0]


def read_answer_files(raw_dir: Path, versions: list[FormVersion]) -> pd.DataFrame:
    records: list[dict[str, Any]] = []
    for path in sorted(raw_dir.glob(f"*/survey_answers/{TARGET_SURVEY_ID}/*.csv")):
        answer_time = parse_beiwe_filename_datetime(path.name)
        if pd.isna(answer_time):
            continue
        data = pd.read_csv(path, dtype=str, keep_default_na=False)
        data.columns = [snake_case(column) for column in data.columns]
        if not {"question_id", "question_type", "question_text", "answer"}.issubset(data.columns):
            continue
        form = version_for_time(versions, answer_time)
        answer_map = data.groupby("question_id", sort=False)["answer"].first().to_dict()
        answered_ids = {question_id for question_id, value in answer_map.items() if is_real_answer(value)}
        response_ids = set(form.response_ids)
        present_response_ids = set(data.loc[~data["question_type"].str.contains("info", case=False, na=False), "question_id"])
        branch_answered = tuple(question_id for question_id in form.branch_ids if question_id in answered_ids)
        nonbranch_missing = tuple(question_id for question_id in form.nonbranch_ids if question_id not in answered_ids)
        if form.branch_ids:
            complete = (
                not nonbranch_missing
                and len(branch_answered) == 1
                and len(answered_ids.intersection(response_ids)) == form.expected_answer_count
            )
            expected_answer_ids = tuple(form.nonbranch_ids) + branch_answered if complete else tuple()
        else:
            complete = not nonbranch_missing and len(answered_ids.intersection(response_ids)) == form.expected_answer_count
            expected_answer_ids = tuple(form.response_ids) if complete else tuple()
        records.append(
            {
                "user_id": path.parents[2].name,
                "answers_file": path.name,
                "answers_path": str(path),
                "answer_time": answer_time,
                "form_version_index": form.version_index,
                "form_archive_start": form.archive_start,
                "form_response_item_count": len(form.response_ids),
                "expected_answer_count": form.expected_answer_count,
                "form_label": form.form_label,
                "observed_response_item_count": len(present_response_ids),
                "answered_response_count": len(answered_ids.intersection(response_ids)),
                "branch_answered_count": len(branch_answered),
                "branch_answered_id": branch_answered[0] if len(branch_answered) == 1 else pd.NA,
                "nonbranch_missing_count": len(nonbranch_missing),
                "completion_status": "complete_valid" if complete else "incomplete_or_invalid",
                "is_complete_valid": complete,
                "expected_answer_ids": "|".join(expected_answer_ids),
                # Some Beiwe exports omit the not-presented branch row altogether;
                # it is compatible with the archived form as long as no unknown item
                # appears. Completeness itself is evaluated above from answered items.
                "question_ids_within_history": present_response_ids.issubset(response_ids),
            }
        )
    return pd.DataFrame(records).sort_values(["user_id", "answer_time", "answers_file"]).reset_index(drop=True)


def response_intervals(data: pd.DataFrame) -> list[float]:
    opened_at: pd.Timestamp | None = None
    intervals: list[float] = []
    for row in data[["parsed_time", "event"]].dropna().sort_values("parsed_time").itertuples(index=False):
        if row.event == "present":
            opened_at = row.parsed_time
        elif row.event == "unpresent" and opened_at is not None:
            seconds = (row.parsed_time - opened_at).total_seconds()
            if seconds > 0:
                intervals.append(float(seconds))
            opened_at = None
    return intervals


def parse_submitted_timing_file(path: Path) -> dict[str, Any] | None:
    try:
        with path.open(newline="", encoding="utf-8", errors="replace") as handle:
            reader = csv.DictReader(handle)
            data = [{snake_case(key): value for key, value in row.items() if key is not None} for row in reader]
    except (OSError, csv.Error):
        return None
    if not data or not {"utc_time", "question_id"}.issubset(data[0]):
        return None
    def parse_time(row: dict[str, Any]) -> datetime | None:
        try:
            return datetime.fromtimestamp(float(row.get("timestamp", "")) / 1000, tz=timezone.utc)
        except (TypeError, ValueError, OSError):
            try:
                return datetime.fromisoformat(str(row.get("utc_time", "")).replace("Z", "+00:00")).replace(tzinfo=timezone.utc)
            except ValueError:
                return None

    for row in data:
        row["parsed_time"] = parse_time(row)
        row.setdefault("question_type", "")
        row.setdefault("question_text", "")
        row.setdefault("answer", "")
    if "event" in data[0]:
        # iOS exports item display/un-display events and an explicit submission.
        submitted = [row["parsed_time"] for row in data if row.get("event", "").strip().lower() == "submitted" and row["parsed_time"] is not None]
        if len(submitted) != 1:
            return None
        submit_time = submitted[0]
        durations: dict[str, float] = {}
        texts: dict[str, str] = {}
        groups: dict[str, list[dict[str, Any]]] = {}
        for row in data:
            question_id = row.get("question_id", "").strip()
            if (
                not question_id
                or "info" in row.get("question_type", "").lower()
                or row["parsed_time"] is None
                or row["parsed_time"] > submit_time
            ):
                continue
            groups.setdefault(question_id, []).append(row)
        for question_id, group in groups.items():
            opened_at: pd.Timestamp | None = None
            intervals: list[float] = []
            for row in sorted(group, key=lambda item: item["parsed_time"]):
                event = row.get("event", "").strip().lower()
                if event == "present":
                    opened_at = row["parsed_time"]
                elif event == "unpresent" and opened_at is not None:
                    seconds = (row["parsed_time"] - opened_at).total_seconds()
                    if seconds > 0:
                        intervals.append(float(seconds))
                    opened_at = None
                if question_id not in texts and row.get("question_text", "").strip():
                    texts[question_id] = row["question_text"].strip()
            if intervals:
                durations[question_id] = float(sum(intervals))
        return {
            "platform": "iOS",
            "submit_time": submit_time,
            "durations": durations,
            "timing_question_text": texts,
        }

    # Android exports one timestamp per answer selection, bracketed by the
    # sentinel rows "Survey first rendered and displayed to user" and
    # "User hit submit". It does not contain iOS-style present/unpresent events.
    submit_rows = [row["parsed_time"] for row in data if row.get("question_id", "").strip().lower() == "user hit submit" and row["parsed_time"] is not None]
    start_rows = [row["parsed_time"] for row in data if row.get("question_id", "").strip().lower() == "survey first rendered and displayed to user" and row["parsed_time"] is not None]
    if len(submit_rows) != 1 or not start_rows:
        return None
    submit_time = submit_rows[0]
    start_time = start_rows[0]
    sentinels = {"survey first rendered and displayed to user", "user hit submit"}
    durations: dict[str, float] = {}
    texts: dict[str, str] = {}
    previous_time = start_time
    # The first selection is timed from survey render; subsequent selections
    # from the preceding selection. Revisited questions retain the first-pass
    # duration and are recorded below for audit rather than silently added.
    for row in sorted(data, key=lambda item: item["parsed_time"] or datetime.max.replace(tzinfo=timezone.utc)):
        question_id = str(row.get("question_id", "")).strip()
        if (
            not question_id
            or question_id.lower() in sentinels
            or "info" in row.get("question_type", "").lower()
            or not is_real_answer(row.get("answer", ""))
            or row["parsed_time"] is None
            or row["parsed_time"] < start_time
            or row["parsed_time"] > submit_time
        ):
            continue
        seconds = (row["parsed_time"] - previous_time).total_seconds()
        if question_id not in durations and seconds > 0:
            durations[question_id] = float(seconds)
        if question_id not in texts and str(row.get("question_text", "")).strip():
            texts[question_id] = str(row["question_text"]).strip()
        previous_time = row["parsed_time"]
    return {
        "platform": "Android",
        "submit_time": submit_time,
        "durations": durations,
        "timing_question_text": texts,
    }


def timing_file_has_submission(path: Path) -> bool:
    """Cheaply identify submitted iOS or Android timing files before pandas parsing."""
    try:
        with path.open(newline="", encoding="utf-8", errors="replace") as handle:
            reader = csv.DictReader(handle)
            columns = {snake_case(name): name for name in (reader.fieldnames or [])}
            if "event" in columns:
                return any(str(row.get(columns["event"], "")).strip().lower() == "submitted" for row in reader)
            if "question_id" in columns:
                return any(str(row.get(columns["question_id"], "")).strip().lower() == "user hit submit" for row in reader)
    except (OSError, csv.Error):
        return False
    return False


def read_submitted_timing_files(raw_dir: Path, complete_answers: pd.DataFrame) -> pd.DataFrame:
    """Read every submitted ALSFRS-R timing file on both mobile platforms.

    Filename timestamps represent scheduled notifications, not reliable submit
    times. Scanning all target-survey files avoids missing Android or delayed
    submissions; matching is performed later on the recorded submission time.
    """
    candidate_paths = (
        path
        for path in raw_dir.glob(f"*/survey_timings/{TARGET_SURVEY_ID}/*.csv")
        if timing_file_has_submission(path)
    )
    records: list[dict[str, Any]] = []
    for path in sorted(candidate_paths):
        parsed = parse_submitted_timing_file(path)
        if parsed is None:
            continue
        records.append(
            {
                "user_id": path.parents[2].name,
                "timing_file": path.name,
                "timing_path": str(path),
                "platform": parsed["platform"],
                "submit_time": parsed["submit_time"],
                "durations": parsed["durations"],
                "timing_question_text": parsed["timing_question_text"],
            }
        )
    return pd.DataFrame(records).sort_values(["user_id", "submit_time", "timing_file"]).reset_index(drop=True)


def match_complete_answers_to_timings(answers: pd.DataFrame, timings: pd.DataFrame) -> pd.DataFrame:
    complete = answers.loc[answers["is_complete_valid"]].copy()
    candidates: list[dict[str, Any]] = []
    tolerance = pd.Timedelta(minutes=TIMING_MATCH_TOLERANCE_MINUTES)
    for user_id, answer_group in complete.groupby("user_id", sort=False):
        timing_group = timings.loc[timings["user_id"].eq(user_id)]
        for answer_index, answer in answer_group.iterrows():
            for timing_index, timing in timing_group.iterrows():
                delta = abs(timing["submit_time"] - answer["answer_time"])
                if delta <= tolerance:
                    candidates.append(
                        {
                            "answer_index": answer_index,
                            "timing_index": timing_index,
                            "match_delta_seconds": delta.total_seconds(),
                        }
                    )
    used_answers: set[int] = set()
    used_timings: set[int] = set()
    accepted: list[dict[str, Any]] = []
    for candidate in sorted(candidates, key=lambda item: item["match_delta_seconds"]):
        if candidate["answer_index"] in used_answers or candidate["timing_index"] in used_timings:
            continue
        used_answers.add(candidate["answer_index"])
        used_timings.add(candidate["timing_index"])
        accepted.append(candidate)
    match_table = complete.copy()
    match_map = {item["answer_index"]: item for item in accepted}
    match_table["timing_match_status"] = np.where(match_table.index.isin(match_map), "matched", "unmatched")
    match_table["match_delta_seconds"] = match_table.index.map(
        lambda index: match_map[index]["match_delta_seconds"] if index in match_map else np.nan
    )
    match_table["timing_index"] = match_table.index.map(
        lambda index: match_map[index]["timing_index"] if index in match_map else np.nan
    )
    timing_lookup = timings.reset_index().set_index("index")
    match_table["matched_platform"] = match_table["timing_index"].map(
        lambda index: timing_lookup.at[int(index), "platform"] if pd.notna(index) else pd.NA
    )
    match_table["matched_timing_file"] = match_table["timing_index"].map(
        lambda index: timing_lookup.at[int(index), "timing_file"] if pd.notna(index) else pd.NA
    )
    matched = match_table.loc[match_table["timing_match_status"].eq("matched")].copy()
    matched["timing_index"] = matched["timing_index"].astype(int)
    matched = matched.merge(
        timings.reset_index().rename(columns={"index": "timing_index"}), on=["timing_index", "user_id"], how="left", validate="one_to_one"
    )
    return match_table, matched


def add_participant_instances(answers: pd.DataFrame) -> pd.DataFrame:
    """Assign ALSFRS-R instance from complete ALSFRS-R responses themselves.

    This deliberately does not use the separate survey named "Baseline" or an
    intervention timestamp. Instance 1 is each participant's first complete
    ALSFRS-R answer file, and later complete ALSFRS-R files are follow-ups.
    """
    result = answers.copy()
    result["alsfrs_instance"] = pd.Series(pd.NA, index=result.index, dtype="Int64")
    result["first_complete_alsfrs_time"] = pd.Series(pd.NaT, index=result.index, dtype="datetime64[ns, UTC]")
    complete = result.loc[result["is_complete_valid"]].sort_values(["user_id", "answer_time", "answers_file"]).copy()
    complete["alsfrs_instance"] = complete.groupby("user_id").cumcount() + 1
    complete["first_complete_alsfrs_time"] = complete.groupby("user_id")["answer_time"].transform("min")
    result.loc[complete.index, "alsfrs_instance"] = complete["alsfrs_instance"].astype("Int64")
    result.loc[complete.index, "first_complete_alsfrs_time"] = complete["first_complete_alsfrs_time"]
    return result


def scheduled_days(settings_path: Path) -> list[int]:
    settings = json.loads(settings_path.read_text(encoding="utf-8"))
    survey = next(item for item in settings["surveys"] if item.get("name") == "ALSFRS-R")
    return sorted(int(day) for trigger, day, _ in survey["relative_timings"] if trigger == "Baseline")


def make_timing_panel(matched: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows: list[dict[str, Any]] = []
    wave_records: list[dict[str, Any]] = []
    for record in matched.to_dict(orient="records"):
        expected_ids = [item for item in str(record["expected_answer_ids"]).split("|") if item]
        durations = record["durations"]
        duration_ids = [question_id for question_id in expected_ids if question_id in durations and durations[question_id] > 0]
        timing_complete = len(duration_ids) == len(expected_ids)
        first_complete = record["first_complete_alsfrs_time"]
        elapsed = (
            (pd.Timestamp(record["submit_time"]) - pd.Timestamp(first_complete)).total_seconds() / 86_400
            if pd.notna(first_complete)
            else np.nan
        )
        wave_id = f"{record['user_id']}|{record['answers_file']}"
        wave_records.append(
            {
                "wave_id": wave_id,
                "user_id": record["user_id"],
                "answers_file": record["answers_file"],
                "timing_file": record["timing_file"],
                "answer_time": record["answer_time"],
                "submit_time": record["submit_time"],
                "platform": record["platform"],
                "match_delta_seconds": record["match_delta_seconds"],
                "form_version_index": record["form_version_index"],
                "form_label": record["form_label"],
                "expected_answer_count": len(expected_ids),
                "n_timed_answer_items": len(duration_ids),
                "timing_complete": timing_complete,
                "alsfrs_instance": int(record["alsfrs_instance"]),
                "first_complete_alsfrs_time": first_complete,
                "days_from_first_complete_alsfrs": elapsed,
            }
        )
        if not timing_complete:
            continue
        for question_id in duration_ids:
            text = record["timing_question_text"].get(question_id, "")
            rows.append(
                {
                    "wave_id": wave_id,
                    "user_id": record["user_id"],
                    "answers_file": record["answers_file"],
                    "timing_file": record["timing_file"],
                    "submit_time": record["submit_time"],
                    "platform": record["platform"],
                    "form_version_index": record["form_version_index"],
                    "form_label": record["form_label"],
                    "question_id": question_id,
                    "question_key": f"v{record['form_version_index']}|{question_id}",
                    "question_text": text,
                    "response_duration_seconds": durations[question_id],
                }
            )
    return pd.DataFrame(wave_records), pd.DataFrame(rows)


def build_analysis_outputs(waves: pd.DataFrame, items: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    selected = waves.loc[waves["timing_complete"]].copy()
    selected = selected.sort_values(["user_id", "alsfrs_instance", "submit_time"])
    panel = items.merge(
        selected[["wave_id", "alsfrs_instance", "days_from_first_complete_alsfrs"]],
        on="wave_id", how="inner", validate="many_to_one"
    )
    reference = (
        panel.groupby(["question_key", "question_id", "form_version_index", "question_text"], as_index=False)
        .agg(n_items=("response_duration_seconds", "size"), median_seconds=("response_duration_seconds", "median"),
             p05_seconds=("response_duration_seconds", lambda values: values.quantile(0.05)))
    )
    panel = panel.merge(reference, on=["question_key", "question_id", "form_version_index", "question_text"], how="left", validate="many_to_one")
    panel["log10_relative_seconds"] = np.log10(panel["response_duration_seconds"]) - np.log10(panel["median_seconds"])
    panel["is_question_fast"] = panel["response_duration_seconds"] < panel["p05_seconds"]
    wave_summary = (
        panel.groupby(["wave_id", "user_id", "platform", "form_version_index", "form_label", "alsfrs_instance", "days_from_first_complete_alsfrs"], as_index=False)
        .agg(n_items=("question_id", "nunique"), median_relative_log10_seconds=("log10_relative_seconds", "median"),
             fast_item_share=("is_question_fast", "mean"), median_seconds=("response_duration_seconds", "median"))
        .sort_values(["user_id", "alsfrs_instance"])
    )
    participant = (
        wave_summary.groupby("user_id", as_index=False)
        .agg(n_waves=("wave_id", "nunique"), first_alsfrs_instance=("alsfrs_instance", "min"),
             last_alsfrs_instance=("alsfrs_instance", "max"), median_relative_timing=("median_relative_log10_seconds", "median"),
             median_fast_share=("fast_item_share", "median"))
    )
    participant["spearman_rho_by_instance"] = np.nan
    participant["spearman_pvalue"] = np.nan
    for index, row in participant.iterrows():
        user_values = wave_summary.loc[wave_summary["user_id"].eq(row["user_id"])]
        if len(user_values) >= 3:
            result = spearmanr(user_values["alsfrs_instance"], user_values["median_relative_log10_seconds"])
            participant.loc[index, "spearman_rho_by_instance"] = result.statistic
            participant.loc[index, "spearman_pvalue"] = result.pvalue
    return selected, panel, wave_summary.merge(participant[["user_id", "n_waves", "spearman_rho_by_instance", "spearman_pvalue"]], on="user_id", how="left")


def save_figures(output_dir: Path, answers: pd.DataFrame, attrition: pd.DataFrame, wave_summary: pd.DataFrame) -> None:
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    completion = (
        answers.groupby(["form_label", "form_response_item_count", "expected_answer_count"], as_index=False)
        .agg(n_answer_files=("answers_file", "size"), n_complete=("is_complete_valid", "sum"))
        .sort_values(["form_response_item_count", "expected_answer_count"])
    )
    completion["completion_rate"] = completion["n_complete"] / completion["n_answer_files"]
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    bars = ax.bar(completion["form_label"], completion["completion_rate"] * 100, color=["#8AA6A3", "#2A6F97"])
    ax.set(ylim=(0, 100), ylabel="Complete answer files (%)", xlabel="Version-specific completeness rule",
           title="ALSFRS-R completion depends on the form version")
    for bar, row in zip(bars, completion.itertuples(index=False)):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2, f"{row.n_complete}/{row.n_answer_files}", ha="center", va="bottom")
    fig.tight_layout()
    fig.savefig(output_dir / "completion_by_form.png", dpi=220)
    plt.close(fig)

    ordered = attrition.iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    bars = ax.barh(ordered["stage"], ordered["participants"], color="#2A6F97")
    for bar, value in zip(bars, ordered["participants"]):
        ax.text(value + 0.6, bar.get_y() + bar.get_height() / 2, str(value), va="center")
    ax.set(xlabel="Participants", title="Eligibility for the completed all-platform timing analysis")
    ax.set_xlim(0, max(ordered["participants"]) * 1.16)
    fig.tight_layout()
    fig.savefig(output_dir / "analysis_attrition.png", dpi=220)
    plt.close(fig)

    if wave_summary.empty:
        return
    visit = (
        wave_summary.groupby("alsfrs_instance", as_index=False)
        .agg(median_relative=("median_relative_log10_seconds", "median"), q25=("median_relative_log10_seconds", lambda values: values.quantile(.25)),
             q75=("median_relative_log10_seconds", lambda values: values.quantile(.75)), n_participants=("user_id", "nunique"),
             median_fast_share=("fast_item_share", "median"))
    )
    fig, axes = plt.subplots(2, 1, figsize=(11.5, 8), sharex=True, constrained_layout=True)
    for _, participant in wave_summary.groupby("user_id", sort=False):
        axes[0].plot(participant["alsfrs_instance"], participant["median_relative_log10_seconds"], color="#9DB7C5", alpha=.30, linewidth=1, marker="o", markersize=2.3)
    axes[0].fill_between(visit["alsfrs_instance"], visit["q25"], visit["q75"], color="#2A6F97", alpha=.18, label="participant IQR")
    axes[0].plot(visit["alsfrs_instance"], visit["median_relative"], color="#174A63", linewidth=2.5, marker="o", label="participant median")
    axes[0].axhline(0, color="#BB3E03", linestyle="--", linewidth=1, label="item-specific typical speed")
    axes[0].set(ylabel="Median log10(seconds) − item median", title="Relative response timing across complete ALSFRS-R instances")
    axes[0].legend(frameon=False, ncol=3, fontsize=9, loc="upper right")
    axes[1].plot(visit["alsfrs_instance"], visit["median_fast_share"] * 100, color="#BB3E03", marker="o", linewidth=2)
    axes[1].set(ylabel="Lowest-5% item share (%)", xlabel="ALSFRS-R instance (1 = first complete response)", ylim=(0, max(12, visit["median_fast_share"].max() * 130)))
    axes[1].set_xticks(visit["alsfrs_instance"], ["Baseline" if index == 1 else f"FU {index - 1}" for index in visit["alsfrs_instance"]], rotation=0, fontsize=8)
    for row in visit.itertuples(index=False):
        axes[1].annotate(f"n={row.n_participants}", (row.alsfrs_instance, 0), xytext=(0, 5), textcoords="offset points", ha="center", fontsize=7, color="#4C4C4C")
    fig.savefig(output_dir / "relative_timing_and_fast_tail_by_instance.png", dpi=220)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-data", type=Path, required=True)
    parser.add_argument("--settings", type=Path, required=True)
    parser.add_argument("--history", type=Path, required=True)
    parser.add_argument("--interventions", type=Path, help="Deprecated: ALSFRS-R baseline is derived from the first complete ALSFRS-R response.")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    versions = load_form_versions(args.history.resolve())
    answers = read_answer_files(args.raw_data.resolve(), versions)
    answers = add_participant_instances(answers)
    timings = read_submitted_timing_files(args.raw_data.resolve(), answers.loc[answers["is_complete_valid"]])
    timing_match_inventory, matched = match_complete_answers_to_timings(answers, timings)
    days = scheduled_days(args.settings.resolve())
    wave_inventory, raw_items = make_timing_panel(matched)
    selected_waves, item_panel, wave_summary = build_analysis_outputs(wave_inventory, raw_items)

    attrition = pd.DataFrame(
        [
            {"stage": "ALSFRS-R answer-file participants", "participants": int(answers["user_id"].nunique())},
            {"stage": "Complete answer-file participants", "participants": int(answers.loc[answers["is_complete_valid"], "user_id"].nunique())},
            {"stage": "Complete submissions matched to iOS or Android timing", "participants": int(matched["user_id"].nunique())},
            {"stage": "Complete submissions with all item timings", "participants": int(wave_inventory.loc[wave_inventory["timing_complete"], "user_id"].nunique())},
            {"stage": "Complete all-platform timing panel", "participants": int(selected_waves["user_id"].nunique())},
            {"stage": "At least two complete timed instances", "participants": int((wave_summary.groupby("user_id")["wave_id"].nunique() >= 2).sum()) if not wave_summary.empty else 0},
        ]
    )
    completion_by_form = (
        answers.groupby(["form_version_index", "form_label", "form_response_item_count", "expected_answer_count"], as_index=False)
        .agg(answer_files=("answers_file", "size"), participants=("user_id", "nunique"), complete_files=("is_complete_valid", "sum"))
        .sort_values("form_version_index")
    )
    completion_by_form["completion_rate"] = completion_by_form["complete_files"] / completion_by_form["answer_files"]
    visit_summary = (
        wave_summary.groupby("alsfrs_instance", as_index=False)
        .agg(waves=("wave_id", "size"), participants=("user_id", "nunique"), median_relative_log10_seconds=("median_relative_log10_seconds", "median"),
             q25=("median_relative_log10_seconds", lambda values: values.quantile(.25)), q75=("median_relative_log10_seconds", lambda values: values.quantile(.75)),
             median_fast_item_share=("fast_item_share", "median"))
        .sort_values("alsfrs_instance")
    )

    answers.to_csv(output_dir / "answer_file_completeness.csv", index=False)
    timings.drop(columns=[column for column in ["durations", "timing_question_text"] if column in timings], errors="ignore").to_csv(
        output_dir / "submitted_timing_files_inventory.csv", index=False
    )
    timing_match_inventory.to_csv(output_dir / "complete_answer_timing_match_inventory.csv", index=False)
    wave_inventory.drop(columns=[column for column in ["durations", "timing_question_text"] if column in wave_inventory], errors="ignore").to_csv(output_dir / "timing_wave_inventory.csv", index=False)
    selected_waves.to_csv(output_dir / "complete_all_platform_wave_inventory.csv", index=False)
    raw_items.to_csv(output_dir / "complete_item_timing_panel_unaligned.csv", index=False)
    item_panel.to_csv(output_dir / "complete_all_platform_item_timing_panel.csv", index=False)
    wave_summary.to_csv(output_dir / "complete_all_platform_wave_relative_timing.csv", index=False)
    attrition.to_csv(output_dir / "participant_attrition.csv", index=False)
    completion_by_form.to_csv(output_dir / "completion_by_history_version.csv", index=False)
    visit_summary.to_csv(output_dir / "visit_relative_timing_summary.csv", index=False)
    save_figures(output_dir, answers, attrition, wave_summary)

    manifest = {
        "target_survey_id": TARGET_SURVEY_ID,
        "configured_schedule_days_after_study_baseline": days,
        "analysis_baseline": "Each participant's first complete ALSFRS-R answer file; the separate survey named Baseline is not used.",
        "current_form_completeness_rule": "13 of 14 response questions: all 12 unconditional items plus exactly one cutting-food branch item",
        "historical_form_handling": "Each answer file is evaluated using the active archived survey version. Forms without display_if logic require every response item; conditional forms require all unconditional items plus exactly one branch item.",
        "answer_file_count": int(len(answers)),
        "complete_answer_file_count": int(answers["is_complete_valid"].sum()),
        "complete_answer_participant_count": int(answers.loc[answers["is_complete_valid"], "user_id"].nunique()),
        "submitted_timing_file_count": int(len(timings)),
        "submitted_timing_files_by_platform": timings["platform"].value_counts().to_dict(),
        "matched_complete_timing_count": int(len(matched)),
        "matched_complete_timing_by_platform": matched["platform"].value_counts().to_dict(),
        "complete_all_platform_timing_wave_count": int(len(selected_waves)),
        "complete_all_platform_timing_participant_count": int(selected_waves["user_id"].nunique()),
        "timing_waves_by_platform": selected_waves["platform"].value_counts().to_dict(),
    }
    (output_dir / "analysis_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(json.dumps(manifest, indent=2))
    print(f"Output directory: {output_dir}")


if __name__ == "__main__":
    main()
