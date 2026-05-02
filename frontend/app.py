import streamlit as st
import requests
import os
from datetime import datetime

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Agile Team Standup Tracker", layout="wide")

st.title("Agile Team Standup Tracker")

with st.sidebar:
    st.header("Team Updates")
    user = st.text_input("Username")
    sprint_id = st.text_input("Sprint ID", value="Sprint-1")
    
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Submit Update", "Summary", "Blockers", "Sprint Progress", "Export"])

with tab1:
    st.subheader("Daily Standup Submission")
    yesterday = st.text_area("What did you do yesterday?")
    today = st.text_area("What will you do today?")
    blockers = st.text_area("Any blockers?")
    
    if st.button("Submit Update"):
        if user and yesterday and today:
            data = {
                "user": user,
                "yesterday": yesterday,
                "today": today,
                "blockers": blockers,
                "sprint_id": sprint_id
            }
            try:
                res = requests.post(f"{API_URL}/submit", json=data)
                if res.status_code == 200:
                    st.success("Update submitted successfully!")
                else:
                    st.error(f"Error submitting update: {res.text}")
            except requests.exceptions.ConnectionError:
                st.error("Backend server is not running. Please start uvicorn backend.main:app --reload")
        else:
            st.warning("Please fill in all fields (User, Yesterday, Today).")

with tab2:
    st.subheader("Team Summary")
    if st.button("Generate Summary"):
        try:
            res = requests.post(f"{API_URL}/summary/{sprint_id}")
            if res.status_code == 200:
                summary_data = res.json()
                st.markdown(summary_data.get("summary", "No summary available."))
            else:
                st.error("Error fetching summary.")
        except requests.exceptions.ConnectionError:
             st.error("Backend server is not running.")


with tab3:
    st.subheader("Blocker Detector")
    if st.button("Detect Blockers"):
        try:
            res = requests.post(f"{API_URL}/blockers/{sprint_id}")
            if res.status_code == 200:
                blocker_data = res.json()
                st.markdown(blocker_data.get("blockers", "No blockers detected."))
            else:
                st.error("Error detecting blockers.")
        except requests.exceptions.ConnectionError:
             st.error("Backend server is not running.")

with tab4:
    st.subheader("Sprint Progress Estimator")
    if st.button("Estimate Progress"):
        try:
            res = requests.post(f"{API_URL}/progress/{sprint_id}")
            if res.status_code == 200:
                progress_data = res.json()
                st.markdown(progress_data.get("progress", "No progress data available."))
            else:
                st.error("Error estimating progress.")
        except requests.exceptions.ConnectionError:
             st.error("Backend server is not running.")

with tab5:
    st.subheader("Export Sprint Updates")
    if st.button("Export Updates"):
        try:
            res = requests.get(f"{API_URL}/export/{sprint_id}")
            if res.status_code == 200:
                report = res.json().get("report", "")
                st.download_button("Download Report", report, file_name=f"{sprint_id}_report.md")
                st.markdown(report)
            else:
                st.error("Error exporting updates. Maybe no updates exist?")
        except requests.exceptions.ConnectionError:
             st.error("Backend server is not running.")