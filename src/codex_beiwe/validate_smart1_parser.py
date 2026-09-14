#!/usr/bin/env python3
"""Blind answer-completeness benchmark: generic parser versus SMART 1 review.

The SMART 1 manual workflow is treated as a fixed reference.  This script does
not add an ALSFRS-specific branch override; it tests what the configuration
parser can conclude from the historical JSON and raw answer files alone.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from process_survey_eda import build_rule_table, choose_rule, collect_candidates, make_instance_audit, raw_answer_instances


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-data", type=Path, required=True)
    parser.add_argument("--settings", type=Path, required=True)
    parser.add_argument("--history", type=Path, required=True)
    parser.add_argument("--manual-instances", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    output = args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    settings = json.loads(args.settings.read_text(encoding="utf-8"))
    history = json.loads(args.history.read_text(encoding="utf-8"))
    instances, items = raw_answer_instances(args.raw_data)
    if instances.empty:
        raise ValueError("No readable raw answer files")
    answered = items.loc[items["has_answer"]].copy()
    observed = answered.groupby("survey_id")["question_id"].agg(lambda values: set(values.astype(str))).to_dict()
    candidates = collect_candidates(settings, history)
    rules = {survey_id: choose_rule(survey_id, question_ids, candidates) for survey_id, question_ids in observed.items()}
    parser_audit = make_instance_audit(instances, rules)
    parser_audit.to_csv(output / "parser_instance_audit.csv", index=False)
    build_rule_table(rules).to_csv(output / "parser_configuration_rules.csv", index=False)

    manual = pd.read_csv(args.manual_instances)
    # The reference is answer completeness only.  It intentionally excludes the
    # timing submit-marker criterion used to create `complete_valid`.
    manual["reference_answer_complete"] = (
        manual["all_nonbranch_required_answered"].fillna(False)
        & manual["branch_exactly_one_effectively_answered"].fillna(False)
    )
    manual = manual.rename(columns={"beiwe_id": "beiwe_id", "answers_file": "answer_file"})
    compare = parser_audit.merge(
        manual[["beiwe_id", "answer_file", "completion_status", "completion_reason", "reference_answer_complete", "submitted_flag"]],
        on=["beiwe_id", "answer_file"], how="outer", indicator=True, suffixes=("_parser", "_manual"),
    )
    compare["parser_complete"] = compare["completion_status_parser"].isin(["complete", "complete_by_candidate_rule"])
    compare["reference_answer_complete"] = compare["reference_answer_complete"].fillna(False).astype(bool)
    compare["comparison"] = "unmatched"
    matched = compare["_merge"].eq("both")
    compare.loc[matched & compare["parser_complete"] & compare["reference_answer_complete"], "comparison"] = "true_positive"
    compare.loc[matched & ~compare["parser_complete"] & ~compare["reference_answer_complete"], "comparison"] = "true_negative"
    compare.loc[matched & compare["parser_complete"] & ~compare["reference_answer_complete"], "comparison"] = "false_positive"
    compare.loc[matched & ~compare["parser_complete"] & compare["reference_answer_complete"], "comparison"] = "false_negative"
    compare.to_csv(output / "instance_level_comparison.csv", index=False)
    mismatches = compare.loc[compare["comparison"].isin(["false_positive", "false_negative", "unmatched"])].copy()
    mismatches.to_csv(output / "parser_manual_disagreements.csv", index=False)

    confusion = compare.loc[matched].groupby(["reference_answer_complete", "parser_complete"], dropna=False).size().rename("instances").reset_index()
    confusion.to_csv(output / "completeness_confusion_matrix.csv", index=False)
    counts = compare.loc[matched, "comparison"].value_counts().to_dict()
    total = int(matched.sum())
    tp = int(counts.get("true_positive", 0))
    tn = int(counts.get("true_negative", 0))
    fp = int(counts.get("false_positive", 0))
    fn = int(counts.get("false_negative", 0))
    summary = {
        "evaluation": "Blind raw-answer/config parser versus pre-existing SMART 1 manual answer-completeness decisions",
        "parser_policy": "No ALSFRS-specific branch override; only structured configuration/history was used.",
        "manual_reference_policy": "All non-branch required answers plus exactly one effective branch answer; timing submission was not part of this benchmark target.",
        "raw_answer_instances": int(len(instances)),
        "manual_instances": int(len(manual)),
        "matched_instances": total,
        "comparison_counts": {key: int(value) for key, value in counts.items()},
        "confusion_matrix": {"true_positive": tp, "true_negative": tn, "false_positive": fp, "false_negative": fn},
        "agreement_rate": (tp + tn) / total if total else None,
        "sensitivity_for_manual_complete": tp / (tp + fn) if tp + fn else None,
        "specificity_for_manual_incomplete": tn / (tn + fp) if tn + fp else None,
        "positive_predictive_value": tp / (tp + fp) if tp + fp else None,
        "note": "Disagreements identify what must be added as a general inference rule or a transparent study-specific override; they are not silently corrected in this benchmark.",
    }
    (output / "validation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
