#!/usr/bin/env python3
"""Reconstruct submitted survey instances from Beiwe answer and timing files.

The unit of analysis is an answer submission, not a timing file.  One submitted
instance may span several timing files when a participant exits and reopens a
survey.  For iOS-style timing logs, item duration is therefore the sum of every
non-overlapping ``present -> unpresent`` interval across all timing files in the
submission window.

The default 12-hour lookback reproduces the SMART 1 analysis.  A previous
matched submission is always a hard boundary so timing from two submitted
instances is never combined.  Exact duplicate events/intervals are removed to
handle Beiwe ``_2`` export files that repeat events from another timing file.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Any

import pandas as pd


SYSTEM_QUESTION_IDS = {
    "",
    "User hit submit",
    "Survey first rendered and displayed to user",
}


def parse_beiwe_filename_timestamp(path_or_name: str | Path) -> pd.Timestamp | None:
    """Parse a Beiwe filename, including collision suffixes such as ``_2``."""
    stem = Path(path_or_name).stem
    stem = re.sub(r"_\d+$", "", stem)
    parsed = pd.to_datetime(stem.replace("_", ":"), utc=True, errors="coerce")
    return None if pd.isna(parsed) else parsed


def _normalized_columns(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.copy()
    frame.columns = [
        str(column).strip().lower().replace(" ", "_") for column in frame.columns
    ]
    return frame


def read_timing_events(raw_data: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read iOS timing files and return event rows plus one row per source file."""
    event_frames: list[pd.DataFrame] = []
    file_rows: list[dict[str, Any]] = []
    for path in sorted(raw_data.glob("*/survey_timings/*/*.csv")):
        relative = path.relative_to(raw_data).parts
        participant_id, survey_id = relative[0], relative[2]
        base = {
            "beiwe_id": participant_id,
            "survey_id": survey_id,
            "timing_file": path.name,
            "timing_filepath": str(path),
            "timing_file_timestamp": parse_beiwe_filename_timestamp(path),
        }
        try:
            frame = _normalized_columns(pd.read_csv(path, keep_default_na=False))
        except Exception as error:  # retain unreadable files in the audit
            file_rows.append({
                **base,
                "timing_parse_status": "parse_error",
                "timing_parse_error": str(error),
                "timing_rows": 0,
                "has_present_event": False,
                "has_submitted_event": False,
            })
            continue

        if "utc_time" in frame:
            frame["event_time"] = pd.to_datetime(
                frame["utc_time"], utc=True, errors="coerce", format="mixed"
            )
        elif "timestamp" in frame:
            frame["event_time"] = pd.to_datetime(
                pd.to_numeric(frame["timestamp"], errors="coerce"),
                unit="ms",
                utc=True,
                errors="coerce",
            )
        else:
            frame["event_time"] = pd.NaT

        for column in ["question_id", "question_text", "question_type", "answer", "event"]:
            if column not in frame:
                frame[column] = ""
            frame[column] = frame[column].astype(str).str.strip()
        frame["event"] = frame["event"].str.lower()
        if "survey_id" in frame:
            # A timing export should contain one survey, but filter defensively.
            frame = frame[
                frame["survey_id"].astype(str).str.strip().isin(["", survey_id])
            ].copy()

        for key, value in base.items():
            frame[key] = value
        frame["source_row"] = range(len(frame))
        event_frames.append(frame[[
            "beiwe_id", "survey_id", "timing_file", "timing_filepath",
            "timing_file_timestamp", "source_row", "event_time", "question_id",
            "question_text", "question_type", "answer", "event",
        ]])
        file_rows.append({
            **base,
            "timing_parse_status": "parsed",
            "timing_parse_error": None,
            "timing_rows": int(len(frame)),
            "has_present_event": bool(frame["event"].eq("present").any()),
            "has_submitted_event": bool(frame["event"].eq("submitted").any()),
        })

    events = pd.concat(event_frames, ignore_index=True) if event_frames else pd.DataFrame()
    files = pd.DataFrame(file_rows)
    return events, files


def _answer_timestamp(value: Any) -> pd.Timestamp | None:
    parsed = pd.to_datetime(str(value).replace("_", ":"), utc=True, errors="coerce")
    return None if pd.isna(parsed) else parsed


def _unique_submit_events(events: pd.DataFrame) -> pd.DataFrame:
    if events.empty:
        return pd.DataFrame(columns=["beiwe_id", "survey_id", "event_time"])
    submits = events[
        events["event"].eq("submitted")
        | events["question_id"].eq("User hit submit")
    ].copy()
    return (
        submits.dropna(subset=["event_time"])
        .sort_values(["beiwe_id", "survey_id", "event_time", "timing_file"])
        .drop_duplicates(["beiwe_id", "survey_id", "event_time"])
        .reset_index(drop=True)
    )


