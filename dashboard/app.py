import os

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="CortexSPI Compliance Dashboard", layout="wide")
st.title("CortexSPI: Readiness & Compliance Dashboard")
st.caption("Performance decision support only. Pain or a zero movement score always routes to a qualified clinician.")

st.subheader("Evaluate an athlete")
with st.form("evaluate_form"):
    col1, col2, col3 = st.columns(3)
    athlete_id = col1.text_input("Athlete ID", "ATH-001")
    hrv_ms = col1.number_input("HRV (ms)", min_value=10.0, max_value=250.0, value=80.0)
    resting_hr = col2.number_input("Resting HR (bpm)", min_value=30, max_value=120, value=52)
    sleep_hours = col2.number_input("Sleep (hours)", min_value=0.0, max_value=24.0, value=8.0)
    movement_score = col3.selectbox("Movement screen score (0-3)", [3, 2, 1, 0])
    pain_reported = col3.checkbox("Pain reported")
    submitted = st.form_submit_button("Evaluate")

if submitted:
    payload = {
        "athlete_id": athlete_id,
        "hrv_ms": hrv_ms,
        "resting_hr_bpm": resting_hr,
        "sleep_hours": sleep_hours,
        "movement_screen_score": movement_score,
        "pain_reported": pain_reported,
    }
    response = httpx.post(f"{API_URL}/v1/readiness/evaluate", json=payload, timeout=10)
    decision = response.json()

    if decision["status"] == "CLEARED":
        st.success(f"CLEARED with readiness score {decision['readiness_score']}")
    elif decision["status"] == "MODIFIED":
        st.warning(f"MODIFIED with readiness score {decision['readiness_score']}")
    else:
        st.error("CLINICAL REFERRAL REQUIRED. No readiness score is given.")

    st.write("Triggered rules:", decision["triggered_rules"] or "None")
    st.code(decision["audit_hash"], language=None)

st.subheader("Audit ledger (newest first)")
logs = httpx.get(f"{API_URL}/v1/audit/logs", timeout=10).json()
st.dataframe(logs, use_container_width=True)