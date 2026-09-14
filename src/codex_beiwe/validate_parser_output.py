#!/usr/bin/env python3
"""Validate a processed study's parser outputs against configuration and raw markers."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from process_survey_eda import choose_rule, collect_candidates, make_instance_audit


INFO_TYPES = {"info_text", "info_text_box"}


def split_ids(value: object) -> set[str]:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return set()
    return {item for item in str(value).split("|") if item}


def map_survey_names(settings: dict, rules: pd.DataFrame) -> dict[str, str]:
    forms = []
    for survey in settings.get("surveys", []):
        ids = {
            str(question["question_id"])
            for question in survey.get("content", [])
            if question.get("question_id") and question.get("question_type") not in INFO_TYPES
        }
        if ids:
            forms.append((survey.get("name") or "(unnamed)", ids))

    result = {}
    answerable = rules.loc[rules["is_answerable"].fillna(False).astype(bool)]
    for survey_id, group in answerable.groupby("survey_id"):
        ids = set(group["question_id"].dropna().astype(str))
        if not forms:
            result[str(survey_id)] = "(unmatched)"
            continue
        name, _ = max(forms, key=lambda form: len(ids & form[1]) / max(len(ids | form[1]), 1))
        result[str(survey_id)] = name
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study-dir", type=Path, required=True)
    args = parser.parse_args()

    study_dir = args.study_dir
    output = study_dir / "processing_output"
    settings = json.loads((study_dir / "config" / "study_settings.json").read_text(encoding="utf-8"))
    history = json.loads((study_dir / "config" / "survey_edits_history.json").read_text(encoding="utf-8"))
    rules = pd.read_csv(output / "survey_configuration_rules.csv")
    audit = pd.read_csv(output / "instance_completeness_audit.csv")
    items = pd.read_csv(output / "raw_answer_item_panel.csv", keep_default_na=False)
    inventory = pd.read_csv(output / "survey_inventory.csv")
    names = map_survey_names(settings, rules)

    rule_answerable = rules.loc[rules["is_answerable"].fillna(False).astype(bool)].copy()
    rule_answerable["survey_name"] = rule_answerable["survey_id"].astype(str).map(names)
    audit["survey_name"] = audit["survey_id"].astype(str).map(names)

    # Verify that the parser translated explicit booleans into the expected
    # required/optional state without silently altering missing values.
    raw_required = rule_answerable["required_raw"].astype(str).str.lower()
    expected_state = pd.Series("unknown", index=rule_answerable.index)
    expected_state.loc[raw_required.eq("true")] = "required"
    expected_state.loc[raw_required.eq("false")] = "optional"
    requirement_translation_errors = int((expected_state != rule_answerable["required_state"]).sum())

    # Recalculate the status criteria independently from the parser's flat
    # audit columns. This catches accidental status/column disagreement.
    missing_required = audit["missing_required_question_ids"].fillna("").astype(str).ne("")
    unknown_required = audit["unknown_required_question_ids"].fillna("").astype(str).ne("")
    branch_conflict = audit["answered_hidden_question_ids"].fillna("").astype(str).ne("")
    config_conflict = audit["unexpected_answered_question_ids"].fillna("").astype(str).ne("")
    independently_complete = (
        audit["display_logic_resolved"].fillna(False).astype(bool)
        & ~unknown_required
        & ~missing_required
        & ~branch_conflict
        & ~config_conflict
    )
    parser_complete = audit["completion_status"].eq("complete")
    status_consistency_errors = int((independently_complete != parser_complete).sum())

    # Raw NOT_PRESENTED is direct evidence that an item was hidden. Absence of
    # a row is not treated as hidden because optional unanswered items may be
    # omitted from a raw answer file.
    item_answers = items["answer"].fillna("").astype(str).str.strip().str.upper()
    items["raw_not_presented"] = item_answers.eq("NOT_PRESENTED")
    items["raw_presented_or_answered"] = ~items["raw_not_presented"]
    audit_lookup = audit.set_index("instance_id")
    display_contradictions = 0
    hidden_contradictions = 0
    marker_opportunities = 0
    for instance_id, group in items.groupby("instance_id"):
        if instance_id not in audit_lookup.index:
            continue
        row = audit_lookup.loc[instance_id]
        expected_displayed = split_ids(row["expected_displayed_question_ids"])
        expected_hidden = set(rule_answerable.loc[
            rule_answerable["survey_id"].astype(str).eq(str(row["survey_id"])), "question_id"
        ].astype(str)).difference(expected_displayed)
        raw_hidden = set(group.loc[group["raw_not_presented"], "question_id"].astype(str))
        raw_presented = set(group.loc[group["raw_presented_or_answered"], "question_id"].astype(str))
        marker_opportunities += len(raw_hidden)
        display_contradictions += len(expected_displayed & raw_hidden)
        hidden_contradictions += len(expected_hidden & raw_presented)

    # Mutation testing supplies negative controls when the exported answer data
    # contain only complete submitted responses. Delete one required item at a
    # time and verify it becomes incomplete; delete optional items and verify
    # the response remains complete.
    candidates = collect_candidates(settings, history)
    required_deletion_errors = 0
    required_deletion_tests = 0
    optional_deletion_errors = 0
    optional_deletion_tests = 0
    for survey_id, survey_rules in rule_answerable.groupby("survey_id"):
        survey_id = str(survey_id)
        all_ids = set(survey_rules["question_id"].dropna().astype(str))
        rule = choose_rule(survey_id, all_ids, candidates)
        if rule is None or survey_rules["is_conditional"].fillna(False).astype(bool).any():
            continue
        for state, expected_status in [("required", "incomplete"), ("optional", "complete")]:
            for removed_id in survey_rules.loc[survey_rules["required_state"].eq(state), "question_id"].astype(str):
                observed = all_ids.difference({removed_id})
                synthetic = pd.DataFrame([{
                    "survey_id": survey_id,
                    "beiwe_id": "synthetic",
                    "instance_id": f"synthetic:{survey_id}:{removed_id}",
                    "answer_file": "synthetic",
                    "submitted_at_utc": None,
                    "observed_answered_questions": len(observed),
                    "observed_question_ids": "|".join(sorted(observed)),
                    "answer_map": {question_id: 0 for question_id in observed},
                }])
                status = make_instance_audit(synthetic, {survey_id: rule}).iloc[0]["completion_status"]
                if state == "required":
                    required_deletion_tests += 1
                    required_deletion_errors += int(status != expected_status)
                else:
                    optional_deletion_tests += 1
                    optional_deletion_errors += int(status != expected_status)

    survey_rows = []
    naive_rows = []
    for survey_id, group in audit.groupby("survey_id"):
        survey_id = str(survey_id)
        survey_rules = rule_answerable.loc[rule_answerable["survey_id"].astype(str).eq(survey_id)]
        configured_count = int(len(survey_rules))
        required_count = int(survey_rules["required_state"].eq("required").sum())
        optional_count = int(survey_rules["required_state"].eq("optional").sum())
        unknown_count = int(survey_rules["required_state"].eq("unknown").sum())
        naive_complete = group["observed_answered_questions"].eq(configured_count)
        parser_complete_group = group["completion_status"].eq("complete")
        naive_false_incomplete = int((~naive_complete & parser_complete_group).sum())
        naive_false_complete = int((naive_complete & ~parser_complete_group).sum())
        timing_row = inventory.loc[inventory["survey_id"].astype(str).eq(survey_id)]
        timing_files = int(timing_row["timing_files"].fillna(0).iloc[0]) if not timing_row.empty and "timing_files" in timing_row else 0
        survey_rows.append({
            "survey_id": survey_id,
            "survey_name": names.get(survey_id, "(unmatched)"),
            "configured_response_questions": configured_count,
            "required_questions": required_count,
            "optional_questions": optional_count,
            "unknown_requiredness_questions": unknown_count,
            "conditional_questions": int(survey_rules["is_conditional"].fillna(False).astype(bool).sum()),
            "participants": int(group["beiwe_id"].nunique()),
            "instances": int(len(group)),
            "complete_instances": int(parser_complete_group.sum()),
            "incomplete_instances": int(group["completion_status"].eq("incomplete").sum()),
            "indeterminate_instances": int(group["completion_status"].str.startswith(("indeterminate", "unresolved"), na=False).sum()),
            "minimum_answered_questions": int(group["observed_answered_questions"].min()),
            "median_answered_questions": float(group["observed_answered_questions"].median()),
            "maximum_answered_questions": int(group["observed_answered_questions"].max()),
            "timing_files": timing_files,
            "timing_files_per_answer_instance": timing_files / len(group) if len(group) else None,
        })
        naive_rows.append({
            "survey_id": survey_id,
            "survey_name": names.get(survey_id, "(unmatched)"),
            "instances": int(len(group)),
            "parser_complete": int(parser_complete_group.sum()),
            "naive_fixed_count_complete": int(naive_complete.sum()),
            "instances_parser_preserved_due_to_optional_items": naive_false_incomplete,
            "instances_naive_complete_but_parser_not_complete": naive_false_complete,
            "agreement": float((naive_complete == parser_complete_group).mean()),
        })

    survey_summary = pd.DataFrame(survey_rows).sort_values("survey_name")
    naive_comparison = pd.DataFrame(naive_rows).sort_values("survey_name")
    checks = pd.DataFrame([
        {"check": "explicit_required_flag_translation", "errors": requirement_translation_errors, "opportunities": int(len(rule_answerable))},
        {"check": "completion_status_internal_consistency", "errors": status_consistency_errors, "opportunities": int(len(audit))},
        {"check": "predicted_displayed_but_raw_NOT_PRESENTED", "errors": display_contradictions, "opportunities": marker_opportunities},
        {"check": "predicted_hidden_but_raw_presented", "errors": hidden_contradictions, "opportunities": marker_opportunities},
        {"check": "synthetic_required_item_deletion", "errors": required_deletion_errors, "opportunities": required_deletion_tests},
        {"check": "synthetic_optional_item_deletion", "errors": optional_deletion_errors, "opportunities": optional_deletion_tests},
    ])

    survey_summary.to_csv(output / "validation_survey_summary.csv", index=False)
    naive_comparison.to_csv(output / "validation_naive_comparison.csv", index=False)
    checks.to_csv(output / "validation_checks.csv", index=False)
    result = {
        "study": study_dir.name,
        "participants": int(audit["beiwe_id"].nunique()),
        "surveys": int(audit["survey_id"].nunique()),
        "instances": int(len(audit)),
        "resolved_instances": int(audit["completion_status"].isin(["complete", "incomplete"]).sum()),
        "resolution_coverage": float(audit["completion_status"].isin(["complete", "incomplete"]).mean()),
        "complete_instances": int(parser_complete.sum()),
        "required_flag_translation_errors": requirement_translation_errors,
        "status_consistency_errors": status_consistency_errors,
        "raw_NOT_PRESENTED_markers": marker_opportunities,
        "display_marker_contradictions": display_contradictions + hidden_contradictions,
        "synthetic_required_deletion_tests": required_deletion_tests,
        "synthetic_required_deletion_errors": required_deletion_errors,
        "synthetic_optional_deletion_tests": optional_deletion_tests,
        "synthetic_optional_deletion_errors": optional_deletion_errors,
        "naive_fixed_count_false_incomplete": int(naive_comparison["instances_parser_preserved_due_to_optional_items"].sum()),
        "limitations": [
            "Configuration-derived completeness validates deterministic implementation, not the platform meaning of required flags.",
            "This study has no conditional response-bearing questions, so it does not validate branching accuracy.",
            "Timing files are inventoried but have not yet been paired item-by-item to answer instances in this validation.",
        ],
    }
    (output / "parser_validation_summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
