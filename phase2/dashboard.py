from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_autorefresh import st_autorefresh

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from data_sources.open_electricity import fetch_nsw_intensity_series
from data_sources.ec2_metrics import fetch_cpu_series
from greenops_scheduler.engine import (
    Slot, Workload, schedule, summarize, reduction_percent
)

st.set_page_config(page_title="GreenOps | Live Carbon Dashboard", layout="wide")

st_autorefresh(interval=60_000, key="greenops_refresh")
st.title("GreenOps — Live Carbon-Aware Scheduler")
st.caption("Live historical Australian grid data | Open Electricity | NSW1")

def read_memory_usage():
    values = {}
    with open("/proc/meminfo") as f:
        for line in f:
            key, value = line.split(":", 1)
            if key in ("MemTotal", "MemAvailable"):
                values[key] = int(value.strip().split()[0])
    total = values["MemTotal"]
    available = values["MemAvailable"]
    return total, total - available, available


try:
    readings = fetch_nsw_intensity_series(24)
except Exception as exc:
    st.error(f"Live carbon data unavailable: {exc}")
    st.stop()

forecast_df = pd.DataFrame(readings)
forecast_df["timestamp"] = pd.to_datetime(forecast_df["timestamp"])

workload_df = pd.read_csv(ROOT / "scenarios/workloads.csv")
slots = [
    Slot(i, float(r["carbon_intensity_g_kwh"]))
    for i, r in enumerate(readings)
]
workloads = [
    Workload(
        str(r.workload_id), int(r.release_slot), int(r.duration_slots),
        int(r.deadline_slot), float(r.average_power_w),
        str(r.flexible).lower() == "true"
    )
    for r in workload_df.itertuples()
]

slot_hours = 5 / 60
baseline_rows = schedule(workloads, slots, slot_hours, "baseline")
green_rows = schedule(workloads, slots, slot_hours, "greenops")
base = summarize(baseline_rows)
green = summarize(green_rows)
reduction = reduction_percent(base["carbon_g"], green["carbon_g"])

latest = readings[-1]
a, b, c, d = st.columns(4)
a.metric("Latest NSW grid intensity", f'{latest["carbon_intensity_g_kwh"]:.2f} gCO₂e/kWh')
b.metric("Baseline emissions", f'{base["carbon_g"]:.4f} gCO₂e')
c.metric("GreenOps emissions", f'{green["carbon_g"]:.4f} gCO₂e')
d.metric("Estimated reduction", "N/A" if reduction is None else f"{reduction:.2f}%")

st.caption(f'Latest reading: {latest["timestamp"]} | Region: NSW1 | Source: {latest["source"]}')


st.subheader("EC2 instance telemetry")
try:
    cpu_readings = fetch_cpu_series(1)
    if cpu_readings:
        cpu_df = pd.DataFrame(cpu_readings)
        cpu_df["timestamp"] = pd.to_datetime(cpu_df["timestamp"])
        latest_cpu = cpu_readings[-1]["cpu_utilization_percent"]
        total_mb, used_mb, available_mb = read_memory_usage()

        m1, m2, m3 = st.columns(3)
        m1.metric("EC2 CPU utilization", f"{latest_cpu:.2f}%")
        m2.metric("Memory used", f"{used_mb / 1024:.0f} MB")
        m3.metric("Memory available", f"{available_mb / 1024:.0f} MB")

        st.line_chart(cpu_df.set_index("timestamp")["cpu_utilization_percent"])
        st.caption("CPU: AWS CloudWatch, five-minute averages. Memory: guest OS snapshot.")
    else:
        st.info("No CloudWatch CPU readings available yet.")
except Exception as exc:
    st.warning(f"EC2 telemetry unavailable: {exc}")


st.subheader("Real NSW grid carbon intensity — latest 24 five-minute readings")
st.line_chart(forecast_df.set_index("timestamp")["carbon_intensity_g_kwh"])

st.subheader("Baseline vs GreenOps")
comparison = pd.DataFrame([
    {"Strategy": "Baseline", "Emissions (gCO₂e)": base["carbon_g"]},
    {"Strategy": "GreenOps", "Emissions (gCO₂e)": green["carbon_g"]},
])
st.plotly_chart(
    px.bar(comparison, x="Strategy", y="Emissions (gCO₂e)",
           title="Estimated workload emissions"),
    width="stretch"
)

st.subheader("Scheduling results")
x, y, z = st.columns(3)
x.metric("Workloads scheduled", f'{green["scheduled"]}/{green["workloads"]}')
y.metric("SLA misses", green["sla_misses"])
z.metric("Estimated energy", f'{green["energy_kwh"]:.6f} kWh')

details = pd.DataFrame(
    [{"Strategy": name, **row}
     for name, rows in [("Baseline", baseline_rows), ("GreenOps", green_rows)]
     for row in rows]
)
st.dataframe(details, width="stretch", hide_index=True)

st.warning(
    "Grid intensity uses real historical NSW readings from Open Electricity. "
    "These are not future forecasts. Workload power values are assumed inputs, "
    "not measured EC2 power consumption. Emissions are estimates."
)
if st.button("Refresh live readings"):
    st.rerun()
