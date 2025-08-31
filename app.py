import streamlit as st
import pandas as pd
import random

st.set_page_config(page_title="Proxy Management Tool", layout="wide")

# Default teacher list
default_teachers = [
    "Anita", "Bhavesh", "Chitra", "Deepak", "Esha", "Farhan", "Geeta", "Harish",
    "Isha", "Jay", "Kiran", "Lakshmi", "Manoj", "Neha", "Omkar", "Priya"
]

# Generate sample timetable
def generate_sample_timetable(teachers):
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    periods = [f"P{i+1}" for i in range(5)]
    timetable = []
    for teacher in teachers:
        for day in days:
            for period in periods:
                timetable.append({
                    "Teacher": teacher,
                    "Day": day,
                    "Period": period
                })
    return pd.DataFrame(timetable)

# Initialize session state
if "teachers" not in st.session_state:
    st.session_state.teachers = default_teachers

if "timetable" not in st.session_state:
    st.session_state.timetable = generate_sample_timetable(st.session_state.teachers)

# Title
st.title("🧑‍🏫 Proxy Management Tool")
st.markdown("Manage teacher absences and assign proxies automatically or manually.")

# Upload timetable
st.subheader("📤 Upload Your School Timetable")
uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])
if uploaded_file:
    df_uploaded = pd.read_csv(uploaded_file)
    if set(["Teacher", "Day", "Period"]).issubset(df_uploaded.columns):
        st.session_state.timetable = df_uploaded
        st.success("Custom timetable loaded successfully!")
        st.dataframe(df_uploaded.head())
    else:
        st.error("CSV must contain columns: Teacher, Day, Period")

# Absence input
st.subheader("📅 Mark Teacher Absent")
absent_teacher = st.selectbox("Select absent teacher", st.session_state.teachers)
absent_day = st.selectbox("Select day of absence", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"])

if st.button("Mark Absent"):
    absent_periods = st.session_state.timetable[
        (st.session_state.timetable["Teacher"] == absent_teacher) &
        (st.session_state.timetable["Day"] == absent_day)
    ]

    proxy_assignments = []
    for _, row in absent_periods.iterrows():
        available = st.session_state.teachers.copy()
        available.remove(absent_teacher)

        busy_teachers = st.session_state.timetable[
            (st.session_state.timetable["Day"] == row["Day"]) &
            (st.session_state.timetable["Period"] == row["Period"])
        ]["Teacher"].tolist()

        free_teachers = [t for t in available if t not in busy_teachers]

        proxy = random.choice(free_teachers) if free_teachers else "MANUAL ASSIGN"

        proxy_assignments.append({
            "Day": row["Day"],
            "Period": row["Period"],
            "Absent": absent_teacher,
            "Proxy": proxy
        })

    df_proxy = pd.DataFrame(proxy_assignments)
    st.dataframe(df_proxy)
    df_proxy.to_csv("proxy_assignments.csv", index=False)
    st.success("Proxy assignments saved to proxy_assignments.csv")

# Manual override
st.subheader("✏️ Manual Proxy Assignment")
manual_period = st.selectbox("Select period", [f"P{i+1}" for i in range(5)])
manual_proxy = st.selectbox("Assign proxy teacher", st.session_state.teachers)
if st.button("Assign Manually"):
    st.info(f"{manual_proxy} assigned manually for {absent_teacher} on {absent_day}, {manual_period}")