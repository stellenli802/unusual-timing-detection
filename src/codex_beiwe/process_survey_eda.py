#!/usr/bin/env python3
"""Configuration-aware survey EDA and completeness audit for downloaded Beiwe studies.

This is a deliberately conservative first-pass processor.  It derives a survey
rule only when a settings/history form can be matched to observed question IDs.
Instances whose form version or conditional display logic cannot be resolved
are retained and labelled ``needs_manual_review`` rather than called complete.
"""

from __future__ import annotations

import argparse
import ast
from itertools import chain
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd

from timing_reconstruction import reconstruct_submission_timings


ROOT = Path(__file__).resolve().parent

# These are export encodings rather than genuine answers.  Treating them as a
# response would make a hidden branch look like two answered questions.
# Do not include generic strings such as "None": they can be legitimate survey
# answer labels (including three ALSFRS-R respiratory responses). Blank CSV
# values are already normalized to the empty string before this check.
NONANSWER_SENTINELS = {"", "NO_ANSWER_SELECTED", "NOT_PRESENTED"}


def parse_value(value: Any) -> Any:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, str):
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            try:
                parsed = ast.literal_eval(value)
                if isinstance(parsed, list) and len(parsed) == 1:
                    return parsed[0]
                return parsed
            except (SyntaxError, ValueError):
                return value
    return value


def is_answerable(question: dict[str, Any]) -> bool:
    """Return true for a response-bearing item, including free-response/sliders.

    Beiwe informational screens deliberately have no question ID.  Some valid
    response types also have no ``answers`` list, so requiring it would quietly
    omit free response and slider items from the completeness definition.
    """
    return bool(question.get("question_id")) and question.get("question_type") not in {"info_text_box", "info_text"}


def question_sets(content: list[dict[str, Any]]) -> set[str]:
    return {str(question["question_id"]) for question in content if is_answerable(question)}


@dataclass
class Rule:
    survey_id: str
    source: str
    questions: list[dict[str, Any]]
    match_score: float
    version_start: str | None = None
    version_end: str | None = None

    @property
    def answerable(self) -> list[dict[str, Any]]:
        return [q for q in self.questions if is_answerable(q)]

    @property
    def unconditional(self) -> list[dict[str, Any]]:
        return [q for q in self.answerable if not q.get("display_if")]

    @property
    def conditional(self) -> list[dict[str, Any]]:
        return [q for q in self.answerable if q.get("display_if")]


def collect_candidates(settings: dict[str, Any], history: dict[str, Any]) -> list[Rule]:
    """Collect current and historical survey forms with their active intervals."""
    candidates: list[Rule] = []
    for survey_id, versions in history.items():
        for index, version in enumerate(versions):
            content = version.get("survey_json") or []
            if content:
                next_start = versions[index + 1].get("archive_start") if index + 1 < len(versions) else None
                candidates.append(Rule(
                    survey_id=str(survey_id),
                    source=f"{survey_id}:history_version_{index}",
                    questions=content,
                    match_score=0.0,
                    version_start=version.get("archive_start"),
                    version_end=next_start,
                ))
    for index, survey in enumerate(settings.get("surveys", [])):
        content = survey.get("content") or []
        if content:
            candidates.append(Rule(
                survey_id="",
                source=f"settings_survey_{index}",
                questions=content,
                match_score=0.0,
            ))
    return candidates


def _parse_timestamp(value: Any) -> pd.Timestamp | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    text = str(value).strip().replace("_", ":")
    parsed = pd.to_datetime(text, utc=True, errors="coerce")
    return None if pd.isna(parsed) else parsed


def _active_at(candidate: Rule, submitted_at: Any) -> bool:
    timestamp = _parse_timestamp(submitted_at)
    if timestamp is None or candidate.version_start is None:
        return True
    start = _parse_timestamp(candidate.version_start)
    end = _parse_timestamp(candidate.version_end)
    return bool(start is not None and timestamp >= start and (end is None or timestamp < end))


