#!/usr/bin/env python3
"""Generate reusable Beiwe survey history, question rules, and human-readable summaries.

The generator deliberately separates:
1. structural display role (informational, unconditional, conditional);
2. platform requiredness (explicit true, explicit false, unspecified);
3. default analytic completeness (all displayed response questions need real answers).

Example
-------
python survey_config_report.py \
  --settings ../config/study_surveys_and_settings.json \
  --history ../config/study_surveys_history_data.json \
  --output-dir ../config
"""

from __future__ import annotations

import argparse
import html
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterable

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    HRFlowable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


SCHEMA_VERSION = "1.1"
INFO_QUESTION_TYPES = {"info_text_box", "info_text", "information", "informational_text"}
COMPARISON_OPERATORS = {"==", "!=", "<=", "<", ">=", ">"}
BOOLEAN_OPERATORS = {"and", "or", "not"}
DAY_NAMES = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]


def compact_json(value: Any) -> str:
    if value is None:
        return ""
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def is_nonempty_condition(value: Any) -> bool:
    return value not in (None, {}, [])


def is_informational(question: dict[str, Any]) -> bool:
    qtype = str(question.get("question_type", "")).strip().lower()
    return qtype in INFO_QUESTION_TYPES or "info" in qtype


def answer_options(question: dict[str, Any]) -> list[str]:
    options = []
    for answer in question.get("answers") or []:
        if isinstance(answer, dict):
            options.append(str(answer.get("text", "")))
        else:
            options.append(str(answer))
    return options


def platform_required_status(question: dict[str, Any]) -> str:
    if "required" not in question:
        return "unspecified"
    return "explicit_required" if question.get("required") is True else "explicit_optional"


def analytic_completeness_role(question: dict[str, Any], survey_type: str) -> str:
    if survey_type == "audio_survey":
        return "audio_prompt_not_scored_as_question"
    if is_informational(question):
        return "informational_not_answered"
    if is_nonempty_condition(question.get("display_if")):
        return "expected_if_condition_true"
    return "expected_every_displayed_instance"


def collect_condition_dependencies(expression: Any) -> list[str]:
    dependencies: list[str] = []

    def visit(value: Any) -> None:
        if isinstance(value, dict):
            for operator, operand in value.items():
                if operator in COMPARISON_OPERATORS and isinstance(operand, (list, tuple)) and operand:
                    if isinstance(operand[0], str):
                        dependencies.append(operand[0])
                else:
                    visit(operand)
        elif isinstance(value, (list, tuple)):
            for item in value:
                visit(item)

    visit(expression)
    return list(dict.fromkeys(dependencies))


def render_display_if(
    expression: Any,
    id_to_order: dict[str, int],
    id_to_answers: dict[str, list[str]],
) -> str:
    if isinstance(expression, dict) and len(expression) == 1:
        operator, operand = next(iter(expression.items()))
        if operator in COMPARISON_OPERATORS and isinstance(operand, (list, tuple)) and len(operand) >= 2:
            source_id, expected = operand[0], operand[1]
            source_label = f"Q{id_to_order[source_id]}" if source_id in id_to_order else str(source_id)
            options = id_to_answers.get(str(source_id), [])
            if isinstance(expected, int):
                expected_label = options[expected] if 0 <= expected < len(options) else f"answer_index_{expected}"
            else:
                expected_label = str(expected)
            return f"{source_label} {operator} {expected_label}"
        if operator in {"and", "or"} and isinstance(operand, (list, tuple)):
            joiner = " AND " if operator == "and" else " OR "
            return "(" + joiner.join(render_display_if(item, id_to_order, id_to_answers) for item in operand) + ")"
        if operator == "not":
            return f"NOT ({render_display_if(operand, id_to_order, id_to_answers)})"
    if isinstance(expression, (list, tuple)):
        return ", ".join(render_display_if(item, id_to_order, id_to_answers) for item in expression)
    return str(expression)


