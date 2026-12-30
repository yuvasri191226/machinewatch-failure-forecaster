"""Streamlit inspection dashboard. Run: streamlit run app/app.py  (needs python src/train.py first)"""
import datetime
import json
from pathlib import Path
import sys

import joblib
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

sys.path.insert(0, "src")
from core import FEATS, applicability

st.set_page_config(page_title="MachineWatch | ML-10 Failure Forecaster", layout="wide")

if "signed_in" not in st.session_state:
    st.session_state.signed_in = False

if not st.session_state.signed_in:
    html_path = Path(__file__).resolve().parent.parent / "index.html"
    if html_path.exists():
        components.html(html_path.read_text(encoding="utf-8"), height=860, scrolling=True)

    _, mid, _ = st.columns([2, 1, 2])
    with mid:
        if st.button("Continue to ML-10 Dashboard", type="primary", use_container_width=True):
            st.session_state.signed_in = True
            st.rerun()
    st.stop()

R = json.load(open("reports/results.json"))
B = joblib.load("models/model.joblib")

st.title("Workshop Machine Failure Forecaster")
st.caption(f"Model {B['version']} | Recommends inspection only. Not a guarantee. Offline replay supported.")

mode = st.sidebar.radio("Mode", ["Offline replay", "Score uploaded CSV"])
hours = st.sidebar.select_slider("Technician hours/day", [2, 4, 8, 16], 8)

if "audit" not in st.session_state:
    st.session_state.audit = []


def log(msg: str) -> None:
    st.session_state.audit.append(
        {"time": datetime.datetime.now().isoformat(timespec="seconds"), "event": msg}
    )


s = next(x for x in R["schedule"] if x["capacity_h"] == hours)
c1, c2, c3 = st.columns(3)
c1.metric("Inspections/day", s["inspections_per_day"])
c2.metric("Failures caught", f"{s['caught']}/{s['failures']}")
c3.metric("Missed (trade-off)", s["missed"])

if mode == "Offline replay":
    day = st.selectbox("Replay day", list(R["snapshots"]))
    rows = pd.DataFrame(R["snapshots"][day])
    rows["factors"] = rows["factors"].apply(", ".join)
    st.dataframe(rows, use_container_width=True)
    m = st.selectbox("Override alert for machine", rows.machine)
    if st.button("Human override: dismiss alert"):
        log(f"override machine {m} on {day}")
else:
    up = st.file_uploader("CSV with the feature columns", type="csv")
    if up:
        try:
            d = pd.read_csv(up)
            if "model_code" not in d and "model" in d:
                d["model_code"] = d["model"].astype(str).str.replace("model", "").astype(int)
            miss = [f for f in FEATS if f not in d]
            if miss:
                st.error(f"Missing columns: {miss}")
            else:
                d["risk"] = B["iso"].predict(B["rf"].predict_proba(d[FEATS])[:, 1])
                log("scored upload")
                for mid_val in d.get("machineID", pd.Series(dtype=int)).unique():
                    a = applicability(int(mid_val), B["train_machines"], int((d.machineID == mid_val).sum()))
                    if not a["applicable"]:
                        st.warning(f"Machine {mid_val}: {a['message']}")
                st.dataframe(d.sort_values("risk", ascending=False).head(50))
        except Exception as e:
            st.error(f"Could not score file: {e}")

st.subheader("Audit log")
st.dataframe(pd.DataFrame(st.session_state.audit))