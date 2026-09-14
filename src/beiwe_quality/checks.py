"""Reusable input and completeness checks for a canonical item-level table."""

from __future__ import annotations

import pandas as pd


CANONICAL_REQUIRED = ["instance_id", "participant_id", "question_id", "duration_seconds"]


def canonicalize(data: pd.DataFrame, columns: dict[str, str]) -> pd.DataFrame:
    missing = [source for source in columns.values() if source not in data.columns]
    if missing:
        raise ValueError(f"Input table is missing configured columns: {missing}")
    result = data.rename(columns={source: target for target, source in columns.items()}).copy()
    result["duration_seconds"] = pd.to_numeric(result["duration_seconds"], errors="coerce")
    for name in CANONICAL_REQUIRED:
        if name not in result.columns:
            raise ValueError(f"Canonical field {name!r} is required")
    return result


def instance_completeness(data: pd.DataFrame, requirements: dict | None = None) -> pd.DataFrame:
    """Return a transparent per-instance audit.

    Supports both a simple expected count and branch logic.  ``one_of_groups``
    is a list of question-id lists, each of which requires exactly one answered
    item.  It fits surveys such as ALSFRS-R's cutting-food branch.
    """
    requirements = requirements or {}
    required_items = set(map(str, requirements.get("required_question_ids", [])))
    one_of_groups = [set(map(str, group)) for group in requirements.get("one_of_groups", [])]
    expected_count = requirements.get("expected_answered_items")

    rows = []
    for instance_id, group in data.groupby("instance_id", sort=False):
        questions = set(group["question_id"].astype(str))
        positive = group.loc[group["duration_seconds"].gt(0) & group["duration_seconds"].notna()]
        positive_questions = set(positive["question_id"].astype(str))
        missing_required = sorted(required_items.difference(questions))
        branch_counts = [len(questions.intersection(branch)) for branch in one_of_groups]
        answer_complete = not missing_required and all(count == 1 for count in branch_counts)
        if expected_count is not None:
            answer_complete = answer_complete and len(questions) == int(expected_count)
        timing_complete = answer_complete and len(positive_questions) == len(questions)
        rows.append({
            "instance_id": instance_id,
            "participant_id": group["participant_id"].iloc[0],
            "n_answered_items": len(questions),
            "n_positive_timed_items": len(positive_questions),
            "missing_required_items": "|".join(missing_required),
            "branch_answer_counts": "|".join(map(str, branch_counts)),
            "answer_complete": answer_complete,
            "timing_complete": timing_complete,
        })
    return pd.DataFrame(rows)


def instance_completeness_from_audit(
    data: pd.DataFrame,
    source_audit: pd.DataFrame,
    columns: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Attach configuration-derived answer status and independently audit timing.

    The upstream survey parser is authoritative for expected display and
    requiredness.  This function only adds positive item-timing coverage and
    never turns an indeterminate answer instance into a complete one.
    """
    columns = columns or {}
    instance_column = columns.get("instance_id", "instance_id")
    status_column = columns.get("completion_status", "completion_status")
    required = {instance_column, status_column}
    missing = required.difference(source_audit.columns)
    if missing:
        raise ValueError(f"Completeness audit is missing columns: {sorted(missing)}")

    source = source_audit.rename(columns={instance_column: "instance_id", status_column: "completion_status"}).copy()
    source["instance_id"] = source["instance_id"].astype(str)
    source = source.drop_duplicates("instance_id", keep="last")
    rows = []
    for instance_id, group in data.groupby("instance_id", sort=False):
        instance_id = str(instance_id)
        match = source.loc[source["instance_id"].eq(instance_id)]
        status = match["completion_status"].iloc[0] if not match.empty else "audit_not_matched"
        questions = set(group["question_id"].astype(str))
        positive = group.loc[group["duration_seconds"].gt(0) & group["duration_seconds"].notna()]
        positive_questions = set(positive["question_id"].astype(str))
        answer_complete = status == "complete"
        timing_complete = answer_complete and positive_questions == questions
        rows.append({
            "instance_id": instance_id,
            "participant_id": group["participant_id"].iloc[0],
            "n_answered_items": len(questions),
            "n_positive_timed_items": len(positive_questions),
            "completion_status": status,
            "answer_complete": answer_complete,
            "timing_complete": timing_complete,
        })
    return pd.DataFrame(rows)


def data_check_summary(data: pd.DataFrame, audit: pd.DataFrame) -> pd.DataFrame:
    rows = [
        ("raw_item_rows", len(data)),
        ("participants", data["participant_id"].nunique()),
        ("instances", audit["instance_id"].nunique()),
        ("answer_complete_instances", int(audit["answer_complete"].sum())),
        ("timing_complete_instances", int(audit["timing_complete"].sum())),
        ("nonpositive_or_missing_durations", int(data["duration_seconds"].isna().sum() + data["duration_seconds"].le(0).sum())),
    ]
    return pd.DataFrame(rows, columns=["metric", "value"])
