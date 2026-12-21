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


ANDROID_SUBMIT_ID = "user hit submit"
ANDROID_START_ID = "survey first rendered and displayed to user"
SYSTEM_QUESTION_IDS = {"", ANDROID_SUBMIT_ID, ANDROID_START_ID}
NONANSWER_SENTINELS = {"", "NOT_PRESENTED", "NO_ANSWER_SELECTED", "NAN", "NA", "N/A"}


def parse_beiwe_filename_timestamp(path_or_name: str | Path) -> pd.Timestamp | None:
    """Parse a Beiwe filename as an offset-aware timestamp.

    Beiwe filenames use an ISO-like UTC offset with underscores, for example
    ``2019-10-05 12_00_00+00_00.csv``.  A final ``_2`` denotes an export-name
    collision, not a timezone component.
    """
    stem = Path(path_or_name).stem
    stem = re.sub(r"([+-]\d{2}_\d{2})_\d+$", r"\1", stem)
    parsed = pd.to_datetime(stem.replace("_", ":"), utc=True, errors="coerce")
    return None if pd.isna(parsed) else parsed


def _normalized_columns(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.copy()
    frame.columns = [
        str(column).strip().lower().replace(" ", "_") for column in frame.columns
    ]
    return frame


def read_timing_events(
    raw_data: Path, survey_ids: set[str] | None = None
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read timing files and return normalized events plus a file-level audit.

    The directory survey ID is authoritative for file discovery.  When an
    embedded ``survey_id`` column is present, rows for other surveys are removed
    before submit markers or item intervals are counted.
    """
    event_frames: list[pd.DataFrame] = []
    file_rows: list[dict[str, Any]] = []
    paths = raw_data.glob("*/survey_timings/*/*.csv")
    for path in sorted(paths):
        relative = path.relative_to(raw_data).parts
        participant_id, survey_id = relative[0], relative[2]
        if survey_ids is not None and survey_id not in survey_ids:
            continue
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

        raw_row_count = len(frame)
        has_event_column = "event" in frame.columns
        platform = "iOS" if has_event_column else "Android"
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
        embedded_survey_rows_removed = 0
        if "survey_id" in frame:
            # A timing export should contain one survey, but filter defensively.
            keep = frame["survey_id"].astype(str).str.strip().isin(["", survey_id])
            embedded_survey_rows_removed = int((~keep).sum())
            frame = frame[keep].copy()

        for key, value in base.items():
            frame[key] = value
        frame["platform"] = platform
        frame["source_row"] = range(len(frame))
        event_frames.append(frame[[
            "beiwe_id", "survey_id", "timing_file", "timing_filepath",
            "timing_file_timestamp", "source_row", "event_time", "question_id",
            "question_text", "question_type", "answer", "event",
            "platform",
        ]])
        is_submit = frame["event"].eq("submitted") | frame["question_id"].str.lower().eq(ANDROID_SUBMIT_ID)
        file_rows.append({
            **base,
            "timing_parse_status": "parsed",
            "timing_parse_error": None,
            "timing_rows": int(len(frame)),
            "raw_timing_rows": int(raw_row_count),
            "embedded_survey_rows_removed": embedded_survey_rows_removed,
            "platform": platform,
            "has_present_event": bool(frame["event"].eq("present").any()),
            "has_submitted_event": bool(is_submit.any()),
            "submit_event_count": int(is_submit.sum()),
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
        | events["question_id"].str.lower().eq(ANDROID_SUBMIT_ID)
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
    """Match answers to unique submit events without resolving ambiguity silently."""
    answers = answer_instances.copy()
    answers["answer_submit_time"] = answers["submitted_at_utc"].map(_answer_timestamp)
    submits = _unique_submit_events(events)
    output: list[dict[str, Any]] = []

    for (beiwe_id, survey_id), group in answers.groupby(["beiwe_id", "survey_id"]):
        survey_submits = submits[
            submits["beiwe_id"].eq(beiwe_id) & submits["survey_id"].eq(survey_id)
        ].copy()
        group = group.sort_values("answer_submit_time").copy()
        candidate_map: dict[Any, pd.DataFrame] = {}
        submit_use_count: dict[pd.Timestamp, int] = {}
        for answer_index, answer in group.iterrows():
            answer_time = answer["answer_submit_time"]
            candidates = survey_submits.iloc[0:0].copy()
            if pd.notna(answer_time) and not survey_submits.empty:
                candidates = survey_submits.copy()
                candidates["difference_seconds"] = (
                    candidates["event_time"] - answer_time
                ).abs().dt.total_seconds()
                candidates = candidates.loc[candidates["difference_seconds"].le(tolerance_seconds)]
            candidate_map[answer_index] = candidates
            for submit_time in candidates["event_time"]:
                submit_use_count[submit_time] = submit_use_count.get(submit_time, 0) + 1

        for answer_index, answer in group.iterrows():
            candidates = candidate_map[answer_index]
            chosen = None
            if len(candidates) == 1:
                candidate = candidates.iloc[0]
                if submit_use_count.get(candidate["event_time"], 0) == 1:
                    chosen = candidate
            if chosen is not None:
                status = "matched_submit_event"
            elif len(candidates) == 0:
                status = "no_matching_submit_event"
            elif len(candidates) > 1:
                status = "ambiguous_answer_multiple_submit_events"
            else:
                status = "ambiguous_submit_multiple_answers"

            row = answer.to_dict()
            row["submit_candidate_count"] = int(len(candidates))
            row["chosen_submit_time"] = chosen["event_time"] if chosen is not None else pd.NaT
            row["submit_time_difference_seconds"] = (
                float(chosen["difference_seconds"]) if chosen is not None else pd.NA
            )
            row["submit_anchor_status"] = status
            output.append(row)

    return pd.DataFrame(output)


def displayed_intervals(events: pd.DataFrame) -> pd.DataFrame:
    """Return deduplicated iOS displayed intervals from one reconstructed bundle.

    Pairing follows event time across source-file boundaries because Beiwe
    rotates timing files on the clock hour.  A repeated ``present`` starts a
    new session and closes the prior censored interval at its last observed
    event, so an app-closed gap is not counted.  Collision exports are
    deduplicated before interval reconstruction.
    """
    rows: list[dict[str, Any]] = []
    if events.empty:
        return pd.DataFrame(columns=[
            "question_id", "question_text", "interval_start", "interval_end", "duration_seconds",
            "timing_file", "interval_closed", "interval_close_reason",
        ])

    question_events = events[
        events["platform"].eq("iOS")
        & events["question_id"].notna()
        & ~events["question_id"].str.lower().isin(SYSTEM_QUESTION_IDS)
    ].copy()
    question_events = question_events.drop_duplicates([
        "beiwe_id", "survey_id", "event_time", "question_id", "event", "answer",
    ])
    for question_id, group in question_events.groupby("question_id", sort=False):
        group = group.dropna(subset=["event_time"]).sort_values(
            ["event_time", "timing_file", "source_row"]
        )
        current_start: pd.Timestamp | None = None
        current_start_file: str | None = None
        last_question_time: pd.Timestamp | None = None
        last_question_file: str | None = None
        for _, event in group.iterrows():
            event_time = event["event_time"]
            timing_file = str(event["timing_file"])
            if event["event"] == "present":
                if (
                    current_start is not None
                    and last_question_time is not None
                    and last_question_time > current_start
                ):
                    rows.append({
                        "question_id": question_id,
                        "question_text": str(event.get("question_text", "")),
                        "interval_start": current_start,
                        "interval_end": last_question_time,
                        "duration_seconds": max(
                            (last_question_time - current_start).total_seconds(), 0
                        ),
                        "timing_file": "|".join(sorted({
                            str(current_start_file), str(last_question_file)
                        })),
                        "interval_closed": False,
                        "interval_close_reason": "repeated_present",
                    })
                current_start = event_time
                current_start_file = timing_file
                last_question_time = event_time
                last_question_file = timing_file
            elif event["event"] == "unpresent" and current_start is not None:
                rows.append({
                    "question_id": question_id,
                    "question_text": str(event.get("question_text", "")),
                    "interval_start": current_start,
                    "interval_end": event_time,
                    "duration_seconds": max((event_time - current_start).total_seconds(), 0),
                    "timing_file": "|".join(sorted({
                        str(current_start_file), timing_file
                    })),
                    "interval_closed": True,
                    "interval_close_reason": "unpresent",
                })
                current_start = None
                current_start_file = None
                last_question_time = None
                last_question_file = None
            elif current_start is not None:
                last_question_time = event_time
                last_question_file = timing_file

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
                "question_text": str(group.iloc[-1].get("question_text", "")),
                "interval_start": current_start,
                "interval_end": last_question_time,
                "duration_seconds": max(
                    (last_question_time - current_start).total_seconds(), 0
                ),
                "timing_file": "|".join(sorted({
                    str(current_start_file), str(last_question_file)
                })),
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


def android_selection_intervals(events: pd.DataFrame) -> pd.DataFrame:
    """Convert Android selection timestamps into active within-session intervals.

    Each item selection is timed from the preceding render/selection in the
    same active session.  The session may cross hourly timing-file boundaries.
    A new render resets the clock, so an app-closed gap is not assigned to an
    item.  Collision exports are deduplicated before reconstruction.
    """
    rows: list[dict[str, Any]] = []
    android = events.loc[events["platform"].eq("Android")].copy()
    android = android.drop_duplicates([
        "beiwe_id", "survey_id", "event_time", "question_id", "event", "answer",
    ])
    for _, group in android.groupby(["beiwe_id", "survey_id"], sort=False):
        group = group.dropna(subset=["event_time"]).sort_values(
            ["event_time", "timing_file", "source_row"]
        )
        previous_time: pd.Timestamp | None = None
        previous_file: str | None = None
        session_started = False
        for _, event in group.iterrows():
            question_id = str(event["question_id"]).strip()
            normalized_id = question_id.lower()
            timing_file = str(event["timing_file"])
            if normalized_id == ANDROID_START_ID:
                previous_time = event["event_time"]
                previous_file = timing_file
                session_started = True
                continue
            if normalized_id == ANDROID_SUBMIT_ID:
                previous_time = None
                previous_file = None
                session_started = False
                continue
            answer = str(event.get("answer", "")).strip()
            if (
                not session_started
                or previous_time is None
                or not question_id
                or "info" in str(event.get("question_type", "")).lower()
                or answer.upper() in NONANSWER_SENTINELS
            ):
                continue
            seconds = (event["event_time"] - previous_time).total_seconds()
            if seconds > 0:
                rows.append({
                    "question_id": question_id,
                    "question_text": str(event.get("question_text", "")),
                    "interval_start": previous_time,
                    "interval_end": event["event_time"],
                    "duration_seconds": float(seconds),
                    "timing_file": "|".join(sorted({
                        str(previous_file), timing_file
                    })),
                    "interval_closed": True,
                    "interval_close_reason": "android_answer_selection",
                })
            previous_time = event["event_time"]
            previous_file = timing_file
    result = pd.DataFrame(rows)
    if result.empty:
        return result
    return (
        result.sort_values(["question_id", "interval_start", "interval_end", "timing_file"])
        .drop_duplicates(["question_id", "interval_start", "interval_end"])
        .reset_index(drop=True)
    )


def active_intervals(events: pd.DataFrame) -> pd.DataFrame:
    frames = [frame for frame in (displayed_intervals(events), android_selection_intervals(events)) if not frame.empty]
    if not frames:
        return pd.DataFrame(columns=[
            "question_id", "question_text", "interval_start", "interval_end",
            "duration_seconds", "timing_file", "interval_closed", "interval_close_reason",
        ])
    return pd.concat(frames, ignore_index=True)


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
            question_text=("question_text", lambda values: next((str(value) for value in values if str(value)), "")),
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
    survey_ids = set(answer_instances["survey_id"].astype(str))
    events, file_audit = read_timing_events(raw_data, survey_ids=survey_ids)
    if events.empty:
        empty = answer_instances[["instance_id", "beiwe_id", "survey_id"]].copy()
        empty["timing_match_status"] = "no_timing_events"
        return ReconstructionResult(empty, pd.DataFrame(), file_audit)

    matched = match_answer_submit_anchors(
        answer_instances, events, tolerance_seconds=submit_tolerance_seconds
    )
    unique_submits = _unique_submit_events(events)
    instance_rows: list[dict[str, Any]] = []
    item_frames: list[pd.DataFrame] = []
    used_files: dict[str, set[str]] = {}

    for (beiwe_id, survey_id), group in matched.groupby(["beiwe_id", "survey_id"]):
        for _, answer in group.sort_values("answer_submit_time").iterrows():
            row = answer.to_dict()
            submit_time = answer["chosen_submit_time"]
            if pd.isna(submit_time):
                row.update({
                    "timing_match_status": answer["submit_anchor_status"],
                    "timing_window_start": pd.NaT,
                    "n_timing_files_used": 0,
                    "timing_files_used": "",
                    "timed_answered_questions": 0,
                    "timing_coverage": 0.0 if answer_items is not None else pd.NA,
                })
                instance_rows.append(row)
                continue

            window_start = submit_time - pd.Timedelta(hours=lookback_hours)
            prior_submits = unique_submits.loc[
                unique_submits["beiwe_id"].eq(beiwe_id)
                & unique_submits["survey_id"].eq(survey_id)
                & unique_submits["event_time"].lt(submit_time),
                "event_time",
            ]
            if not prior_submits.empty and prior_submits.max() > window_start:
                window_start = prior_submits.max()
            bundle = events[
                events["beiwe_id"].eq(beiwe_id)
                & events["survey_id"].eq(survey_id)
                & events["event_time"].gt(window_start)
                & events["event_time"].le(submit_time)
            ].copy()
            files_used = sorted(bundle["timing_filepath"].dropna().unique().tolist())
            for filepath in files_used:
                used_files.setdefault(filepath, set()).add(str(answer["instance_id"]))

            intervals = active_intervals(bundle)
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
                "platform": "|".join(sorted(set(bundle["platform"].dropna().astype(str)))),
            })
            instance_rows.append(row)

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
