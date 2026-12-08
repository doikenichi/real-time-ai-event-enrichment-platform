"""Run with: python3 -m unittest discover -s scripts/tests"""

import shutil
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import labdata  # noqa: E402

REAL = Path(__file__).resolve().parents[2] / ".lab" / "data"


class LabDataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp())
        shutil.copy(REAL / "datapackage.json", self.dir)
        shutil.copytree(REAL / "schemas", self.dir / "schemas")
        self.tables = labdata.load_package(self.dir)
        for table in self.tables.values():  # empty tables: just the header
            table.path.write_text(",".join(table.field_names) + "\n")

    def tearDown(self) -> None:
        shutil.rmtree(self.dir)

    def add(self, name: str, *rows: dict[str, str]) -> list[labdata.Problem]:
        return labdata.append(self.tables, name, rows)

    def messages(self, problems: list[labdata.Problem]) -> str:
        return "\n".join(map(str, problems))

    def item(self, item_id: str, topic_id: str, given_at: str) -> dict[str, str]:
        return {
            "item_id": item_id, "day": item_id[1:4].lstrip("0"), "given_at": given_at,
            "given_by": "scheduled-run", "part": "review", "source": "lab",
            "topic_id": topic_id, "topic": topic_id.replace("-", " "), "prompt": "why?",
        }

    def test_the_real_data_is_valid(self) -> None:
        self.assertEqual(self.messages(labdata.validate(labdata.load_package(REAL))), "")

    def test_a_valid_session_is_appended(self) -> None:
        problems = self.add("sessions", {"day": "4", "started_at": "2026-12-03T01:00:00Z",
                                         "stopped_at": "2026-12-03T01:40:00Z", "minutes": "40", "closed_by": "stop"})
        self.assertEqual(problems, [])
        self.assertEqual(labdata.timer_minutes(self.tables, 4), 40.0)

    def test_a_session_cannot_stop_before_it_starts(self) -> None:
        problems = self.add("sessions", {"day": "4", "started_at": "2026-12-03T02:00:00Z",
                                         "stopped_at": "2026-12-03T01:00:00Z", "minutes": "0", "closed_by": "stop"})
        self.assertIn("stopped_at is before started_at", self.messages(problems))

    def test_a_rejected_row_leaves_the_file_unchanged(self) -> None:
        before = self.tables["sessions"].path.read_text()
        self.add("sessions", {"day": "four"})
        self.assertEqual(self.tables["sessions"].path.read_text(), before)

    def test_a_date_and_time_needs_a_time_zone(self) -> None:
        problems = self.add("answer_sheets", {"day": "4", "opened_at": "2026-12-03T01:00:00", "sheet": "a"})
        self.assertIn("needs a time zone", self.messages(problems))

    def test_required_fields_are_reported_with_their_line(self) -> None:
        problems = self.add("answer_sheets", {"day": "4", "opened_at": "2026-12-03T01:00:00Z"})
        self.assertIn("answer_sheets.csv, line 2, sheet: is required", self.messages(problems))

    def test_values_outside_the_scale_are_rejected(self) -> None:
        problems = self.add("feedback", {"day": "4", "challenge": "A", "status": "done", "difficulty": "7"})
        self.assertIn("7 is above the maximum 5", self.messages(problems))

    def test_values_outside_the_list_are_rejected(self) -> None:
        problems = self.add("feedback", {"day": "4", "challenge": "A", "status": "finished"})
        self.assertIn("'finished' is not one of", self.messages(problems))

    def test_a_challenge_row_needs_a_status(self) -> None:
        problems = self.add("feedback", {"day": "4", "challenge": "A", "minutes": "30"})
        self.assertIn("needs a status", self.messages(problems))

    def test_day_fields_belong_on_the_day_row(self) -> None:
        self.assertEqual(self.add("feedback", {"day": "4", "challenge": "day", "energy": "ok"}), [])
        problems = self.add("feedback", {"day": "4", "challenge": "B", "status": "done", "energy": "low"})
        self.assertIn("energy belong on the day row", self.messages(problems))

    def test_patterns_must_match_the_whole_value(self) -> None:
        problems = self.add("answer_sheets", {"day": "4", "opened_at": "2026-12-03T01:00:00Z", "sheet": "a; rm -rf"})
        self.assertIn("doesn't match the pattern", self.messages(problems))

    def test_a_wrong_header_is_reported(self) -> None:
        self.tables["pace"].path.write_text("day,challenge\n")
        self.assertIn("the header must be", self.messages(labdata.validate(self.tables)))

    def test_duplicate_primary_keys_are_rejected(self) -> None:
        row = {"day": "4", "opened_at": "2026-12-03T01:00:00Z", "sheet": "a"}
        self.assertEqual(self.add("answer_sheets", row), [])
        self.assertIn("same day, opened_at, sheet as line 2", self.messages(self.add("answer_sheets", row)))

    def test_a_table_merged_twice_reads_each_row_once(self) -> None:
        # Day 004: a CRLF copy of pace.csv was union-merged with the LF one, so the file
        # holds a second header and the same rows again. Nothing is removed from the file;
        # the reader skips the repeated header and the rows it repeats.
        row = {"day": "4", "opened_at": "2026-12-03T01:00:00Z", "sheet": "a"}
        self.assertEqual(self.add("answer_sheets", row), [])
        path = self.tables["answer_sheets"].path
        path.write_text(path.read_text() * 2)
        self.assertEqual(labdata.validate(self.tables), [])
        self.assertEqual(len(labdata.typed_rows(self.tables["answer_sheets"])), 1)

    def test_a_result_must_belong_to_a_known_item(self) -> None:
        problems = self.add("warmup_results", {"item_id": "d004-q9", "result": "missed"})
        self.assertIn("isn't in warmup_items.csv", self.messages(problems))

    def test_rows_may_only_be_appended(self) -> None:
        self.add("answer_sheets", {"day": "4", "opened_at": "2026-12-03T01:00:00Z", "sheet": "a"})
        base = {t.path: t.path.read_text() for t in self.tables.values()}
        self.add("answer_sheets", {"day": "4", "opened_at": "2026-12-03T02:00:00Z", "sheet": "b"})
        self.assertEqual(labdata.validate(self.tables, base.get), [])
        path = self.tables["answer_sheets"].path
        path.write_text(path.read_text().replace("sheet\n4,2026-12-03T01:00:00Z,a\n", "sheet\n"))
        self.assertIn("only append new rows", self.messages(labdata.validate(self.tables, base.get)))

    def test_a_missed_topic_is_due_the_next_day(self) -> None:
        self.add("warmup_items", self.item("d004-q1", "pytest-parametrize", "2026-12-03T01:00:00Z"))
        self.add("warmup_results", {"item_id": "d004-q1", "result": "missed"})
        self.assertEqual([t["topic_id"] for t in labdata.due(self.tables, date(2026, 12, 4))], ["pytest-parametrize"])

    def test_a_correct_answer_waits_longer_each_time(self) -> None:
        self.add("warmup_items", self.item("d004-q1", "problem-details", "2026-12-03T01:00:00Z"),
                 self.item("d007-q2", "problem-details", "2026-12-06T01:00:00Z"))
        self.add("warmup_results", {"item_id": "d004-q1", "result": "correct"},
                 {"item_id": "d007-q2", "result": "correct"})
        self.assertEqual(labdata.due(self.tables, date(2026, 12, 12)), [])  # level 2: 7 days after Dec 6
        self.assertEqual(len(labdata.due(self.tables, date(2026, 12, 13))), 1)

    def test_quick_results_fill_the_rest(self) -> None:
        self.add("warmup_items", self.item("d004-q1", "a", "2026-12-03T01:00:00Z"),
                 self.item("d004-q2", "b", "2026-12-03T01:00:00Z"), self.item("d004-f1", "c", "2026-12-03T01:00:00Z"))
        rows = labdata.warmup_results(self.tables, 4, ["missed", "q2", "correct", "rest"])
        self.assertEqual({r["item_id"]: r["result"] for r in rows},
                         {"d004-q2": "missed", "d004-q1": "correct", "d004-f1": "correct"})

    def test_the_pace_factor_uses_the_latest_row_per_challenge(self) -> None:
        common = {"day": "4", "expert_minutes": "10"}
        self.add("pace", common | {"challenge": "A", "recorded_at": "2026-12-03T00:00:00Z"},
                 common | {"challenge": "A", "recorded_at": "2026-12-04T00:00:00Z", "actual_minutes": "30"},
                 common | {"challenge": "B", "recorded_at": "2026-12-04T00:00:00Z", "actual_minutes": "50"})
        self.assertEqual(labdata.pace(self.tables), {"by_day": {4: 4.0}, "plan_with": 4.0})


if __name__ == "__main__":
    unittest.main()
