# AI-made summary: the Meeting Notes Action Item Extractor

*Made with an AI assistant from my project files (README, code, dataset, test log).*

## Summary
Teams write meeting notes as free text, so tasks, owners and deadlines get lost. My project is a Streamlit web app that reads a CSV of meeting notes (50 synthetic meetings from 7 teams), sends each meeting to the Groq model `openai/gpt-oss-20b`, and receives a 3-line summary, a list of action items and any unanswered questions as JSON.

The key idea is that the AI proposes and Python verifies: an owner must be one of the listed attendees (otherwise "Unassigned"), and a due date must be a real calendar date (otherwise "Not stated"). Results are merged into one action tracker that can be filtered by owner and due date and downloaded as CSV.

The validators are covered by 16 offline unit tests, and a test runner can measure the real model on all 50 meetings. The main risks are invented owners or dates, invalid JSON and privacy of real meeting notes; the project handles them with validation, a retry, visible per-meeting errors and synthetic data only.

## What I verified
| Claim in the summary | How I checked it | Result |
|---|---|---|
| 50 meetings, 7 teams | Counted rows and unique teams with Pandas | Correct |
| Model is `openai/gpt-oss-20b` | Read `MODEL` in `4-ai-mini-project/core.py` | Correct |
| Owner / date rules | Read `match_owner` and `validate_due_date`; unit tests cover them | Correct |
| 16 offline unit tests | Ran `python test_core.py` | 16 passed |
| CSV download and filters exist | Ran the app headlessly with a mocked AI reply | Worked, 0 exceptions |
| Real-model accuracy | **Not claimed**; I wrote no accuracy number because the live run is recorded separately in `test-log.md` | n/a |