def choose_rule(
    survey_id: str,
    observed_questions: set[str],
    candidates: list[Rule],
    submitted_at: Any = None,
) -> Rule | None:
    choices: list[Rule] = []
    exact_history = [candidate for candidate in candidates if candidate.survey_id == survey_id]
    active_history = [candidate for candidate in exact_history if _active_at(candidate, submitted_at)]
    pool = active_history or exact_history or [candidate for candidate in candidates if not candidate.survey_id]
    for candidate in pool:
        candidate_questions = question_sets(candidate.questions)
        if not candidate_questions:
            continue
        intersection = len(observed_questions.intersection(candidate_questions))
        coverage = intersection / max(len(observed_questions), 1)
        precision = intersection / max(len(candidate_questions), 1)
        # History keyed to the observed survey ID receives a strong preference;
        # settings-only candidates are a fallback for surveys absent from history.
        bonus = 1 if candidate.survey_id == survey_id else 0
        # Coverage identifies candidate forms that explain the observed items;
        # precision breaks ties in favour of the closest form version.
        score = (2 * coverage) + precision + bonus
        choices.append(Rule(
            survey_id=survey_id,
            source=candidate.source,
            questions=candidate.questions,
            match_score=score,
            version_start=candidate.version_start,
            version_end=candidate.version_end,
        ))
    if not choices:
        return None
    selected = max(choices, key=lambda rule: rule.match_score)
    return selected if selected.match_score >= 1.0 else None


def answer_index(question: dict[str, Any], answer: Any) -> Any:
    answer = parse_value(answer)
    options = [str(option.get("text", "")).strip() for option in question.get("answers", [])]
    if isinstance(answer, list):
        return [answer_index(question, item) for item in answer]
    if answer is None:
        return None
    if isinstance(answer, (int, float)):
        return int(answer)
    answer_text = str(answer).strip()
    # Historical raw files may store a response option as its zero-based index
    # (including as text), whereas newer files store its displayed label.
    if answer_text.lstrip("-").isdigit():
        return int(answer_text)
    try:
        return options.index(answer_text)
    except ValueError:
        return answer_text


def evaluate_display(expression: Any, answers: dict[str, Any], question_lookup: dict[str, dict[str, Any]]) -> bool | None:
    """Evaluate the common Beiwe JSON-logic forms; return None when unsupported."""
    if expression is None:
        return True
    if not isinstance(expression, dict) or len(expression) != 1:
        return None
    operator, operands = next(iter(expression.items()))
    if operator in {"and", "or"} and isinstance(operands, list):
        parts = [evaluate_display(item, answers, question_lookup) for item in operands]
        if any(value is None for value in parts):
            return None
        return all(parts) if operator == "and" else any(parts)
    # Beiwe exports negation in both JSON-Logic spellings across studies.
    # Treat ``not`` and ``!`` as equivalent rather than sending otherwise
    # resolvable conditional branches to manual review.
    if operator in {"!", "not"}:
        result = evaluate_display(operands, answers, question_lookup)
        return None if result is None else not result
    if operator not in {"==", "!="} or not isinstance(operands, list) or len(operands) != 2:
        return None
    left, right = operands
    if isinstance(left, str) and left in question_lookup:
        left = answer_index(question_lookup[left], answers.get(left))
    if isinstance(right, str) and right in question_lookup:
        right = answer_index(question_lookup[right], answers.get(right))
    if left is None or right is None:
        return None
    return (left == right) if operator == "==" else (left != right)


def load_overrides(path: Path | None) -> dict[str, Any]:
    """Load optional researcher-validated rules without duplicating Beiwe logic."""
    if path is None or not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {str(key): value for key, value in data.get("surveys", {}).items()}


def requirement_state(question: dict[str, Any], override: dict[str, Any]) -> tuple[str, str]:
    """Return required/optional/unknown and the provenance of that decision."""
    if question.get("required") is True:
        return "required", "beiwe_required_flag"
    if question.get("required") is False:
        return "optional", "beiwe_required_flag"
    if override.get("missing_required_policy") == "all_expected_displayed_items":
        return "required", "researcher_validated_override"
    return "unknown", "missing_from_beiwe_config"