def match_answer_submit_anchors(
    answer_instances: pd.DataFrame,
    events: pd.DataFrame,
    tolerance_seconds: float = 300,
) -> pd.DataFrame:
    """Match each answer file one-to-one to the nearest unique submit event."""
    answers = answer_instances.copy()
    answers["answer_submit_time"] = answers["submitted_at_utc"].map(_answer_timestamp)
    submits = _unique_submit_events(events)
    output: list[dict[str, Any]] = []

    for (beiwe_id, survey_id), group in answers.groupby(["beiwe_id", "survey_id"]):
        candidates = submits[
            submits["beiwe_id"].eq(beiwe_id) & submits["survey_id"].eq(survey_id)
        ].copy()
        used_times: set[pd.Timestamp] = set()
        for _, answer in group.sort_values("answer_submit_time").iterrows():
            answer_time = answer["answer_submit_time"]
            chosen = None
            if pd.notna(answer_time) and not candidates.empty:
                available = candidates[~candidates["event_time"].isin(used_times)].copy()
                if not available.empty:
                    available["difference_seconds"] = (
                        available["event_time"] - answer_time
                    ).abs().dt.total_seconds()
                    nearest = available.sort_values(
                        ["difference_seconds", "event_time"]
                    ).iloc[0]
                    if nearest["difference_seconds"] <= tolerance_seconds:
                        chosen = nearest
                        used_times.add(nearest["event_time"])

            row = answer.to_dict()
            row["chosen_submit_time"] = chosen["event_time"] if chosen is not None else pd.NaT
            row["submit_time_difference_seconds"] = (
                float(chosen["difference_seconds"]) if chosen is not None else pd.NA
            )
            row["submit_anchor_status"] = (
                "matched_submit_event" if chosen is not None else "no_matching_submit_event"
            )
            output.append(row)

    return pd.DataFrame(output)


def displayed_intervals(events: pd.DataFrame) -> pd.DataFrame:
    """Return deduplicated iOS displayed intervals from one reconstructed bundle.

    Pairing occurs within each source timing file so an unmatched ``present``
    event is never stretched across time while the app is closed.  Identical
    intervals repeated in collision/duplicate files are removed afterwards.
    """
    rows: list[dict[str, Any]] = []
    if events.empty:
        return pd.DataFrame(columns=[
            "question_id", "interval_start", "interval_end", "duration_seconds",
            "timing_file", "interval_closed", "interval_close_reason",
        ])

    question_events = events[
        events["question_id"].notna()
        & ~events["question_id"].isin(SYSTEM_QUESTION_IDS)
    ].copy()
    for (timing_file, question_id), group in question_events.groupby(
        ["timing_file", "question_id"], sort=False
    ):
        group = group.dropna(subset=["event_time"]).sort_values(
            ["event_time", "source_row"]
        )
        current_start: pd.Timestamp | None = None
        last_question_time: pd.Timestamp | None = None
        for _, event in group.iterrows():
            event_time = event["event_time"]
            last_question_time = event_time
            if event["event"] == "present" and current_start is None:
                current_start = event_time
            elif event["event"] == "unpresent" and current_start is not None:
                rows.append({
                    "question_id": question_id,
                    "interval_start": current_start,
                    "interval_end": event_time,
                    "duration_seconds": max((event_time - current_start).total_seconds(), 0),
                    "timing_file": timing_file,
                    "interval_closed": True,
                    "interval_close_reason": "unpresent",
                })
                current_start = None

        # Match the SMART 1 rule: if a file stops without ``unpresent``, only
        # count observable activity time inside that file.  Never bridge the
        # gap to a later reopened session.
        if (
            current_start is not None
            and last_question_time is not None
            and last_question_time > current_start
        ):
            rows.append({
                "question_id": question_id,
                "interval_start": current_start,
                "interval_end": last_question_time,
                "duration_seconds": max(
                    (last_question_time - current_start).total_seconds(), 0
                ),
                "timing_file": timing_file,
                "interval_closed": False,
                "interval_close_reason": "last_observed_question_event",
            })

    result = pd.DataFrame(rows)
    if result.empty:
        return result
    # Duplicate/collision files can repeat the same event history.  Count an
    # observed display interval once even if it appears in several files.
    return (
        result.sort_values(["question_id", "interval_start", "interval_end", "timing_file"])
        .drop_duplicates(["question_id", "interval_start", "interval_end"])
        .reset_index(drop=True)
    )


def _aggregate_items(intervals: pd.DataFrame, instance_id: str) -> pd.DataFrame:
    if intervals.empty:
        return pd.DataFrame(columns=[
            "instance_id", "question_id", "displayed_seconds", "display_interval_count",
            "closed_interval_count", "censored_interval_count", "timing_files_contributing",
            "first_present_time", "last_display_end_time",
        ])
    result = (
        intervals.groupby("question_id", as_index=False)
        .agg(
            displayed_seconds=("duration_seconds", "sum"),
            display_interval_count=("duration_seconds", "size"),
            closed_interval_count=("interval_closed", "sum"),
            censored_interval_count=("interval_closed", lambda values: int((~values).sum())),
            timing_files_contributing=("timing_file", lambda values: "|".join(sorted(set(values)))),
            first_present_time=("interval_start", "min"),
            last_display_end_time=("interval_end", "max"),
        )
    )
    result.insert(0, "instance_id", instance_id)
    return result


