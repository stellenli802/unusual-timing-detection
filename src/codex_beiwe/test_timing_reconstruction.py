from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pandas as pd

from codex_beiwe.timing_reconstruction import reconstruct_submission_timings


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


if __name__ == "__main__":
    unittest.main()
