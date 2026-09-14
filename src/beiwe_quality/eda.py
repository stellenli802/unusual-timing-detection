"""Study-agnostic descriptive summaries."""

from __future__ import annotations

import pandas as pd


def survey_eda(data: pd.DataFrame, audit: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    question = data.groupby("question_id", as_index=False).agg(
        item_rows=("instance_id", "size"),
        participants=("participant_id", "nunique"),
        median_seconds=("duration_seconds", "median"),
        positive_timing_rate=("duration_seconds", lambda x: float(x.gt(0).mean())),
    )
    overview = pd.DataFrame([
        {"metric": "participants_with_any_item", "value": data["participant_id"].nunique()},
        {"metric": "instances_with_any_item", "value": data["instance_id"].nunique()},
        {"metric": "unique_questions", "value": data["question_id"].nunique()},
        {"metric": "answer_complete_instances", "value": int(audit["answer_complete"].sum())},
        {"metric": "timing_complete_instances", "value": int(audit["timing_complete"].sum())},
    ])
    return overview, question