@dataclass
class ReconstructionResult:
    instances: pd.DataFrame
    items: pd.DataFrame
    timing_files: pd.DataFrame


def reconstruct_submission_timings(
    raw_data: Path,
    answer_instances: pd.DataFrame,
    answer_items: pd.DataFrame | None = None,
    lookback_hours: float = 12,
    submit_tolerance_seconds: float = 300,
) -> ReconstructionResult:
    """Reconstruct timing bundles and aggregate displayed time per item."""
    events, file_audit = read_timing_events(raw_data)
    if events.empty:
        empty = answer_instances[["instance_id", "beiwe_id", "survey_id"]].copy()
        empty["timing_match_status"] = "no_timing_events"
        return ReconstructionResult(empty, pd.DataFrame(), file_audit)

    matched = match_answer_submit_anchors(
        answer_instances, events, tolerance_seconds=submit_tolerance_seconds
    )
    instance_rows: list[dict[str, Any]] = []
    item_frames: list[pd.DataFrame] = []
    used_files: dict[str, set[str]] = {}

    for (beiwe_id, survey_id), group in matched.groupby(["beiwe_id", "survey_id"]):
        previous_submit = pd.NaT
        for _, answer in group.sort_values("answer_submit_time").iterrows():
            row = answer.to_dict()
            submit_time = answer["chosen_submit_time"]
            if pd.isna(submit_time):
                row.update({
                    "timing_match_status": "no_matching_submit_event",
                    "timing_window_start": pd.NaT,
                    "n_timing_files_used": 0,
                    "timing_files_used": "",
                    "timed_answered_questions": 0,
                    "timing_coverage": 0.0 if answer_items is not None else pd.NA,
                })
                instance_rows.append(row)
                continue

            window_start = submit_time - pd.Timedelta(hours=lookback_hours)
            if pd.notna(previous_submit) and previous_submit > window_start:
                window_start = previous_submit
            bundle = events[
                events["beiwe_id"].eq(beiwe_id)
                & events["survey_id"].eq(survey_id)
                & events["event_time"].gt(window_start)
                & events["event_time"].le(submit_time)
            ].copy()
            files_used = sorted(bundle["timing_filepath"].dropna().unique().tolist())
            for filepath in files_used:
                used_files.setdefault(filepath, set()).add(str(answer["instance_id"]))

            intervals = displayed_intervals(bundle)
            item_frame = _aggregate_items(intervals, str(answer["instance_id"]))
            if not item_frame.empty:
                item_frames.append(item_frame)

            expected_answered: set[str] = set()
            if answer_items is not None and not answer_items.empty:
                expected_answered = set(
                    answer_items.loc[
                        answer_items["instance_id"].eq(answer["instance_id"])
                        & answer_items["has_answer"].astype(bool),
                        "question_id",
                    ].astype(str)
                )
            timed_ids = set(
                item_frame.loc[item_frame["displayed_seconds"].gt(0), "question_id"].astype(str)
            ) if not item_frame.empty else set()
            timed_answered = len(expected_answered & timed_ids)
            coverage = (
                timed_answered / len(expected_answered) if expected_answered else pd.NA
            )
            row.update({
                "timing_match_status": "matched_reconstructed_bundle",
                "timing_window_start": window_start,
                "n_timing_files_used": len(files_used),
                "timing_files_used": "|".join(files_used),
                "display_intervals": int(len(intervals)),
                "timed_questions": int(len(timed_ids)),
                "answered_questions_for_coverage": int(len(expected_answered)),
                "timed_answered_questions": int(timed_answered),
                "timing_coverage": coverage,
            })
            instance_rows.append(row)
            previous_submit = submit_time

    instances = pd.DataFrame(instance_rows)
    items = pd.concat(item_frames, ignore_index=True) if item_frames else pd.DataFrame()
    if not file_audit.empty:
        file_audit = file_audit.copy()
        file_audit["used_in_reconstruction"] = file_audit["timing_filepath"].isin(used_files)
        file_audit["assigned_instance_ids"] = file_audit["timing_filepath"].map(
            lambda path: "|".join(sorted(used_files.get(path, set())))
        )
        file_audit["timing_file_status"] = "unmatched_timing_file"
        file_audit.loc[file_audit["used_in_reconstruction"], "timing_file_status"] = "used_in_submitted_instance"
        file_audit.loc[
            ~file_audit["used_in_reconstruction"] & ~file_audit["has_submitted_event"],
            "timing_file_status",
        ] = "unmatched_without_submit_event"
        file_audit.loc[
            ~file_audit["used_in_reconstruction"] & file_audit["has_submitted_event"],
            "timing_file_status",
        ] = "submitted_event_without_matched_answer"

    return ReconstructionResult(instances, items, file_audit)
