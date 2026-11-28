from phase2.data_sources.open_electricity import fetch_nsw_intensity_series
from phase2.greenops_scheduler.engine import Slot

def fetch_live_slots(count=24):
    readings = fetch_nsw_intensity_series(count)
    return [
        Slot(index=i, carbon_intensity=r["carbon_intensity_g_kwh"])
        for i, r in enumerate(readings)
    ]
