from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pandas as pd

from codex_beiwe.timing_reconstruction import (
    match_answer_submit_anchors,
    parse_beiwe_filename_timestamp,
    read_timing_events,
    reconstruct_submission_timings,
)


def _write_timing(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(path, index=False)


class TimingReconstructionTests(unittest.TestCase):
    def test_quit_reopen_sums_displayed_time_across_files(self) -> None:
        with TemporaryDirectory() as temporary:
            raw = Path(temporary)
            base = raw / "user1" / "survey_timings" / "survey1"
            first_rows = [
                {"UTC time": "2026-01-01T10:00:00Z", "question id": "q1", "event": "present"},
                {"UTC time": "2026-01-01T10:01:00Z", "question id": "q1", "event": "changed"},
                {"UTC time": "2026-01-01T10:02:00Z", "question id": "q1", "event": "unpresent"},
                {"UTC time": "2026-01-01T10:02:00Z", "question id": "q2", "event": "present"},
                {"UTC time": "2026-01-01T10:03:00Z", "question id": "q2", "event": "unpresent"},
            ]
            _write_timing(base / "2026-01-01 10_00_00+00_00.csv", first_rows)
            # Collision export repeats the first session.  It must not double count.
            _write_timing(base / "2026-01-01 10_00_00+00_00_2.csv", first_rows)
            _write_timing(base / "2026-01-01 11_00_00+00_00.csv", [
                {"UTC time": "2026-01-01T11:00:00Z", "question id": "q1", "event": "present"},
                {"UTC time": "2026-01-01T11:00:30Z", "question id": "q1", "event": "unpresent"},
                {"UTC time": "2026-01-01T11:00:30Z", "question id": "q2", "event": "present"},
                {"UTC time": "2026-01-01T11:01:30Z", "question id": "q2", "event": "unpresent"},
                {"UTC time": "2026-01-01T11:02:30Z", "question id": "", "event": "submitted"},
            ])

            instances = pd.DataFrame([{
                "beiwe_id": "user1",
                "survey_id": "survey1",
                "instance_id": "answer1",
                "submitted_at_utc": "2026-01-01 11_02_30+00_00",
            }])
            items = pd.DataFrame([
                {"instance_id": "answer1", "question_id": "q1", "has_answer": True},
                {"instance_id": "answer1", "question_id": "q2", "has_answer": True},
            ])
            result = reconstruct_submission_timings(raw, instances, items)

            durations = result.items.set_index("question_id")["displayed_seconds"].to_dict()
            self.assertEqual(durations, {"q1": 150.0, "q2": 120.0})
            row = result.instances.iloc[0]
            self.assertEqual(row["timing_match_status"], "matched_reconstructed_bundle")
            self.assertEqual(row["n_timing_files_used"], 3)
            self.assertEqual(row["timing_coverage"], 1.0)

    def test_previous_submission_is_a_hard_boundary(self) -> None:
        with TemporaryDirectory() as temporary:
            raw = Path(temporary)
            base = raw / "user1" / "survey_timings" / "survey1"
            _write_timing(base / "2026-01-01 09_00_00+00_00.csv", [
                {"UTC time": "2026-01-01T09:00:00Z", "question id": "q1", "event": "present"},
                {"UTC time": "2026-01-01T09:01:00Z", "question id": "q1", "event": "unpresent"},
                {"UTC time": "2026-01-01T09:01:01Z", "question id": "", "event": "submitted"},
            ])
            _write_timing(base / "2026-01-01 10_00_00+00_00.csv", [
                {"UTC time": "2026-01-01T10:00:00Z", "question id": "q1", "event": "present"},
                {"UTC time": "2026-01-01T10:00:10Z", "question id": "q1", "event": "unpresent"},
                {"UTC time": "2026-01-01T10:00:11Z", "question id": "", "event": "submitted"},
            ])
            instances = pd.DataFrame([
                {"beiwe_id": "user1", "survey_id": "survey1", "instance_id": "a1", "submitted_at_utc": "2026-01-01 09_01_01+00_00"},
                {"beiwe_id": "user1", "survey_id": "survey1", "instance_id": "a2", "submitted_at_utc": "2026-01-01 10_00_11+00_00"},
            ])
            items = pd.DataFrame([
                {"instance_id": "a1", "question_id": "q1", "has_answer": True},
                {"instance_id": "a2", "question_id": "q1", "has_answer": True},
            ])
            result = reconstruct_submission_timings(raw, instances, items)
            durations = result.items.set_index("instance_id")["displayed_seconds"].to_dict()
            self.assertEqual(durations, {"a1": 60.0, "a2": 10.0})

    def test_android_reopen_resets_clock_and_combines_active_sessions(self) -> None:
        with TemporaryDirectory() as temporary:
            raw = Path(temporary)
            base = raw / "user1" / "survey_timings" / "survey1"
            _write_timing(base / "2026-01-01 13_15_00+00_00.csv", [
                {"UTC time": "2026-01-01T13:15:00Z", "question id": "Survey first rendered and displayed to user", "answer": ""},
                {"UTC time": "2026-01-01T13:15:20Z", "question id": "q1", "question type": "radio_button", "answer": "Yes"},
            ])
            _write_timing(base / "2026-01-01 16_45_00+00_00.csv", [
                {"UTC time": "2026-01-01T16:45:00Z", "question id": "Survey first rendered and displayed to user", "answer": ""},
                {"UTC time": "2026-01-01T16:45:30Z", "question id": "q2", "question type": "radio_button", "answer": "No"},
                {"UTC time": "2026-01-01T16:45:31Z", "question id": "User hit submit", "answer": ""},
            ])
            instances = pd.DataFrame([{
                "beiwe_id": "user1", "survey_id": "survey1", "instance_id": "answer1",
                "submitted_at_utc": "2026-01-01 16_45_31+00_00",
            }])
            items = pd.DataFrame([
                {"instance_id": "answer1", "question_id": "q1", "has_answer": True},
                {"instance_id": "answer1", "question_id": "q2", "has_answer": True},
            ])
            result = reconstruct_submission_timings(
                raw, instances, items, lookback_hours=12, submit_tolerance_seconds=5
            )
            durations = result.items.set_index("question_id")["displayed_seconds"].to_dict()
            self.assertEqual(durations, {"q1": 20.0, "q2": 30.0})
            self.assertEqual(result.instances.iloc[0]["n_timing_files_used"], 2)

    def test_android_session_crosses_hourly_file_boundary(self) -> None:
        with TemporaryDirectory() as temporary:
            raw = Path(temporary)
            base = raw / "user1" / "survey_timings" / "survey1"
            _write_timing(base / "2019-10-05 11_00_00+00_00.csv", [
                {"UTC time": "2019-10-05T11:59:31.009", "question id": "Survey first rendered and displayed to user", "answer": ""},
            ])
            _write_timing(base / "2019-10-05 12_00_00+00_00.csv", [
                {"UTC time": "2019-10-05T12:00:04.461", "question id": "q1", "question type": "radio_button", "answer": "Yes"},
                {"UTC time": "2019-10-05T12:00:26.797", "question id": "q2", "question type": "radio_button", "answer": "No"},
                {"UTC time": "2019-10-05T12:00:27.141", "question id": "User hit submit", "answer": ""},
            ])
            instances = pd.DataFrame([{
                "beiwe_id": "user1", "survey_id": "survey1", "instance_id": "answer1",
                "submitted_at_utc": "2019-10-05 12_00_27+00_00",
            }])
            items = pd.DataFrame([
                {"instance_id": "answer1", "question_id": "q1", "has_answer": True},
                {"instance_id": "answer1", "question_id": "q2", "has_answer": True},
            ])
            result = reconstruct_submission_timings(
                raw, instances, items, lookback_hours=12, submit_tolerance_seconds=5
            )
            durations = result.items.set_index("question_id")["displayed_seconds"].to_dict()
            self.assertAlmostEqual(durations["q1"], 33.452)
            self.assertAlmostEqual(durations["q2"], 22.336)
            self.assertEqual(result.instances.iloc[0]["timing_coverage"], 1.0)

    def test_ios_interval_crosses_hourly_file_boundary(self) -> None:
        with TemporaryDirectory() as temporary:
            raw = Path(temporary)
            base = raw / "user1" / "survey_timings" / "survey1"
            _write_timing(base / "2022-02-28 21_00_00+00_00.csv", [
                {"UTC time": "2022-02-28T21:59:55.124", "question id": "q1", "event": "present"},
            ])
            _write_timing(base / "2022-02-28 22_00_00+00_00.csv", [
                {"UTC time": "2022-02-28T22:00:00.524", "question id": "q1", "event": "changed"},
                {"UTC time": "2022-02-28T22:00:03.965", "question id": "q1", "event": "unpresent"},
                {"UTC time": "2022-02-28T22:00:03.982", "question id": "", "event": "submitted"},
            ])
            instances = pd.DataFrame([{
                "beiwe_id": "user1", "survey_id": "survey1", "instance_id": "answer1",
                "submitted_at_utc": "2022-02-28 22_00_03+00_00",
            }])
            items = pd.DataFrame([
                {"instance_id": "answer1", "question_id": "q1", "has_answer": True},
            ])
            result = reconstruct_submission_timings(
                raw, instances, items, lookback_hours=12, submit_tolerance_seconds=5
            )
            self.assertAlmostEqual(result.items.iloc[0]["displayed_seconds"], 8.841)
            self.assertEqual(result.instances.iloc[0]["timing_coverage"], 1.0)

    def test_filename_timestamp_is_parsed_as_utc_not_local_date(self) -> None:
        regular = parse_beiwe_filename_timestamp("2019-10-05 23_30_00+00_00.csv")
        collision = parse_beiwe_filename_timestamp("2019-10-05 23_30_00+00_00_2.csv")
        self.assertEqual(regular, pd.Timestamp("2019-10-05T23:30:00Z"))
        self.assertEqual(collision, pd.Timestamp("2019-10-05T23:30:00Z"))

    def test_embedded_other_survey_submit_is_filtered(self) -> None:
        with TemporaryDirectory() as temporary:
            raw = Path(temporary)
            path = raw / "user1" / "survey_timings" / "survey1" / "2026-01-01 10_00_00+00_00.csv"
            _write_timing(path, [
                {"UTC time": "2026-01-01T10:00:00Z", "survey id": "survey1", "question id": "q1", "event": "present"},
                {"UTC time": "2026-01-01T10:00:10Z", "survey id": "survey1", "question id": "q1", "event": "unpresent"},
                {"UTC time": "2026-01-01T10:00:11Z", "survey id": "survey2", "question id": "", "event": "submitted"},
                {"UTC time": "2026-01-01T10:00:12Z", "survey id": "survey1", "question id": "", "event": "submitted"},
            ])
            events, files = read_timing_events(raw, survey_ids={"survey1"})
            self.assertEqual(files.iloc[0]["embedded_survey_rows_removed"], 1)
            self.assertEqual(files.iloc[0]["submit_event_count"], 1)
            self.assertFalse(events["survey_id"].eq("survey2").any())

    def test_ambiguous_submit_anchor_is_not_forced(self) -> None:
        events = pd.DataFrame([
            {"beiwe_id": "p", "survey_id": "s", "event_time": pd.Timestamp("2026-01-01T10:00:00Z"), "event": "submitted", "question_id": "", "timing_file": "a"},
            {"beiwe_id": "p", "survey_id": "s", "event_time": pd.Timestamp("2026-01-01T10:00:04Z"), "event": "submitted", "question_id": "", "timing_file": "b"},
        ])
        answers = pd.DataFrame([{
            "beiwe_id": "p", "survey_id": "s", "instance_id": "i",
            "submitted_at_utc": "2026-01-01 10_00_02+00_00",
        }])
        matched = match_answer_submit_anchors(answers, events, tolerance_seconds=5)
        self.assertEqual(matched.iloc[0]["submit_anchor_status"], "ambiguous_answer_multiple_submit_events")
        self.assertTrue(pd.isna(matched.iloc[0]["chosen_submit_time"]))

    def test_duplicate_export_submit_markers_collapse_to_one_anchor(self) -> None:
        submit_time = pd.Timestamp("2026-01-01T10:00:00Z")
        events = pd.DataFrame([
            {"beiwe_id": "p", "survey_id": "s", "event_time": submit_time, "event": "submitted", "question_id": "", "timing_file": "a"},
            {"beiwe_id": "p", "survey_id": "s", "event_time": submit_time, "event": "submitted", "question_id": "", "timing_file": "a_2"},
        ])
        answers = pd.DataFrame([{
            "beiwe_id": "p", "survey_id": "s", "instance_id": "i",
            "submitted_at_utc": "2026-01-01 10_00_01+00_00",
        }])
        matched = match_answer_submit_anchors(answers, events, tolerance_seconds=5)
        self.assertEqual(matched.iloc[0]["submit_anchor_status"], "matched_submit_event")
        self.assertEqual(matched.iloc[0]["submit_candidate_count"], 1)
        self.assertEqual(matched.iloc[0]["submit_time_difference_seconds"], 1.0)

    def test_submit_outside_five_seconds_is_unmatched(self) -> None:
        events = pd.DataFrame([{
            "beiwe_id": "p", "survey_id": "s", "event_time": pd.Timestamp("2026-01-01T10:00:05.001Z"),
            "event": "submitted", "question_id": "", "timing_file": "a",
        }])
        answers = pd.DataFrame([{
            "beiwe_id": "p", "survey_id": "s", "instance_id": "i",
            "submitted_at_utc": "2026-01-01 10_00_00+00_00",
        }])
        matched = match_answer_submit_anchors(answers, events, tolerance_seconds=5)
        self.assertEqual(matched.iloc[0]["submit_anchor_status"], "no_matching_submit_event")


if __name__ == "__main__":
    unittest.main()
