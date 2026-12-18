# Responsible AI: risks and checks

| Risk | Example in this project | Check applied |
|---|---|---|
| **Invented owner** | AI names someone who was not in the meeting | Owner must match the attendee list, else `Unassigned` (`match_owner`) |
| **Invented / impossible date** | "next Friday" turned into a guessed date; `2026-02-30` | Only real `YYYY-MM-DD` dates pass (`validate_due_date`), else `Not stated` |
| **Invented tasks** | A topic that was only discussed becomes a task | Prompt forbids it; the 3 hand-written references let me compare |
| **Invalid output format** | Markdown or prose instead of JSON | JSON mode, fence stripping, one retry, then a visible per-meeting error |
| **Silent failure** | A meeting is skipped and nobody notices | Failed meetings are counted and shown in red; the validation counters show how many owners/dates were corrected |
| **Privacy** | Real meeting notes can contain names, client data, salaries | Notes are sent to a third-party API (Groq). The project uses **synthetic** data only; real confidential notes should not be uploaded without permission |
| **Secrets** | API key committed to GitHub | Key read from secrets/env only; `.env` and `secrets.toml` are git-ignored; I searched the repository history and found no key |
| **Over-trust** | People treat the tracker as truth | The tool is an assistant: a human should check every row before acting on it |

## Limits I know about
- Validation proves an owner is *an attendee*, not that they were the *right* attendee.
- Names are matched by full name or a unique first name; two attendees sharing a first name become `Unassigned` on purpose.
- Relative deadlines are not converted, so some real deadlines appear as `Not stated`.
- Only English, synthetic notes were tested.
- The 50 sample notes are short (270-389 characters each), so results on long, messy real notes may be worse.