def validate_display_if(
    expression: Any,
    id_to_question: dict[str, dict[str, Any]],
) -> tuple[str, list[str]]:
    issues: list[str] = []

    def visit(value: Any) -> None:
        if isinstance(value, dict):
            for operator, operand in value.items():
                if operator in COMPARISON_OPERATORS:
                    if not isinstance(operand, (list, tuple)) or len(operand) < 2:
                        issues.append(f"malformed_{operator}_expression")
                        continue
                    source_id, expected = operand[0], operand[1]
                    if source_id not in id_to_question:
                        issues.append(f"missing_dependency:{source_id}")
                        continue
                    options = answer_options(id_to_question[source_id])
                    if isinstance(expected, int) and options and not (0 <= expected < len(options)):
                        issues.append(
                            f"answer_index_out_of_range:{source_id}:{expected}:n_options={len(options)}"
                        )
                elif operator in {"and", "or"}:
                    if not isinstance(operand, (list, tuple)):
                        issues.append(f"malformed_{operator}_expression")
                    else:
                        for item in operand:
                            visit(item)
                elif operator == "not":
                    visit(operand)
                else:
                    issues.append(f"unsupported_operator:{operator}")
        elif isinstance(value, (list, tuple)):
            for item in value:
                visit(item)
        else:
            issues.append(f"malformed_expression_type:{type(value).__name__}")

    if is_nonempty_condition(expression):
        visit(expression)
    return ("valid" if not issues else "invalid"), list(dict.fromkeys(issues))


def seconds_to_time(seconds: int | float) -> str:
    dt = datetime(2000, 1, 1) + timedelta(seconds=float(seconds))
    try:
        return dt.strftime("%-I:%M %p")
    except ValueError:
        return dt.strftime("%I:%M %p").lstrip("0")


def schedule_details(survey: dict[str, Any]) -> tuple[str, int]:
    labels: list[str] = []
    timings = survey.get("timings") or []
    items = timings.items() if isinstance(timings, dict) else enumerate(timings)
    for day_index, times in items:
        for seconds in times or []:
            labels.append(f"weekly {DAY_NAMES[int(day_index)]} {seconds_to_time(seconds)}")

    for timing in survey.get("absolute_timings") or []:
        if isinstance(timing, (list, tuple)) and len(timing) >= 4:
            year, month, day, seconds = timing[:4]
            labels.append(f"absolute {year:04d}-{month:02d}-{day:02d} {seconds_to_time(seconds)}")
        else:
            labels.append(f"absolute {timing}")

    for timing in survey.get("relative_timings") or []:
        if isinstance(timing, dict):
            anchor = timing.get("anchor") or timing.get("0")
            days = timing.get("days") if "days" in timing else timing.get("1")
            seconds = timing.get("seconds") if "seconds" in timing else timing.get("2")
        elif isinstance(timing, (list, tuple)) and len(timing) >= 3:
            anchor, days, seconds = timing[:3]
        else:
            continue
        labels.append(f"{days} days after {anchor} at {seconds_to_time(seconds)}")

    settings = survey.get("settings") or {}
    if settings.get("trigger_on_first_download"):
        labels.append("trigger on first download")
    if settings.get("always_available"):
        labels.append("always available")
    return ("; ".join(labels) if labels else "No explicit schedule"), len(labels)


def content_signature(content: Iterable[dict[str, Any]]) -> tuple[str, frozenset[str] | str]:
    content = list(content or [])
    question_ids = frozenset(
        str(item["question_id"]) for item in content if item.get("question_id") not in (None, "")
    )
    if question_ids:
        return "question_ids", question_ids
    prompts = " | ".join(
        str(item.get("prompt", item.get("question_text", ""))).strip()
        for item in content
        if str(item.get("prompt", item.get("question_text", ""))).strip()
    )
    return "prompt", prompts


