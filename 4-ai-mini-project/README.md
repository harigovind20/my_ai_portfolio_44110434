# AI Meeting Notes Action Item Extractor

**Live demo:** https://myaiportfolio44110434-camvvkaxaxbubngu4erv7y.streamlit.app/
**Type:** Individual AI mini-project (T.I.M.E. Generative AI module)

## 1. Problem (one line)
Project teams keep meeting notes as raw text, so tasks, owners, deadlines and open questions get missed; this tool turns the notes into a structured action tracker without letting the AI guess details that were never stated.

## 2. Solution - what the AI does, step by step
1. The user uploads `meeting_notes.csv` (or ticks "Use project sample dataset"). Columns are validated: `meeting_id, meeting_date, team, attendees, notes`. Empty or wrong files give a clear error.
2. Pandas filters meetings by date range and shows counts and a meetings-per-team chart.
3. For each selected meeting, Python builds a prompt (see `prompts.md`) containing the notes, the attendee list and the meeting date, and sends it to Groq model `openai/gpt-oss-20b` in JSON mode.
4. The model returns JSON: a 3-line summary, action items (task, owner, deadline, priority) and unanswered questions.
5. **Python verifies the AI's answer** (`core.py`):
   - owner must be a listed attendee, otherwise `Unassigned`;
   - due date must be a real `YYYY-MM-DD` date (checked with `datetime`), otherwise `Not stated`;
   - priority must be High / Medium / Low, otherwise `Medium`;
   - invalid JSON is retried once, then reported as a failure for that meeting.
6. All items are combined into one tracker that can be filtered by owner and due date and downloaded as CSV.

## 3. Files
| File | Purpose |
|---|---|
| `app.py` | Streamlit interface |
| `core.py` | Prompts, model call, validators (no Streamlit, so it is testable) |
| `test_core.py` | 16 offline unit tests for the validators and pipeline |
| `run_tests.py` | Live test runner: calls the real model on all 50 meetings and writes the results table |
| `data/meeting_notes.csv` | 50 synthetic meetings, 7 teams, dates 2026-09-01 to 2026-10-28 |
| `sample_outputs/reference_outputs.json` | Hand-written expected answers for M001-M003 |
| `prompts.md` | Every prompt used, with the reasoning behind it |
| `test-log.md` | Test results, failures and the improvement experiment |
| `responsible-ai.md` | Hallucination, privacy and other risks, and the checks applied |
| `docs/` | Original project documentation PDF and working-flow diagram |

## 4. Run it yourself
```bash
pip install -r requirements.txt
cp .env.example .env          # then put your own Groq key in .env
streamlit run app.py          # tick "Use project sample dataset"
python test_core.py           # offline tests, no key needed
python run_tests.py           # live tests (uses your Groq key)
```
On Streamlit Cloud, add `GROQ_API_KEY` under *App settings -> Secrets*. The key is never stored in the code (`.env` and `secrets.toml` are in `.gitignore`).

## 5. Sample input and output
Input (`M002`, Testing team):
> The login regression suite passed except for password reset on Safari. Rohan will reproduce the Safari issue and attach browser logs by 2026-09-04. Meera will rerun the full login suite after the fix. The team has not decided whether older browser versions need support.

Expected output (hand-written reference, see `sample_outputs/reference_outputs.json`):

| Task | Owner | Due date | Priority |
|---|---|---|---|
| Reproduce the Safari issue and attach browser logs | Rohan Das | 2026-09-04 | Medium |
| Rerun the full login suite after the fix | Meera Nair | Not stated | Medium |

Open question: *Do older browser versions need support?*

Screenshots of the running app: see `docs/screenshots/` (add yours there).

## 6. My contribution
Defined the problem and the validation rules, generated and checked the dataset, wrote and refined the prompts, built and deployed the app with AI assistance, and tested and documented it. AI-generated code is identified in `../2-ai-coding/`.
