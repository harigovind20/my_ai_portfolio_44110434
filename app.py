
import streamlit as st
import pandas as pd
import os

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
    sample_path = "data/meeting_notes.csv"

    if os.path.exists(sample_path):
        df = pd.read_csv(sample_path)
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
