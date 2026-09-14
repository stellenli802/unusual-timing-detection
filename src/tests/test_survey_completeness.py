from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

import pandas as pd

from beiwe_quality.checks import instance_completeness_from_audit


MODULE_PATH = Path(__file__).resolve().parents[1] / "codex_beiwe" / "process_survey_eda.py"
SPEC = importlib.util.spec_from_file_location("process_survey_eda", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


SURVEY_ID = "alsfrs"
GATE = "feeding"
STANDARD = "standard_cutting"
TUBE = "tube_cutting"


def question(question_id: str, *, display_if=None, required_marker="missing", info=False):
    value = {
        "question_id": question_id,
        "question_type": "info_text_box" if info else "radio_button",
        "question_text": question_id,
        "display_if": display_if,
        "answers": [{"text": "No"}, {"text": "Yes"}],
    }
    if required_marker != "missing":
        value["required"] = required_marker
    return value


QUESTIONS = [
    question("information", info=True),
    question("speech"),
    question(GATE),
    question(STANDARD, display_if={"==": [GATE, 0]}),
    question(TUBE, display_if={"==": [GATE, 1]}),
]


def audit(answer_map, *, override=True):
    observed = set(answer_map)
    instances = pd.DataFrame([{
        "survey_id": SURVEY_ID,
        "beiwe_id": "participant",
        "instance_id": "instance",
        "answer_file": "2024-01-01 00_00_00+00_00.csv",
        "submitted_at_utc": "2024-01-01 00_00_00+00_00",
        "observed_answered_questions": len(observed),
        "observed_question_ids": "|".join(sorted(observed)),
        "answer_map": answer_map,
    }])
    rule = MODULE.Rule(SURVEY_ID, "test", QUESTIONS, 4.0)
    overrides = ({SURVEY_ID: {"missing_required_policy": "all_expected_displayed_items"}} if override else {})
    return MODULE.make_instance_audit(instances, {SURVEY_ID: rule}, overrides=overrides).iloc[0]


class SurveyCompletenessTests(unittest.TestCase):
    def test_none_is_a_legitimate_answer_label(self):
        self.assertNotIn("NONE", MODULE.NONANSWER_SENTINELS)

    def test_raw_loader_preserves_none_but_drops_beiwe_sentinel(self):
        with tempfile.TemporaryDirectory() as temporary:
            answer_dir = Path(temporary) / "participant" / "survey_answers" / "survey"
            answer_dir.mkdir(parents=True)
            (answer_dir / "2024-01-01 00_00_00+00_00.csv").write_text(
                "question id,question type,question text,answer\n"
                "q1,radio_button,Respiratory response,None\n"
                "q2,radio_button,Hidden branch,NOT_PRESENTED\n",
                encoding="utf-8",
            )
            instances, items = MODULE.raw_answer_instances(Path(temporary), {"survey"})
        self.assertEqual(instances.iloc[0]["observed_answered_questions"], 1)
        self.assertEqual(instances.iloc[0]["answer_map"]["q1"], "None")
        answer_flags = items.set_index("question_id")["has_answer"].to_dict()
        self.assertTrue(answer_flags["q1"])
        self.assertFalse(answer_flags["q2"])

    def test_no_feeding_tube_displays_standard_branch(self):
        row = audit({"speech": 1, GATE: 0, STANDARD: 2})
        self.assertEqual(row["completion_status"], "complete")
        self.assertIn(STANDARD, row["expected_displayed_question_ids"])
        self.assertNotIn(TUBE, row["expected_displayed_question_ids"])

    def test_feeding_tube_displays_tube_branch(self):
        row = audit({"speech": 1, GATE: 1, TUBE: 2})
        self.assertEqual(row["completion_status"], "complete")
        self.assertIn(TUBE, row["expected_displayed_question_ids"])
        self.assertNotIn(STANDARD, row["expected_displayed_question_ids"])

    def test_missing_displayed_branch_is_incomplete(self):
        row = audit({"speech": 1, GATE: 1})
        self.assertEqual(row["completion_status"], "incomplete")
        self.assertEqual(row["missing_required_question_ids"], TUBE)

    def test_missing_controller_is_unresolved(self):
        row = audit({"speech": 1})
        self.assertEqual(row["completion_status"], "unresolved_branch")

    def test_answering_hidden_branch_is_inconsistent(self):
        row = audit({"speech": 1, GATE: 0, STANDARD: 2, TUBE: 3})
        self.assertEqual(row["completion_status"], "branch_inconsistency")

    def test_missing_required_flags_without_override_are_indeterminate(self):
        row = audit({"speech": 1, GATE: 0, STANDARD: 2}, override=False)
        self.assertEqual(row["completion_status"], "indeterminate_requiredness")

    def test_explicit_optional_item_may_be_unanswered(self):
        questions = [question("required", required_marker=True), question("optional", required_marker=False)]
        rule = MODULE.Rule("survey", "test", questions, 4.0)
        instances = pd.DataFrame([{
            "survey_id": "survey", "beiwe_id": "p", "instance_id": "i", "answer_file": "f",
            "submitted_at_utc": "2024-01-01 00_00_00+00_00", "observed_answered_questions": 1,
            "observed_question_ids": "required", "answer_map": {"required": 0},
        }])
        row = MODULE.make_instance_audit(instances, {"survey": rule}).iloc[0]
        self.assertEqual(row["completion_status"], "complete")

    def test_timing_pipeline_respects_upstream_status(self):
        timing = pd.DataFrame([
            {"instance_id": "complete", "participant_id": "p", "question_id": "q", "duration_seconds": 1.2},
            {"instance_id": "unknown", "participant_id": "p", "question_id": "q", "duration_seconds": 1.2},
        ])
        source = pd.DataFrame([
            {"instance_id": "complete", "completion_status": "complete"},
            {"instance_id": "unknown", "completion_status": "indeterminate_requiredness"},
        ])
        result = instance_completeness_from_audit(timing, source).set_index("instance_id")
        self.assertTrue(result.loc["complete", "timing_complete"])
        self.assertFalse(result.loc["unknown", "answer_complete"])
        self.assertFalse(result.loc["unknown", "timing_complete"])


if __name__ == "__main__":
    unittest.main()
