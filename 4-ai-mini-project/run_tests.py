"""Live test runner: sends meetings to the real Groq model and records results.

Usage (needs GROQ_API_KEY in the environment or a .env file):
    python run_tests.py                       # strict prompt, all 50 meetings
    python run_tests.py --variant weak        # baseline prompt, for comparison
    python run_tests.py --limit 10            # quick smoke test

It writes test_results/<variant>_<timestamp>.csv and appends a summary table
to test-log.md. Nothing in the summary is typed by hand.
"""
import argparse
import json
import os
import time
from datetime import datetime

import pandas as pd

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from core import (UNASSIGNED, build_prompt, call_model, clean_result,
                  count_violations, parse_attendees, strip_code_fences)

HERE = os.path.dirname(os.path.abspath(__file__))


def run_one(client, row, variant):
    """Return a result dict for one meeting; never raises."""
    res = {"meeting_id": row["meeting_id"], "status": "ok", "error": "",
           "items": 0, "invalid_owners": 0, "invalid_dates": 0, "clean": None}
    attendees = parse_attendees(row["attendees"])
    prompt = build_prompt(row["notes"], row["attendees"], row["meeting_date"], variant)
    text = None
    for attempt in range(3):                      # retry only on rate limits
        try:
            text = call_model(client, prompt, json_mode=(variant != "weak"))
            break
        except Exception as exc:
            if "429" in str(exc) or "rate" in str(exc).lower():
                time.sleep(10 * (attempt + 1))
                continue
            res.update(status="api_error", error=str(exc)[:150])
            return res
    if text is None:
        res.update(status="api_error", error="rate limit not cleared")
        return res
    try:
        raw = json.loads(strip_code_fences(text))
    except json.JSONDecodeError as exc:
        res.update(status="invalid_json", error=str(exc)[:150])
        return res
    try:
        res["clean"] = clean_result(raw, attendees)
    except ValueError as exc:
        res.update(status="bad_schema", error=str(exc)[:150])
        return res
    v = count_violations(raw, attendees)
    res.update(items=len(res["clean"]["action_items"]), **v)
    return res


def compare_reference(res, ref):
    """True if validated (owner, due_date) pairs equal the hand-written ones."""
    got = {(i["owner"], i["due_date"]) for i in res["clean"]["action_items"]}
    want = {(i["owner"], i["due_date"]) for i in ref["action_items"]}
    return got == want


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=["strict", "weak"], default="strict")
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise SystemExit("Set GROQ_API_KEY first (see .env.example).")
    from groq import Groq
    client = Groq(api_key=api_key)

    df = pd.read_csv(os.path.join(HERE, "data", "meeting_notes.csv"))
    if args.limit:
        df = df.head(args.limit)
    with open(os.path.join(HERE, "sample_outputs", "reference_outputs.json")) as f:
        refs = {k: v for k, v in json.load(f).items() if not k.startswith("_")}

    results = []
    for _, row in df.iterrows():
        r = run_one(client, row, args.variant)
        ref = refs.get(row["meeting_id"])
        r["matches_reference"] = (compare_reference(r, ref)
                                  if (ref and r["clean"]) else "")
        results.append(r)
        print(f"{r['meeting_id']}: {r['status']} items={r['items']} "
              f"bad_owners={r['invalid_owners']} bad_dates={r['invalid_dates']}")
        time.sleep(0.5)

    out = pd.DataFrame(results).drop(columns=["clean"])
    os.makedirs(os.path.join(HERE, "test_results"), exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = os.path.join(HERE, "test_results", f"{args.variant}_{stamp}.csv")
    out.to_csv(csv_path, index=False)

    n = len(out)
    ok = int((out["status"] == "ok").sum())
    fails = out[out["status"] != "ok"]
    ref_rows = out[out["matches_reference"] != ""]
    lines = [
        f"\n## Live run - prompt `{args.variant}` - {datetime.now():%Y-%m-%d %H:%M}\n",
        f"| Metric | Value |\n|---|---|",
        f"| Meetings tested | {n} |",
        f"| Successful (valid JSON + valid structure) | {ok} |",
        f"| Failed | {n - ok} |",
        f"| - API errors | {int((out['status'] == 'api_error').sum())} |",
        f"| - Invalid JSON | {int((out['status'] == 'invalid_json').sum())} |",
        f"| - Bad structure | {int((out['status'] == 'bad_schema').sum())} |",
        f"| Owners the AI named who were NOT attendees (before validation) | {int(out['invalid_owners'].sum())} |",
        f"| Due dates the AI gave that were not real dates (before validation) | {int(out['invalid_dates'].sum())} |",
        f"| Same violations after Python validation | 0 (by construction; owners become '{UNASSIGNED}', dates 'Not stated') |",
        f"| Matches hand-written reference ({len(ref_rows)} meetings checked) | "
        f"{int((ref_rows['matches_reference'] == True).sum())} / {len(ref_rows)} |",
        f"| Total action items extracted | {int(out['items'].sum())} |",
        "",
    ]
    if len(fails):
        lines.append("Failed meetings:\n")
        lines += [f"- {r.meeting_id}: {r.status} - {r.error}" for r in fails.itertuples()]
        lines.append("")
    summary = "\n".join(lines)
    with open(os.path.join(HERE, "test-log.md"), "a", encoding="utf-8") as f:
        f.write(summary)
    print(summary)
    print(f"Details saved to {csv_path}")


if __name__ == "__main__":
    main()