def build_rule_table(rules: dict[str, Rule | None], overrides: dict[str, Any] | None = None) -> pd.DataFrame:
    overrides = overrides or {}
    rows: list[dict[str, Any]] = []
    for survey_id, rule in rules.items():
        if rule is None:
            rows.append({"survey_id": survey_id, "rule_status": "config_not_matched", "rule_source": None})
            continue
        for question in rule.questions:
            required_state, required_source = requirement_state(question, overrides.get(survey_id, {}))
            rows.append({
                "survey_id": survey_id,
                "rule_status": "candidate_rule",
                "rule_source": rule.source,
                "question_id": question.get("question_id"),
                "question_text": question.get("question_text"),
                "question_type": question.get("question_type"),
                "is_answerable": is_answerable(question),
                "is_conditional": bool(question.get("display_if")),
                "display_if": json.dumps(question.get("display_if")),
                "required_raw": question.get("required") if "required" in question else None,
                "required_field_present": "required" in question,
                "required_state": required_state if is_answerable(question) else "not_applicable",
                "requiredness_source": required_source if is_answerable(question) else "not_applicable",
                "version_start": rule.version_start,
                "version_end": rule.version_end,
            })
    return pd.DataFrame(rows)


def raw_answer_instances(
    raw_data: Path,
    survey_ids: set[str] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read raw answer files, where one CSV is one submitted survey instance."""
    instances: list[dict[str, Any]] = []
    items: list[dict[str, Any]] = []
    paths = (
        chain.from_iterable(raw_data.glob(f"*/survey_answers/{survey_id}/*.csv") for survey_id in sorted(survey_ids))
        if survey_ids is not None
        else raw_data.glob("*/survey_answers/*/*.csv")
    )
    for path in sorted(paths):
        user_id = path.parent.parent.parent.name
        survey_id = path.parent.name
        if survey_ids is not None and survey_id not in survey_ids:
            continue
        try:
            # Beiwe answer labels can literally be "None". Pandas' default NA
            # vocabulary would erase that valid response, so only blank cells
            # and the explicit Beiwe sentinels are treated as unanswered below.
            frame = pd.read_csv(path, keep_default_na=False)
        except (pd.errors.EmptyDataError, UnicodeDecodeError) as error:
            print(f"Warning: could not read {path}: {error}")
            continue
        # Beiwe's older exports use snake_case whereas newer files use spaces.
        # Normalize the schema before applying any study-level logic.
        frame = frame.rename(columns={
            "question_id": "question id",
            "question_type": "question type",
            "question_text": "question text",
            "question_answer_options": "question answer options",
        })
        required_columns = {"question id", "answer"}
        if not required_columns.issubset(frame.columns):
            print(f"Warning: unexpected answer-file schema in {path}")
            continue
        instance_id = str(path.relative_to(raw_data))
        # Some raw files retain an informational screen as a row with a question
        # ID but a blank answer.  It is not a participant response and must not
        # be used to satisfy (or invalidate) a completeness rule.
        answer_text = frame["answer"].fillna("").astype(str).str.strip()
        has_answer = ~answer_text.str.upper().isin(NONANSWER_SENTINELS)
        question_id_text = frame["question id"].fillna("").astype(str).str.strip()
        answered = frame.loc[has_answer & question_id_text.ne("")]
        question_ids = answered["question id"].astype(str).tolist()
        answer_map = {
            str(question_id): parse_value(answer)
            for question_id, answer in zip(answered["question id"], answered["answer"])
        }
        instances.append({
            "survey_id": survey_id,
            "beiwe_id": user_id,
            "instance_id": instance_id,
            "answer_file": path.name,
            "submitted_at_utc": path.stem,
            "observed_answered_questions": len(set(question_ids)),
            "observed_question_ids": "|".join(sorted(set(question_ids))),
            "answer_map": answer_map,
        })
        for row_index, row in frame.iterrows():
            if str(row["question id"]).strip():
                items.append({
                    "survey_id": survey_id,
                    "beiwe_id": user_id,
                    "instance_id": instance_id,
                    "answer_file": path.name,
                    "submitted_at_utc": path.stem,
                    "question_id": str(row["question id"]),
                    "question_type": row.get("question type"),
                    "question_text": row.get("question text"),
                    "answer": row["answer"],
                    "has_answer": bool(has_answer.loc[row_index]),
                })
    return pd.DataFrame(instances), pd.DataFrame(items)


def make_instance_audit(
    instances: pd.DataFrame,
    rules: dict[str, Rule | None] | None = None,
    *,
    candidates: list[Rule] | None = None,
    overrides: dict[str, Any] | None = None,
) -> pd.DataFrame:
    """Classify answer completeness while preserving unresolved requiredness."""
    rules = rules or {}
    overrides = overrides or {}
    rows: list[dict[str, Any]] = []
    for _, instance in instances.iterrows():
        survey_id = str(instance["survey_id"])
        observed_text = str(instance["observed_question_ids"] or "")
        observed = {value for value in observed_text.split("|") if value}
        rule = (
            choose_rule(survey_id, observed, candidates, instance.get("submitted_at_utc"))
            if candidates is not None
            else rules.get(survey_id)
        )
        override = overrides.get(survey_id, {})
        base = {
            "survey_id": survey_id,
            "beiwe_id": instance["beiwe_id"],
            "instance_id": instance["instance_id"],
            "answer_file": instance["answer_file"],
            "submitted_at_utc": instance["submitted_at_utc"],
            "observed_answered_questions": instance["observed_answered_questions"],
            "observed_question_ids": instance["observed_question_ids"],
        }
        if rule is None:
            rows.append({
                **base,
                "completion_status": "config_not_matched",
                "completion_reason": "No configuration/history form could be matched",
                "expected_displayed_questions": None,
                "expected_required_questions": None,
                "display_logic_resolved": False,
                "requiredness_resolved": False,
                "rule_source": None,
            })
            continue
        lookup = {str(question["question_id"]): question for question in rule.answerable}
        answer_map = instance["answer_map"]
        expected_displayed = {str(question["question_id"]) for question in rule.unconditional}
        unsupported = False
        for question in rule.conditional:
            displayed = evaluate_display(question.get("display_if"), answer_map, lookup)
            if displayed is None:
                unsupported = True
            elif displayed:
                expected_displayed.add(str(question["question_id"]))

        expected_required: set[str] = set()
        unknown_required: set[str] = set()
        requirement_sources: set[str] = set()
        for question_id in expected_displayed:
            state, source = requirement_state(lookup[question_id], override)
            requirement_sources.add(source)
            if state == "required":
                expected_required.add(question_id)
            elif state == "unknown":
                unknown_required.add(question_id)

        observed_unexpected = observed.difference(set(lookup))
        answered_hidden = observed.intersection(set(lookup)).difference(expected_displayed)
        missing_required = expected_required.difference(observed)
        missing_displayed = expected_displayed.difference(observed)
        if unsupported:
            status, reason = "unresolved_branch", "Conditional display rule could not be evaluated"
        elif observed_unexpected:
            status, reason = "config_mismatch", "Answered question is absent from matched configuration version"
        elif answered_hidden:
            status, reason = "branch_inconsistency", "A question was answered although its display condition evaluated false"
        elif unknown_required:
            status, reason = "indeterminate_requiredness", "One or more displayed questions have no required flag or validated override"
        elif missing_required:
            status, reason = "incomplete", "One or more expected required questions are unanswered"
        else:
            status, reason = "complete", "All expected required questions are answered"
        rows.append({
            **base,
            "completion_status": status,
            "completion_reason": reason,
            "configuration_version_start": rule.version_start,
            "configuration_version_end": rule.version_end,
            "display_logic_resolved": not unsupported,
            "requiredness_resolved": not unknown_required,
            "expected_displayed_questions": len(expected_displayed),
            "expected_required_questions": len(expected_required),
            "expected_displayed_question_ids": "|".join(sorted(expected_displayed)),
            "expected_required_question_ids": "|".join(sorted(expected_required)),
            "missing_displayed_question_ids": "|".join(sorted(missing_displayed)),
            "missing_required_question_ids": "|".join(sorted(missing_required)),
            "unknown_required_question_ids": "|".join(sorted(unknown_required)),
            "answered_hidden_question_ids": "|".join(sorted(answered_hidden)),
            "unexpected_answered_question_ids": "|".join(sorted(observed_unexpected)),
            "requiredness_sources": "|".join(sorted(requirement_sources)),
            "rule_source": rule.source,
        })
    return pd.DataFrame(rows)


def timing_inventory(raw_data: Path) -> pd.DataFrame:
    rows = []
    for user_dir in raw_data.iterdir():
        timing_root = user_dir / "survey_timings"
        if not timing_root.is_dir():
            continue
        for survey_dir in timing_root.iterdir():
            if survey_dir.is_dir():
                rows.append({"survey_id": survey_dir.name, "beiwe_id": user_dir.name, "timing_files": len(list(survey_dir.glob("*.csv")))})
    return pd.DataFrame(rows)


def write_figures(output: Path, inventory: pd.DataFrame, instances: pd.DataFrame) -> None:
    if inventory.empty:
        return
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), constrained_layout=True)
    display = inventory.sort_values("answer_rows", ascending=False)
    axes[0].bar(display["survey_id"], display["answer_rows"], color="#2A6F97")
    axes[0].set(title="Answer rows by survey", xlabel="Survey ID", ylabel="Answer rows")
    axes[0].tick_params(axis="x", rotation=45, labelsize=8)
    completion = instances.loc[instances["completion_status"].isin(["complete", "incomplete"])].groupby("survey_id")["completion_status"].apply(lambda values: (values == "complete").mean()).sort_values()
    if not completion.empty:
        axes[1].bar(completion.index, completion.values, color="#8AA6A3")
        axes[1].set(title="Candidate-rule completion rate", xlabel="Survey ID", ylabel="Complete instance share", ylim=(0, 1))
        axes[1].tick_params(axis="x", rotation=45, labelsize=8)
    else:
        axes[1].text(.5, .5, "No automatically evaluable survey rules", ha="center", va="center")
        axes[1].set_axis_off()
    fig.savefig(output / "basic_survey_eda.png", dpi=200)
    plt.close(fig)


def process_study(study_dir: Path, override_path: Path | None = None) -> dict[str, Any]:
    output = study_dir / "processing_output"
    output.mkdir(exist_ok=True)
    settings = json.loads((study_dir / "config" / "study_settings.json").read_text())
    history = json.loads((study_dir / "config" / "survey_edits_history.json").read_text())
    local_override = study_dir / "config" / "survey_rules.json"
    overrides = load_overrides(override_path if override_path is not None else local_override)
    raw_instances, raw_items = raw_answer_instances(study_dir / "raw_data")
    if raw_instances.empty:
        raise ValueError(f"No readable raw survey answer files found in {study_dir}")
    answered_items = raw_items.loc[raw_items["has_answer"]].copy()
    observed_by_survey = answered_items.groupby("survey_id")["question_id"].agg(lambda values: set(values.astype(str))).to_dict()
    candidates = collect_candidates(settings, history)
    rules = {str(survey_id): choose_rule(str(survey_id), observed, candidates) for survey_id, observed in observed_by_survey.items()}
    rule_table = build_rule_table(rules, overrides)
    instance = make_instance_audit(raw_instances, candidates=candidates, overrides=overrides)
    timing = timing_inventory(study_dir / "raw_data")
    reconstructed_timing = reconstruct_submission_timings(
        study_dir / "raw_data",
        raw_instances,
        answer_items=raw_items,
    )
    inventory = answered_items.groupby("survey_id", as_index=False).agg(
        answer_rows=("question_id", "size"), participants=("beiwe_id", "nunique"), instances=("instance_id", "nunique"), observed_questions=("question_id", "nunique"),
    )
    if not timing.empty:
        timing_summary = timing.groupby("survey_id", as_index=False).agg(timing_participants=("beiwe_id", "nunique"), timing_files=("timing_files", "sum"))
        inventory = inventory.merge(timing_summary, on="survey_id", how="left")
    completion_summary = instance.groupby(["survey_id", "completion_status"], as_index=False).size().pivot(index="survey_id", columns="completion_status", values="size").fillna(0).reset_index()
    inventory = inventory.merge(completion_summary, on="survey_id", how="left")
    participant_summary = instance.groupby(["survey_id", "beiwe_id"], as_index=False).agg(
        total_instances=("instance_id", "nunique"),
        complete_instances=("completion_status", lambda values: int((values == "complete").sum())),
        incomplete_instances=("completion_status", lambda values: int((values == "incomplete").sum())),
        indeterminate_instances=("completion_status", lambda values: int(values.isin(["indeterminate_requiredness", "unresolved_branch", "config_not_matched", "config_mismatch"]).sum())),
    )
    # Keep the raw item-level extract in the study output for transparent audit
    # and reuse by downstream timing-quality modules.
    for table, name in [
        (inventory, "survey_inventory.csv"),
        (rule_table, "survey_configuration_rules.csv"),
        (raw_items, "raw_answer_item_panel.csv"),
        (instance, "instance_completeness_audit.csv"),
        (participant_summary, "participant_survey_summary.csv"),
        (timing, "survey_timing_inventory.csv"),
        (reconstructed_timing.instances, "answer_timing_instance_matches.csv"),
        (reconstructed_timing.items, "reconstructed_item_timings.csv"),
        (reconstructed_timing.timing_files, "timing_file_assignment_audit.csv"),
    ]:
        table.to_csv(output / name, index=False)
    write_figures(output, inventory, instance)
    summary = {
        "study": study_dir.name,
        "participants_with_answers": int(raw_instances["beiwe_id"].nunique()),
        "surveys_with_answers": int(raw_instances["survey_id"].nunique()),
        "answer_rows": int(len(raw_items)),
        "instances": int(len(instance)),
        "completion_status_counts": {str(key): int(value) for key, value in instance["completion_status"].value_counts().items()},
        "timing_instance_match_counts": {
            str(key): int(value)
            for key, value in reconstructed_timing.instances["timing_match_status"].value_counts().items()
        } if not reconstructed_timing.instances.empty else {},
        "timing_file_status_counts": {
            str(key): int(value)
            for key, value in reconstructed_timing.timing_files["timing_file_status"].value_counts().items()
        } if not reconstructed_timing.timing_files.empty and "timing_file_status" in reconstructed_timing.timing_files else {},
        "survey_rule_override": str(override_path if override_path is not None else local_override) if overrides else None,
        "note": "Display logic comes from the versioned Beiwe configuration. Missing requiredness remains indeterminate unless an explicit researcher-validated override supplies a policy.",
    }
    (output / "processing_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT / "studies")
    parser.add_argument("--study-dir", type=Path, default=None, help="Process one prepared study directory")
    parser.add_argument("--survey-rules", type=Path, default=None, help="Optional researcher-validated survey rule JSON")
    args = parser.parse_args()
    if args.study_dir is not None:
        summary = process_study(args.study_dir, args.survey_rules)
        print(json.dumps(summary, indent=2))
        return
    results = []
    for study_dir in sorted(path for path in args.root.iterdir() if path.is_dir()):
        config_required = [study_dir / "config" / "study_settings.json", study_dir / "config" / "survey_edits_history.json"]
        raw_data = study_dir / "raw_data"
        if all(path.is_file() for path in config_required) and raw_data.is_dir():
            print(f"Processing {study_dir.name}", flush=True)
            results.append(process_study(study_dir, args.survey_rules))
        else:
            print(f"Skipping {study_dir.name}: configuration or survey output is not ready", flush=True)
    (ROOT / "manifests" / "processing_run_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