def map_config_surveys_to_history(
    settings: dict[str, Any],
    history: dict[str, list[dict[str, Any]]],
) -> tuple[dict[int, dict[str, Any]], dict[str, str]]:
    signature_to_history_ids: defaultdict[tuple[str, Any], set[str]] = defaultdict(set)
    for survey_id, versions in history.items():
        for version in versions:
            signature = content_signature(version.get("survey_json") or [])
            if signature[1]:
                signature_to_history_ids[signature].add(survey_id)

    config_map: dict[int, dict[str, Any]] = {}
    history_name_map: dict[str, str] = {}
    for config_index, survey in enumerate(settings.get("surveys") or []):
        signature = content_signature(survey.get("content") or [])
        matches = sorted(signature_to_history_ids.get(signature, set()))
        if len(matches) == 1:
            status, survey_id = "exact_content_match", matches[0]
            history_name_map[survey_id] = str(survey.get("name") or f"Unnamed survey {config_index + 1}")
        elif len(matches) > 1:
            status, survey_id = "ambiguous_content_match", ""
        else:
            status, survey_id = "unmatched", ""
        config_map[config_index] = {
            "survey_id": survey_id,
            "mapping_status": status,
            "candidate_history_ids": matches,
        }
    return config_map, history_name_map


def current_question_rows(
    settings: dict[str, Any],
    config_map: dict[int, dict[str, Any]],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    question_rows: list[dict[str, Any]] = []
    survey_rows: list[dict[str, Any]] = []

    for config_index, survey in enumerate(settings.get("surveys") or []):
        name = str(survey.get("name") or f"Unnamed survey {config_index + 1}").strip()
        survey_type = str(survey.get("survey_type") or "")
        content = survey.get("content") or []
        id_to_question = {
            str(item["question_id"]): item for item in content if item.get("question_id") not in (None, "")
        }
        id_to_order = {
            str(item["question_id"]): order
            for order, item in enumerate(content, start=1)
            if item.get("question_id") not in (None, "")
        }
        id_to_answers = {question_id: answer_options(item) for question_id, item in id_to_question.items()}
        mapping = config_map[config_index]
        schedule, schedule_entry_count = schedule_details(survey)

        duplicate_ids = [
            question_id
            for question_id, count in Counter(
                str(item.get("question_id")) for item in content if item.get("question_id") not in (None, "")
            ).items()
            if count > 1
        ]

        for order, question in enumerate(content, start=1):
            question_id = str(question.get("question_id") or "")
            conditional = is_nonempty_condition(question.get("display_if"))
            condition_status, condition_issues = validate_display_if(
                question.get("display_if"), id_to_question
            )
            informational = is_informational(question)
            response_question = survey_type != "audio_survey" and not informational and bool(question_id)
            role = analytic_completeness_role(question, survey_type)
            question_rows.append(
                {
                    "schema_version": SCHEMA_VERSION,
                    "config_survey_order": config_index + 1,
                    "survey_name": name,
                    "survey_type": survey_type,
                    "survey_id": mapping["survey_id"],
                    "mapping_status": mapping["mapping_status"],
                    "question_order": order,
                    "question_id": question_id,
                    "question_text": str(question.get("question_text", question.get("prompt", ""))).strip(),
                    "question_type": str(
                        question.get(
                            "question_type",
                            "audio_prompt" if survey_type == "audio_survey" else "",
                        )
                    ),
                    "is_informational": informational,
                    "is_response_question": response_question,
                    "is_conditional": conditional,
                    "display_if_json": compact_json(question.get("display_if")),
                    "display_if_text": (
                        render_display_if(question.get("display_if"), id_to_order, id_to_answers)
                        if conditional
                        else ""
                    ),
                    "depends_on_question_ids": "|".join(
                        collect_condition_dependencies(question.get("display_if"))
                    ),
                    "condition_validation": (
                        condition_status if conditional else "not_conditional"
                    ),
                    "condition_issues": "|".join(condition_issues),
                    "required_field_present": "required" in question,
                    "required_config_value": (
                        question.get("required") if "required" in question else pd.NA
                    ),
                    "platform_required_status": platform_required_status(question),
                    "analytic_completeness_role": role,
                    "analytic_expected_answer": response_question,
                    "answer_options_json": compact_json(answer_options(question)),
                    "answer_option_count": len(answer_options(question)),
                    "text_field_type": str(question.get("text_field_type") or ""),
                }
            )

        survey_questions = [
            row for row in question_rows if row["config_survey_order"] == config_index + 1
        ]
        response_questions = [
            row for row in survey_questions if row["is_response_question"]
        ]
        schedule_text, _ = schedule_details(survey)
        survey_rows.append(
            {
                "schema_version": SCHEMA_VERSION,
                "config_survey_order": config_index + 1,
                "survey_name": name,
                "survey_type": survey_type,
                "survey_id": mapping["survey_id"],
                "mapping_status": mapping["mapping_status"],
                "candidate_history_ids": "|".join(mapping["candidate_history_ids"]),
                "configured_content_items": len(content),
                "response_question_count": sum(row["is_response_question"] for row in survey_questions),
                "informational_item_count": sum(row["is_informational"] for row in survey_questions),
                "unconditional_expected_count": sum(
                    row["analytic_completeness_role"] == "expected_every_displayed_instance"
                    for row in survey_questions
                ),
                "conditional_expected_count": sum(
                    row["analytic_completeness_role"] == "expected_if_condition_true"
                    for row in survey_questions
                ),
                "explicit_required_count": sum(
                    row["platform_required_status"] == "explicit_required"
                    for row in response_questions
                ),
                "explicit_optional_count": sum(
                    row["platform_required_status"] == "explicit_optional"
                    for row in response_questions
                ),
                "required_unspecified_count": sum(
                    row["platform_required_status"] == "unspecified"
                    for row in response_questions
                ),
                "invalid_condition_count": sum(
                    row["condition_validation"] == "invalid" for row in survey_questions
                ),
                "duplicate_question_id_count": len(duplicate_ids),
                "duplicate_question_ids": "|".join(duplicate_ids),
                "schedule_entry_count": schedule_entry_count,
                "schedule": schedule_text,
            }
        )

    return pd.DataFrame(question_rows), pd.DataFrame(survey_rows)


def history_outputs(
    history: dict[str, list[dict[str, Any]]],
    history_name_map: dict[str, str],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    change_rows: list[dict[str, Any]] = []
    snapshot_rows: list[dict[str, Any]] = []
    version_rows: list[dict[str, Any]] = []

    for survey_id, versions in history.items():
        survey_name = history_name_map.get(survey_id, "")
        versions = sorted(versions, key=lambda value: value.get("archive_start", ""))
        previous_map: dict[str, dict[str, Any]] | None = None

        for version_index, version in enumerate(versions, start=1):
            archive_start = version.get("archive_start", "")
            content = version.get("survey_json") or []
            current_map = {
                str(item.get("question_id", f"<no_question_id_{order}>")): item
                for order, item in enumerate(content, start=1)
            }
            id_to_question = {
                str(item["question_id"]): item
                for item in content
                if item.get("question_id") not in (None, "")
            }
            id_to_order = {
                str(item["question_id"]): order
                for order, item in enumerate(content, start=1)
                if item.get("question_id") not in (None, "")
            }
            id_to_answers = {qid: answer_options(item) for qid, item in id_to_question.items()}

            for order, question in enumerate(content, start=1):
                question_id = str(question.get("question_id") or "")
                conditional = is_nonempty_condition(question.get("display_if"))
                condition_status, condition_issues = validate_display_if(
                    question.get("display_if"), id_to_question
                )
                snapshot_rows.append(
                    {
                        "schema_version": SCHEMA_VERSION,
                        "survey_id": survey_id,
                        "survey_name": survey_name,
                        "version_index": version_index,
                        "archive_start": archive_start,
                        "question_order": order,
                        "question_id": question_id,
                        "question_text": str(
                            question.get("question_text", question.get("prompt", ""))
                        ).strip(),
                        "question_type": str(
                            question.get(
                                "question_type",
                                "audio_prompt" if "prompt" in question else "",
                            )
                        ),
                        "is_informational": is_informational(question),
                        "is_conditional": conditional,
                        "display_if_json": compact_json(question.get("display_if")),
                        "display_if_text": (
                            render_display_if(question.get("display_if"), id_to_order, id_to_answers)
                            if conditional
                            else ""
                        ),
                        "depends_on_question_ids": "|".join(
                            collect_condition_dependencies(question.get("display_if"))
                        ),
                        "condition_validation": condition_status if conditional else "not_conditional",
                        "condition_issues": "|".join(condition_issues),
                        "required_field_present": "required" in question,
                        "required_config_value": (
                            question.get("required") if "required" in question else pd.NA
                        ),
                        "platform_required_status": platform_required_status(question),
                        "answer_options_json": compact_json(answer_options(question)),
                    }
                )

            version_rows.append(
                {
                    "survey_id": survey_id,
                    "survey_name": survey_name,
                    "version_index": version_index,
                    "archive_start": archive_start,
                    "content_item_count": len(content),
                    "response_question_count": sum(
                        bool(item.get("question_id")) and not is_informational(item)
                        for item in content
                    ),
                    "conditional_question_count": sum(
                        is_nonempty_condition(item.get("display_if")) for item in content
                    ),
                    "explicit_required_count": sum(
                        bool(item.get("question_id"))
                        and not is_informational(item)
                        and item.get("required") is True
                        for item in content
                    ),
                    "explicit_optional_count": sum(
                        bool(item.get("question_id"))
                        and not is_informational(item)
                        and item.get("required") is False
                        for item in content
                    ),
                }
            )

            if previous_map is None:
                change_rows.append(
                    {
                        "survey_id": survey_id,
                        "survey_name": survey_name,
                        "version_index": version_index,
                        "archive_start": archive_start,
                        "change_type": "baseline_version",
                        "question_id": "",
                        "field": "",
                        "old_value": "",
                        "new_value": "",
                    }
                )
                previous_map = current_map
                continue

            previous_ids, current_ids = set(previous_map), set(current_map)
            added, removed = sorted(current_ids - previous_ids), sorted(previous_ids - current_ids)
            modified_any = False

            for question_id in added:
                change_rows.append(
                    {
                        "survey_id": survey_id,
                        "survey_name": survey_name,
                        "version_index": version_index,
                        "archive_start": archive_start,
                        "change_type": "added_question",
                        "question_id": question_id,
                        "field": "__question__",
                        "old_value": "",
                        "new_value": compact_json(current_map[question_id]),
                    }
                )
            for question_id in removed:
                change_rows.append(
                    {
                        "survey_id": survey_id,
                        "survey_name": survey_name,
                        "version_index": version_index,
                        "archive_start": archive_start,
                        "change_type": "removed_question",
                        "question_id": question_id,
                        "field": "__question__",
                        "old_value": compact_json(previous_map[question_id]),
                        "new_value": "",
                    }
                )
            for question_id in sorted(previous_ids & current_ids):
                before, after = previous_map[question_id], current_map[question_id]
                for field in sorted(set(before) | set(after)):
                    if before.get(field) != after.get(field):
                        modified_any = True
                        change_rows.append(
                            {
                                "survey_id": survey_id,
                                "survey_name": survey_name,
                                "version_index": version_index,
                                "archive_start": archive_start,
                                "change_type": "modified_field",
                                "question_id": question_id,
                                "field": field,
                                "old_value": compact_json(before.get(field)),
                                "new_value": compact_json(after.get(field)),
                            }
                        )
            if not added and not removed and not modified_any:
                change_rows.append(
                    {
                        "survey_id": survey_id,
                        "survey_name": survey_name,
                        "version_index": version_index,
                        "archive_start": archive_start,
                        "change_type": "no_change",
                        "question_id": "",
                        "field": "",
                        "old_value": "",
                        "new_value": "",
                    }
                )
            previous_map = current_map

    changes = pd.DataFrame(change_rows).sort_values(
        ["survey_id", "version_index", "change_type", "question_id", "field"]
    )
    snapshots = pd.DataFrame(snapshot_rows)
    if not snapshots.empty:
        snapshots = snapshots.sort_values(
            ["survey_id", "version_index", "question_order"]
        )
    versions = pd.DataFrame(version_rows).sort_values(["survey_id", "version_index"])
    return changes, snapshots, versions


def completeness_rules_json(
    settings_path: Path,
    history_path: Path,
    questions: pd.DataFrame,
    surveys: pd.DataFrame,
) -> dict[str, Any]:
    rules_by_survey = []
    for survey in surveys.to_dict(orient="records"):
        survey_questions = questions[
            questions["config_survey_order"].eq(survey["config_survey_order"])
        ]
        question_rules = []
        for question in survey_questions.to_dict(orient="records"):
            question_rules.append(
                {
                    "question_order": int(question["question_order"]),
                    "question_id": question["question_id"],
                    "question_text": question["question_text"],
                    "question_type": question["question_type"],
                    "is_response_question": bool(question["is_response_question"]),
                    "is_conditional": bool(question["is_conditional"]),
                    "display_if": (
                        json.loads(question["display_if_json"])
                        if question["display_if_json"]
                        else None
                    ),
                    "depends_on_question_ids": (
                        question["depends_on_question_ids"].split("|")
                        if question["depends_on_question_ids"]
                        else []
                    ),
                    "condition_validation": question["condition_validation"],
                    "condition_issues": (
                        question["condition_issues"].split("|")
                        if question["condition_issues"]
                        else []
                    ),
                    "platform_required_status": question["platform_required_status"],
                    "required_config_value": (
                        None
                        if pd.isna(question["required_config_value"])
                        else bool(question["required_config_value"])
                    ),
                    "analytic_completeness_role": question["analytic_completeness_role"],
                }
            )
        rules_by_survey.append(
            {
                "survey_name": survey["survey_name"],
                "survey_id": survey["survey_id"],
                "survey_type": survey["survey_type"],
                "mapping_status": survey["mapping_status"],
                "question_rules": question_rules,
            }
        )

    return {
        "schema_version": SCHEMA_VERSION,
        "source_settings": settings_path.name,
        "source_history": history_path.name,
        "default_analytic_completeness_policy": {
            "informational_items": "not_answered_and_not_counted",
            "unconditional_response_questions": "real_answer_required",
            "conditional_response_questions": "real_answer_required_only_when_display_if_is_true",
            "platform_required_field": (
                "reported_separately; explicit false does not by itself remove an instrument item "
                "from analytic completeness"
            ),
            "missing_or_unresolved_condition": "indeterminate_not_complete",
            "submit_marker": "evaluate separately from content completeness",
        },
        "surveys": rules_by_survey,
    }


def write_markdown(
    path: Path,
    settings_path: Path,
    history_path: Path,
    questions: pd.DataFrame,
    surveys: pd.DataFrame,
) -> None:
    lines = [
        "# Survey configuration and completeness summary",
        "",
        f"- Settings source: `{settings_path.name}`",
        f"- History source: `{history_path.name}`",
        f"- Schema version: `{SCHEMA_VERSION}`",
        "",
        "## Completeness definition",
        "",
        "This report keeps platform requiredness separate from analytic completeness.",
        "",
        "- Informational text is not counted as an answer item.",
        "- An unconditional response question is expected in every displayed survey instance.",
        "- A conditional response question is expected only when its `display_if` expression evaluates true.",
        "- `required=true`, `required=false`, and an absent `required` field are reported exactly as configured.",
        "- Survey-level requiredness counts include response questions only; raw values for informational and audio items remain in the question-level outputs.",
        "- By default, an explicitly optional instrument item is still expected for analytic instrument completeness; study-specific overrides should be explicit.",
        "- A submit marker should be evaluated separately from content completeness.",
        "",
        "## Survey-level summary",
        "",
        "| Survey | Type | Survey ID | Response Qs | Unconditional | Conditional | Explicit required | Explicit optional | Required unspecified | Condition issues |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for survey in surveys.to_dict(orient="records"):
        lines.append(
            "| {survey_name} | {survey_type} | {survey_id} | {response_question_count} | "
            "{unconditional_expected_count} | {conditional_expected_count} | "
            "{explicit_required_count} | {explicit_optional_count} | "
            "{required_unspecified_count} | {invalid_condition_count} |".format(**survey)
        )

    for survey in surveys.to_dict(orient="records"):
        lines += [
            "",
            "---",
            "",
            f"## {survey['survey_name']}",
            "",
            f"- Type: `{survey['survey_type']}`",
            f"- Survey ID: `{survey['survey_id'] or 'unmapped'}`",
            f"- Mapping: `{survey['mapping_status']}`",
            f"- Schedule: {survey['schedule']}",
            (
                f"- Questions: {survey['response_question_count']} response, "
                f"{survey['informational_item_count']} informational, "
                f"{survey['conditional_expected_count']} conditional"
            ),
            "",
        ]
        survey_questions = questions[
            questions["config_survey_order"].eq(survey["config_survey_order"])
        ]
        for question in survey_questions.to_dict(orient="records"):
            lines += [
                f"### Q{question['question_order']}: {question['question_text']}",
                "",
                f"- Question ID: `{question['question_id'] or 'audio-prompt'}`",
                f"- Type: `{question['question_type']}`",
                f"- Structural role: `{question['analytic_completeness_role']}`",
                f"- Platform requiredness: `{question['platform_required_status']}`",
            ]
            if question["is_conditional"]:
                lines += [
                    f"- Display if: {question['display_if_text']}",
                    f"- Condition JSON: `{question['display_if_json']}`",
                    f"- Condition validation: `{question['condition_validation']}`",
                ]
                if question["condition_issues"]:
                    lines.append(f"- Condition issues: `{question['condition_issues']}`")
            if question["answer_options_json"]:
                lines.append(f"- Options: `{question['answer_options_json']}`")
            lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def write_pdf(path: Path, questions: pd.DataFrame, surveys: pd.DataFrame) -> None:
    styles = getSampleStyleSheet()
    styles["Heading1"].fontSize = 15
    styles["Heading1"].leading = 18
    styles["Heading2"].fontSize = 12
    styles["Heading2"].leading = 14
    styles["Normal"].fontSize = 8
    styles["Normal"].leading = 10
    document = SimpleDocTemplate(
        str(path),
        pagesize=letter,
        rightMargin=32,
        leftMargin=32,
        topMargin=32,
        bottomMargin=32,
        title="Survey configuration and completeness summary",
    )
    story: list[Any] = [
        Paragraph("Survey configuration and completeness summary", styles["Heading1"]),
        Spacer(1, 8),
        Paragraph(
            "Analytic default: every displayed response question needs a real answer. "
            "Conditional questions are expected only when their display condition is true. "
            "Platform requiredness is reported separately.",
            styles["Normal"],
        ),
        Spacer(1, 10),
    ]

    table_rows = [
        [
            "Survey",
            "Response",
            "Unconditional",
            "Conditional",
            "Explicit false",
            "Condition issues",
        ]
    ]
    for survey in surveys.to_dict(orient="records"):
        table_rows.append(
            [
                survey["survey_name"],
                survey["response_question_count"],
                survey["unconditional_expected_count"],
                survey["conditional_expected_count"],
                survey["explicit_optional_count"],
                survey["invalid_condition_count"],
            ]
        )
    summary_table = Table(table_rows, repeatRows=1, colWidths=[190, 50, 65, 55, 55, 60])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6F1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 6.5),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    story += [summary_table, PageBreak()]

    for survey_number, survey in enumerate(surveys.to_dict(orient="records")):
        story.append(Paragraph(html.escape(survey["survey_name"]), styles["Heading1"]))
        story.append(
            Paragraph(
                html.escape(
                    f"Type: {survey['survey_type']} | Survey ID: {survey['survey_id'] or 'unmapped'} "
                    f"| Mapping: {survey['mapping_status']}"
                ),
                styles["Normal"],
            )
        )
        story.append(Paragraph(f"<b>Schedule:</b> {html.escape(survey['schedule'])}", styles["Normal"]))
        story.append(Spacer(1, 8))
        survey_questions = questions[
            questions["config_survey_order"].eq(survey["config_survey_order"])
        ]
        for question in survey_questions.to_dict(orient="records"):
            story.append(
                Paragraph(
                    f"Q{question['question_order']}: {html.escape(question['question_text'])}",
                    styles["Heading2"],
                )
            )
            detail = (
                f"Type: {question['question_type']} | "
                f"Role: {question['analytic_completeness_role']} | "
                f"Platform requiredness: {question['platform_required_status']}"
            )
            story.append(Paragraph(html.escape(detail), styles["Normal"]))
            if question["is_conditional"]:
                story.append(
                    Paragraph(
                        f"<b>Display if:</b> {html.escape(question['display_if_text'])}",
                        styles["Normal"],
                    )
                )
                if question["condition_issues"]:
                    story.append(
                        Paragraph(
                            f"<b>Condition issue:</b> {html.escape(question['condition_issues'])}",
                            styles["Normal"],
                        )
                    )
            story.append(Spacer(1, 5))
        if survey_number < len(surveys) - 1:
            story += [
                Spacer(1, 4),
                HRFlowable(width="100%", thickness=0.5, color=colors.grey),
                PageBreak(),
            ]
    document.build(story)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--settings", required=True, type=Path, help="Beiwe settings JSON export")
    parser.add_argument("--history", required=True, type=Path, help="Beiwe survey history JSON export")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Output directory; defaults to the settings JSON directory",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings_path = args.settings.expanduser().resolve()
    history_path = args.history.expanduser().resolve()
    output_dir = (
        args.output_dir.expanduser().resolve()
        if args.output_dir
        else settings_path.parent
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    settings = json.loads(settings_path.read_text(encoding="utf-8"))
    history = json.loads(history_path.read_text(encoding="utf-8"))
    config_map, history_name_map = map_config_surveys_to_history(settings, history)
    questions, surveys = current_question_rows(settings, config_map)
    changes, snapshots, versions = history_outputs(history, history_name_map)
    rules = completeness_rules_json(
        settings_path, history_path, questions, surveys
    )

    paths = {
        "survey_questions": output_dir / "survey_questions.csv",
        "survey_summary_csv": output_dir / "survey_summary.csv",
        "survey_history": output_dir / "survey_history.csv",
        "survey_question_history": output_dir / "survey_question_history.csv",
        "survey_history_versions": output_dir / "survey_history_versions.csv",
        "survey_completeness_rules": output_dir / "survey_completeness_rules.json",
        "survey_summary_md": output_dir / "survey_summary.md",
        "survey_summary_pdf": output_dir / "survey_summary.pdf",
    }

    questions.to_csv(paths["survey_questions"], index=False)
    surveys.to_csv(paths["survey_summary_csv"], index=False)
    changes.to_csv(paths["survey_history"], index=False)
    snapshots.to_csv(paths["survey_question_history"], index=False)
    versions.to_csv(paths["survey_history_versions"], index=False)
    paths["survey_completeness_rules"].write_text(
        json.dumps(rules, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    write_markdown(paths["survey_summary_md"], settings_path, history_path, questions, surveys)
    write_pdf(paths["survey_summary_pdf"], questions, surveys)

    print(f"Configured surveys: {len(surveys):,}")
    print(f"Current config items: {len(questions):,}")
    print(f"Conditional current questions: {int(questions['is_conditional'].sum()):,}")
    print(
        "Invalid current display_if expressions: "
        f"{int(questions['condition_validation'].eq('invalid').sum()):,}"
    )
    print(f"History versions: {len(versions):,}")
    print(f"History change rows: {len(changes):,}")
    for label, path in paths.items():
        print(f"{label}: {path}")


if __name__ == "__main__":
    main()
