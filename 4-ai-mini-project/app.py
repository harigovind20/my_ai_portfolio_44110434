"""Meeting Notes Action Item Extractor (Streamlit + Groq + Pandas)."""
import os

import pandas as pd
import streamlit as st

try:                                    # optional: load a local .env file
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from core import extract_meeting_details, tracker_rows

REQUIRED_COLUMNS = ["meeting_id", "meeting_date", "team", "attendees", "notes"]
SAMPLE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "data", "meeting_notes.csv")

st.set_page_config(page_title="Meeting Notes Action Item Extractor",
                   page_icon="📝", layout="wide")


def get_api_key():
    """Read the key from Streamlit secrets or the environment.

    st.secrets raises an error when no secrets.toml exists (e.g. on a laptop),
    so the lookup is wrapped in try/except and falls back to the environment.
    """
    try:
        key = st.secrets.get("GROQ_API_KEY")
    except Exception:
        key = None
    return key or os.getenv("GROQ_API_KEY")


@st.cache_resource
def get_client(api_key):
    from groq import Groq
    return Groq(api_key=api_key)


st.title("📝 Meeting Notes Action Item Extractor")
st.write("Upload meeting notes and extract action items, owners, deadlines, "
         "3-line summaries and open questions into one action tracker.")
st.divider()

api_key = get_api_key()
if not api_key:
    st.error("Groq API key not found. Add GROQ_API_KEY to .streamlit/secrets.toml, "
             "a .env file, or the environment.")
    st.stop()
client = get_client(api_key)

# ------------------------------------------------------------ 1. upload
st.subheader("1. Upload Meeting Notes")
uploaded_file = st.file_uploader("Choose your meeting_notes.csv file", type=["csv"])
use_sample = st.checkbox("Use project sample dataset automatically")

df = None
if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as exc:
        st.error(f"Unable to read CSV: {exc}")
elif use_sample:
    if os.path.exists(SAMPLE_PATH):
        df = pd.read_csv(SAMPLE_PATH)
    else:
        st.error("Sample dataset not found in the data folder.")

if df is None:
    st.info("Please upload your meeting_notes.csv file to begin.")
    st.stop()
if df.empty:
    st.error("The uploaded CSV is empty.")
    st.stop()
missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
if missing:
    st.error(f"Missing required columns: {missing}")
    st.stop()

df["meeting_date"] = pd.to_datetime(df["meeting_date"], errors="coerce")
if df["meeting_date"].isna().any():
    st.warning("Some meeting dates are not valid and those rows were dropped.")
    df = df.dropna(subset=["meeting_date"])
st.success("Dataset uploaded and validated successfully!")

# ---------------------------------------------- 2-4. preview, stats, filter
st.subheader("2. Filter by Date Range")
min_d, max_d = df["meeting_date"].min().date(), df["meeting_date"].max().date()
picked = st.date_input("Meeting dates", value=(min_d, max_d),
                       min_value=min_d, max_value=max_d)
if isinstance(picked, tuple) and len(picked) == 2:
    start, end = picked
else:
    start = end = picked[0] if isinstance(picked, tuple) else picked
view = df[(df["meeting_date"].dt.date >= start) & (df["meeting_date"].dt.date <= end)]

st.dataframe(view.assign(meeting_date=view["meeting_date"].dt.strftime("%Y-%m-%d")))

st.subheader("3. Meeting Statistics")
c1, c2, c3 = st.columns(3)
c1.metric("Total Meetings", len(view))
c2.metric("Total Teams", view["team"].nunique())
c3.metric("Distinct Dates", view["meeting_date"].nunique())

st.subheader("4. Meetings by Team")
st.bar_chart(view["team"].value_counts())

# ------------------------------------------------------------ 5. analyse
st.subheader("5. Analyze Meeting Notes")
if "results" not in st.session_state:
    st.session_state["results"] = {}
results = st.session_state["results"]

if view.empty:
    st.info("No meetings in the selected date range.")
    st.stop()

scope = st.radio("What should be analysed?",
                 ["One meeting", "All meetings in the selected date range"],
                 horizontal=True)
if scope == "One meeting":
    chosen = st.selectbox("Select a Meeting", view["meeting_id"].astype(str).tolist())
    targets = view[view["meeting_id"].astype(str) == chosen]
    with st.expander("View Meeting Notes"):
        st.write(targets.iloc[0]["notes"])
else:
    targets = view
    st.caption(f"{len(targets)} meetings will be sent to the AI, one request each.")

if st.button("Extract Meeting Details", type="primary"):
    progress = st.progress(0.0)
    for i, (_, row) in enumerate(targets.iterrows(), start=1):
        row = row.copy()
        row["meeting_date"] = row["meeting_date"].strftime("%Y-%m-%d")
        key = str(row["meeting_id"])
        try:
            out = extract_meeting_details(client, row)
            results[key] = {"row": row.to_dict(), **out}
        except Exception as exc:                     # API or invalid-JSON error
            kind = "invalid AI output" if "JSON" in type(exc).__name__ or \
                isinstance(exc, ValueError) else "API error"
            results[key] = {"row": row.to_dict(), "error": f"{kind}: {exc}"}
        progress.progress(i / len(targets))
    progress.empty()

done = {k: v for k, v in results.items() if "clean" in v}
failed = {k: v for k, v in results.items() if "error" in v}
if not results:
    st.info("Press the button to analyse the selected meeting(s).")
    st.stop()

# ---------------------------------------------------- 6. summaries
st.subheader("6. Meeting Summaries and Open Questions")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Meetings analysed", len(done))
m2.metric("Failed", len(failed))
m3.metric("Owners corrected by validation",
          sum(v["violations"]["invalid_owners"] for v in done.values()))
m4.metric("Dates corrected by validation",
          sum(v["violations"]["invalid_dates"] for v in done.values()))

for key, v in failed.items():
    st.error(f"{key}: {v['error']}")
for key, v in done.items():
    with st.expander(f"{key} - {v['row']['team']} ({v['row']['meeting_date']})"):
        for line in v["clean"]["summary"]:
            st.write("- " + line)
        st.markdown("**Open questions**")
        qs = v["clean"]["unanswered_questions"]
        if qs:
            for q in qs:
                st.write("- " + q)
        else:
            st.caption("None found.")

# ---------------------------------------------------- 7. tracker
st.subheader("7. Combined Action Tracker")
rows = [r for v in done.values() for r in tracker_rows(v["row"], v["clean"])]
if not rows:
    st.info("No action items found in the analysed meetings.")
    st.stop()

tracker = pd.DataFrame(rows)
f1, f2 = st.columns(2)
owners = f1.multiselect("Filter by owner", sorted(tracker["owner"].unique()))
due_choice = f2.selectbox("Filter by due date",
                          ["All", "Has a due date", "Not stated", "Due on or before..."])
if owners:
    tracker = tracker[tracker["owner"].isin(owners)]
if due_choice == "Has a due date":
    tracker = tracker[tracker["due_date"] != "Not stated"]
elif due_choice == "Not stated":
    tracker = tracker[tracker["due_date"] == "Not stated"]
elif due_choice == "Due on or before...":
    limit = st.date_input("Due on or before", value=max_d)
    parsed = pd.to_datetime(tracker["due_date"], errors="coerce")
    tracker = tracker[parsed.dt.date <= limit]

st.metric("Action items shown", len(tracker))
st.dataframe(tracker, hide_index=True)
st.download_button("Download tracker as CSV",
                   tracker.to_csv(index=False).encode("utf-8"),
                   file_name="action_tracker.csv", mime="text/csv")
