# AI-made slide outline: mini-project demo (8 slides, about 6 minutes)

*Generated with an AI assistant from my project files and edited by me.*

| # | Slide title | Content (bullets) | Speaker note |
|---|---|---|---|
| 1 | Meeting Notes Action Item Extractor | Name, course, GitHub link | One sentence on what it does |
| 2 | The problem | Raw notes hide tasks, owners and deadlines; reading many meetings by hand is slow and error-prone | Mention missed follow-ups |
| 3 | The solution workflow | CSV -> validate -> Groq `openai/gpt-oss-20b` (JSON) -> Python checks -> combined tracker -> CSV download | Show the diagram in `docs/working_flow.png` |
| 4 | Live demo | Upload sample data, analyse one meeting (e.g. M002), then all meetings; filter by owner; download CSV | Use a real input and show the useful output |
| 5 | The prompt | Attendee list given, "owner must be an attendee", "date only if explicit", "do not invent", JSON only | Explain why each rule exists |
| 6 | Testing | 50 meetings; success / failure counts; failure reasons - **insert numbers from `test-log.md` section D** | Do not present numbers that are not in the log |
| 7 | Improvement and responsible AI | Change: validation of owners and dates; before / after counts from `run_tests.py`; risks: invented owners, wrong dates, privacy | If the change did not help, say so |
| 8 | What I learned | AI code needs testing in a clean environment (secrets bug); AI proposes, code verifies; next steps: audio notes, email reminders | Mention my individual contribution |

## What I verified
| Item | Check | Result |
|---|---|---|
| Workflow on slide 3 | Compared with `core.py` and `app.py` | Matches the code |
| Demo meeting M002 | Read the note in the CSV | Exists; has one dated and one undated task and one open question |
| Slide 6 numbers | Left as a blank to fill | The live test results are produced by `python run_tests.py`, so I did not type any |
| Learning points | Secrets bug reproduced with `2-ai-coding/reproduce_bug.py` | True |
