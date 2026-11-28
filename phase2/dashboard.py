"""Streamlit dashboard for the GreenOps scheduling simulator."""
from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from greenops_scheduler.engine import Slot, Workload, schedule, summarize, reduction_percent

st.set_page_config(page_title="GreenOps | Phase 2", layout="wide")
st.title("GreenOps — Carbon-aware Scheduling")
st.caption("Research prototype • scenario-based estimates, not live grid or hardware telemetry")

forecast_df = pd.read_csv(ROOT / "scenarios/carbon_forecast.csv")
workload_df = pd.read_csv(ROOT / "scenarios/workloads.csv")
slots = [Slot(int(r.slot), float(r.carbon_intensity_g_kwh)) for r in forecast_df.itertuples()]
workloads = [Workload(str(r.workload_id), int(r.release_slot), int(r.duration_slots),
                      int(r.deadline_slot), float(r.average_power_w),
                      str(r.flexible).lower() == "true") for r in workload_df.itertuples()]
slot_hours = st.sidebar.number_input("Slot duration (hours)", min_value=0.25, max_value=4.0, value=1.0, step=0.25)
baseline_rows = schedule(workloads, slots, slot_hours, "baseline")
green_rows = schedule(workloads, slots, slot_hours, "greenops")
base, green = summarize(baseline_rows), summarize(green_rows)
reduction = reduction_percent(base["carbon_g"], green["carbon_g"])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Baseline emissions", f'{base["carbon_g"]:.2f} gCO₂e')
c2.metric("GreenOps emissions", f'{green["carbon_g"]:.2f} gCO₂e')
c3.metric("Estimated reduction", "N/A" if reduction is None else f"{reduction:.2f}%")
c4.metric("SLA misses", f'{green["sla_misses"]} / {green["workloads"]}')

st.subheader("Carbon-intensity scenario")
st.line_chart(forecast_df.set_index("slot")["carbon_intensity_g_kwh"])
st.subheader("Schedule comparison")
comparison = pd.DataFrame([
    {"strategy": "Baseline", **base},
    {"strategy": "GreenOps", **green},
])
st.plotly_chart(px.bar(comparison, x="strategy", y="carbon_g", color="strategy",
                       title="Estimated emissions by strategy"), use_container_width=True)
st.subheader("Per-workload decisions")
detail = pd.DataFrame([
    {"strategy": name, **row}
    for name, rows in [("Baseline", baseline_rows), ("GreenOps", green_rows)]
    for row in rows
])
st.dataframe(detail, use_container_width=True, hide_index=True)
st.info("Assumptions: one abstract execution lane; constant average power per workload; supplied synthetic carbon-intensity profile; consecutive time slots; flexible jobs may be delayed only within release/deadline bounds. No real electricity or carbon measurements are claimed.")
