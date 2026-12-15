import json
import re
from groq import Groq
import streamlit as st
import pandas as pd
import os

# Connect to Groq AI
api_key = st.secrets.get("GROQ_API_KEY") or os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Groq API key not found. Please configure your secrets.")
    st.stop()

client = Groq(api_key=api_key)


# Function to process meeting notes using Groq AI
def extract_meeting_details(meeting_notes):

    prompt = f"""
    You are an AI meeting assistant.

    Analyze the following meeting notes:

    {meeting_notes}

    Extract the following information:
    1. Meeting Summary
    2. Action Items
    3. Task Owners
    4. Deadlines
    5. Priority
    6. Unanswered Questions

    Return ONLY valid JSON.
    Do not include Markdown code blocks or explanations.

    Use this structure:
    {{
        "summary": "",
        "action_items": [
            {{
                "task": "",
                "owner": "",
                "deadline": "Not specified",
                "priority": "Medium"
            }}
        ],
        "unanswered_questions": []
    }}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        response_format={"type": "json_object"}
    )

    result = response.choices[0].message.content

    json.loads(result)

    return result


# Page configuration
st.set_page_config(
    page_title="Meeting Notes Action Item Extractor",
    page_icon="📝",
    layout="wide"
)

# Application title
st.title("📝 Meeting Notes Action Item Extractor")

st.write(
    "Upload your meeting notes and automatically extract "
    "action items, task owners, deadlines and summaries."
)

st.divider()

# Required CSV columns
REQUIRED_COLUMNS = [
    "meeting_id",
    "meeting_date",
    "team",
    "attendees",
    "notes"
]

# Dataset upload
st.subheader("1. Upload Meeting Notes")

uploaded_file = st.file_uploader(
    "Choose your meeting_notes.csv file",
    type=["csv"]
)

# Option to load sample dataset
use_sample = st.checkbox(
    "Use project sample dataset automatically"
)

df = None

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.error(f"Unable to read CSV: {e}")

elif use_sample:
    # Look for the data folder next to app.py
    sample_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "data",
        "meeting_notes.csv"
    )

    if os.path.exists(sample_path):
        try:
            df = pd.read_csv(sample_path)
        except Exception as e:
            st.error(f"Unable to read sample CSV: {e}")
    else:
        st.error("Sample dataset not found in data folder.")

# Validate dataset
if df is not None:

    if df.empty:
        st.error("The uploaded CSV is empty.")

    elif not all(column in df.columns for column in REQUIRED_COLUMNS):
        missing = [
            column for column in REQUIRED_COLUMNS
            if column not in df.columns
        ]

        st.error(f"Missing required columns: {missing}")

    else:
        st.success("Dataset uploaded and validated successfully!")

        st.subheader("2. Dataset Preview")

        st.dataframe(df, use_container_width=True)

        st.subheader("3. Meeting Statistics")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Meetings", len(df))

        with col2:
            st.metric("Total Teams", df["team"].nunique())

        with col3:
            st.metric(
                "Date Range",
                f"{df['meeting_date'].nunique()} dates"
            )

        st.subheader("4. Meetings by Team")

        team_counts = df["team"].value_counts()

        st.bar_chart(team_counts)

else:
    st.info("Please upload your meeting_notes.csv file to begin.")

# Analyze Selected Meeting Using Groq AI
st.subheader("5. Analyze Meeting Notes")

if df is not None and not df.empty and all(
    column in df.columns for column in REQUIRED_COLUMNS
):

    meeting_options = df["meeting_id"].astype(str).tolist()

    selected_meeting = st.selectbox(
        "Select a Meeting",
        meeting_options
    )

    selected_row = df[
        df["meeting_id"].astype(str) == selected_meeting
    ].iloc[0]

    st.write("**Meeting Date:**", selected_row["meeting_date"])
    st.write("**Team:**", selected_row["team"])
    st.write("**Attendees:**", selected_row["attendees"])

    meeting_notes = str(selected_row["notes"])

    with st.expander("View Meeting Notes"):
        st.write(meeting_notes)

    if st.button("Extract Meeting Details"):

        if not meeting_notes.strip():
            st.warning("Meeting notes are empty.")

        else:
            with st.spinner("Analyzing meeting notes..."):

                try:
                    result = extract_meeting_details(meeting_notes)
                    data = json.loads(result)

                    st.success("Meeting analysis completed!")

                    st.header("Meeting Summary")
                    st.info(data["summary"])

                    st.header("Action Items")

                    tasks = data["action_items"]

                    st.metric("Total Action Items", len(tasks))

                    if tasks:
                        task_df = pd.DataFrame(tasks)
                        st.dataframe(
                            task_df,
                            use_container_width=True
                        )
                    else:
                        st.info("No action items found.")

                    st.header("Unanswered Questions")

                    questions = data["unanswered_questions"]

                    if questions:
                        for question in questions:
                            st.write("- ", question)
                    else:
                        st.info("No unanswered questions found.")

                except json.JSONDecodeError:
                    st.error("AI returned an invalid JSON response.")

                except Exception as e:
                    st.error(f"Error: {e}")

else:
    st.info("Upload a valid meeting dataset to analyze meetings.")
