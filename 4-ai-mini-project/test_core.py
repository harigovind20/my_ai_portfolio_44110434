"""Offline unit tests for the validators. No API key or internet needed.

Run:  python test_core.py
The 'model outputs' below are SIMULATED, written to contain the kinds of
mistakes an LLM can make (invented owner, relative date, impossible date).
"""
import json
import unittest

from core import (NOT_STATED, UNASSIGNED, clean_result, count_violations,
                  extract_meeting_details, match_owner, normalize_priority,
                  normalize_summary, parse_attendees, validate_due_date)

ATT = parse_attendees("Aarav Menon; Priya Shah; Karthik Rao; Neha Iyer")


class OwnerTests(unittest.TestCase):
    def test_full_name_any_case(self):
        self.assertEqual(match_owner("priya shah", ATT), "Priya Shah")

    def test_first_name_expands(self):
        self.assertEqual(match_owner("Karthik", ATT), "Karthik Rao")

    def test_invented_person_rejected(self):
        self.assertEqual(match_owner("Rahul Mehta", ATT), UNASSIGNED)

    def test_group_rejected(self):
        self.assertEqual(match_owner("the team", ATT), UNASSIGNED)

    def test_empty_and_none(self):
        for v in ("", None, "None", "Unassigned", 42):
            self.assertEqual(match_owner(v, ATT), UNASSIGNED)

    def test_ambiguous_first_name(self):
        att = ["Priya Shah", "Priya Nair"]
        self.assertEqual(match_owner("Priya", att), UNASSIGNED)


class DateTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate_due_date("2026-09-05"), "2026-09-05")

    def test_impossible_date(self):
        self.assertEqual(validate_due_date("2026-02-30"), NOT_STATED)

    def test_relative_and_text(self):
        for v in ("next Friday", "tomorrow", "05/09/2026", "Not specified", "", None):
            self.assertEqual(validate_due_date(v), NOT_STATED)


class CleanTests(unittest.TestCase):
    RAW = {
        "summary": "Sprint planning. Filter work agreed. Export undecided. Extra line.",
        "action_items": [
            {"task": "Finish filter", "owner": "Priya", "deadline": "2026-09-05", "priority": "high"},
            {"task": "Call client", "owner": "Rahul Mehta", "deadline": "next Friday", "priority": "urgent"},
            {"task": "Fix flicker", "owner": "Neha Iyer", "deadline": "2026-13-01", "priority": "Low"},
            {"task": "   ", "owner": "Aarav Menon", "deadline": "", "priority": "Low"},
        ],
        "unanswered_questions": ["Add export?", ""],
    }

    def test_violations_counted_on_raw(self):
        v = count_violations(self.RAW, ATT)
        self.assertEqual(v, {"invalid_owners": 1, "invalid_dates": 2})

    def test_clean_output_is_always_valid(self):
        out = clean_result(self.RAW, ATT)
        self.assertEqual(len(out["action_items"]), 3)       # blank task dropped
        self.assertEqual(len(out["summary"]), 3)             # trimmed to 3 lines
        for item in out["action_items"]:
            self.assertTrue(item["owner"] in ATT or item["owner"] == UNASSIGNED)
            self.assertTrue(item["due_date"] == NOT_STATED or len(item["due_date"]) == 10)
        self.assertEqual(out["action_items"][0]["priority"], "High")
        self.assertEqual(out["action_items"][1]["priority"], "Medium")
        self.assertEqual(out["unanswered_questions"], ["Add export?"])

    def test_bad_structure_raises(self):
        for bad in ([], "text", {"summary": "x"}, {"action_items": "no"}):
            with self.assertRaises(ValueError):
                clean_result(bad, ATT)

    def test_priority_and_summary_helpers(self):
        self.assertEqual(normalize_priority("MEDIUM"), "Medium")
        self.assertEqual(normalize_summary(["a", "", "b"]), ["a", "b"])


class FakeClient:
    """Mimics groq.Groq().chat.completions.create with canned replies."""
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = 0
        outer = self
        class _C:
            def create(self, **kw):
                outer.calls += 1
                text = outer.replies.pop(0)
                msg = type("M", (), {"content": text})
                return type("R", (), {"choices": [type("Ch", (), {"message": msg})]})
        self.chat = type("Chat", (), {"completions": _C()})


ROW = {"meeting_id": "M001", "meeting_date": "2026-09-01", "team": "Development",
       "attendees": "Aarav Menon; Priya Shah; Karthik Rao; Neha Iyer", "notes": "n"}


class PipelineTests(unittest.TestCase):
    def test_fenced_json_is_accepted(self):
        good = "```json\n" + json.dumps(CleanTests.RAW) + "\n```"
        out = extract_meeting_details(FakeClient([good]), ROW)
        self.assertEqual(len(out["clean"]["action_items"]), 3)

    def test_retry_recovers_from_invalid_json(self):
        client = FakeClient(["not json", json.dumps(CleanTests.RAW)])
        out = extract_meeting_details(client, ROW, retries=1)
        self.assertEqual(client.calls, 2)
        self.assertIn("clean", out)

    def test_invalid_json_after_retries_raises(self):
        with self.assertRaises(json.JSONDecodeError):
            extract_meeting_details(FakeClient(["x", "y"]), ROW, retries=1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
