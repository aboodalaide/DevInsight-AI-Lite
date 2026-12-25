import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from processor import IssueProcessor
from validator import ValidationError


VALID_RECORDS = [
    {"id": 1, "title": "Login page not working", "priority": "High", "status": "Open"},
    {"id": 2, "title": "Button color incorrect", "priority": "Low", "status": "Closed"},
    {"id": 3, "title": "Database connection failed", "priority": "Critical", "status": "Open"},
]


class IssueProcessorTests(unittest.TestCase):
    def setUp(self):
        self.processor = IssueProcessor(VALID_RECORDS)

    def test_loads_valid_records(self):
        self.assertEqual(len(self.processor.issues), 3)

    def test_search_by_id(self):
        self.assertEqual(self.processor.search_by_id(2).title, "Button color incorrect")

    def test_search_by_title(self):
        self.assertEqual(len(self.processor.search_by_title("LOGIN")), 1)

    def test_sort_by_priority(self):
        result = self.processor.sort_issues("priority")
        self.assertEqual(result[0].priority, "Critical")

    def test_summary(self):
        summary = self.processor.summary()
        self.assertEqual(summary["total"], 3)
        self.assertEqual(summary["by_status"]["Open"], 2)

    def test_rejects_duplicate_id(self):
        with self.assertRaises(ValidationError):
            self.processor.add_issue(VALID_RECORDS[0])

    def test_rejects_missing_title(self):
        bad = {"id": 4, "priority": "High", "status": "Open"}
        with self.assertRaises(ValidationError):
            self.processor.add_issue(bad)

    def test_rejects_invalid_priority(self):
        bad = {"id": 4, "title": "Example", "priority": "Urgent", "status": "Open"}
        with self.assertRaises(ValidationError):
            self.processor.add_issue(bad)

    def test_empty_processor(self):
        empty = IssueProcessor()
        self.assertEqual(empty.summary()["total"], 0)
        self.assertEqual(empty.search_by_title("anything"), [])


if __name__ == "__main__":
    unittest.main()
