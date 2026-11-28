"""Earliest-feasible baseline policy."""
from greenops_scheduler.engine import schedule


def run(workloads, carbon_slots, slot_hours=1.0):
    return schedule(workloads, carbon_slots, slot_hours=slot_hours, strategy="baseline")
