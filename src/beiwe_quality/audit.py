"""Case-level audit tables for lower-tail timing screens.

These tables deliberately preserve the distinction between an unusual timing
observation and an inference about data quality.  They are designed for the
next human review step, not automatic exclusion.
"""

from __future__ import annotations

import pandas as pd


def build_case_audit(
    panel: pd.DataFrame,
    model_items: pd.DataFrame,
    probabilities: pd.DataFrame,
    tail_threshold: float,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return instance, participant, and item-evidence audit tables.

    ``probabilities`` has one row per timed instance. Extra contextual fields
    (platform, timestamp, raw file names, and form version) are pulled from the
    canonical item panel when available.
    """
    instance_cols = ["instance_id", "participant_id"]
    context_candidates = [
        "instance_time", "submit_time", "platform", "answers_file",
        "timing_file", "form_label", "form_version_index",
    ]
    context_cols = [name for name in context_candidates if name in panel.columns]
    context = panel[instance_cols + context_cols].drop_duplicates("instance_id")
    durations = panel.groupby("instance_id", as_index=False).agg(
        median_item_duration_seconds=("duration_seconds", "median"),
        minimum_item_duration_seconds=("duration_seconds", "min"),
        maximum_item_duration_seconds=("duration_seconds", "max"),
    )
    instances = probabilities.merge(context, on=instance_cols, how="left", validate="one_to_one")
    instances = instances.merge(durations, on="instance_id", how="left", validate="one_to_one")
    instances["lower_tail_flag"] = instances["cdf_probability_this_fast_or_faster"].le(tail_threshold)
    instances = instances.sort_values(
        ["lower_tail_flag", "cdf_probability_this_fast_or_faster", "participant_id"],
        ascending=[False, True, True],
    )

    participant_totals = probabilities.groupby("participant_id", as_index=False).agg(
        timed_instances=("instance_id", "size"),
        minimum_cdf_probability=("cdf_probability_this_fast_or_faster", "min"),
    )
    flagged = instances.loc[instances["lower_tail_flag"]].copy()
    participant_flags = flagged.groupby("participant_id", as_index=False).agg(
        lower_tail_instances=("instance_id", "size"),
        lowest_tail_probability=("cdf_probability_this_fast_or_faster", "min"),
        flagged_instance_ids=("instance_id", lambda values: "|".join(values)),
    )
    participants = participant_totals.merge(participant_flags, on="participant_id", how="left")
    participants["lower_tail_instances"] = participants["lower_tail_instances"].fillna(0).astype(int)
    participants = participants.loc[participants["lower_tail_instances"].gt(0)].sort_values(
        ["lowest_tail_probability", "participant_id"]
    )

    item_columns = [
        name for name in [
            "instance_id", "participant_id", "instance_number", "question_id", "question_text",
            "duration_seconds", "log10_duration", "predicted_log10_duration", "item_residual",
        ] if name in model_items.columns
    ]
    evidence = model_items.loc[model_items["instance_id"].isin(set(flagged["instance_id"])), item_columns].copy()
    if "item_residual" in evidence.columns:
        evidence = evidence.sort_values(["instance_id", "item_residual"])
    return instances, participants, evidence
