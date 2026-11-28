import csv
import json
import time
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from greenops_scheduler.engine import (
    Slot, Workload, schedule, summarize, reduction_percent
)

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "experiments" / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

SCENARIOS = {
    "A_high_carbon_variation": {
        "slots": [700, 650, 500, 300, 200, 250, 400, 600, 700, 500, 300, 200],
        "workloads": [
            ("flex-a", 0, 1, 8, 100, True),
            ("critical-a", 0, 1, 4, 80, False),
            ("flex-b", 1, 2, 10, 150, True),
        ],
    },
    "B_workload_contention": {
        "slots": [600, 550, 500, 300, 250, 200, 220, 280, 400, 500, 600, 650],
        "workloads": [
            ("job-a", 0, 2, 8, 100, True),
            ("job-b", 0, 2, 9, 120, True),
            ("job-c", 1, 2, 10, 80, True),
            ("job-d", 0, 1, 5, 60, False),
            ("job-e", 2, 2, 12, 150, True),
        ],
    },
    "C_tight_deadlines": {
        "slots": [650, 600, 300, 250, 200, 450, 500, 220, 180, 600],
        "available_indices": [0, 1, 3, 4, 5, 6, 7, 8, 9],
        "workloads": [
            ("urgent-a", 0, 2, 3, 100, False),
            ("flex-a", 0, 2, 8, 120, True),
            ("flex-b", 1, 2, 9, 90, True),
            ("limited-slot", 2, 2, 5, 75, True),
        ],
    },
}

summary_rows = []
detail_rows = []
metadata = {}

for scenario_name, config in SCENARIOS.items():
    indices = config.get("available_indices", range(len(config["slots"])))
    slots = [
        Slot(i, config["slots"][i])
        for i in indices
    ]

    workloads = [
        Workload(*item)
        for item in config["workloads"]
    ]

    for strategy in ("baseline", "greenops"):
        start = time.perf_counter()
        rows = schedule(workloads, slots, 1.0, strategy)
        runtime_ms = (time.perf_counter() - start) * 1000

        metrics = summarize(rows)

        summary_rows.append({
            "scenario": scenario_name,
            "strategy": strategy,
            **metrics,
            "average_wait_slots": round(
                sum(
                    r["start_slot"] - w.release_slot
                    for r in rows
                    if r["status"] == "SCHEDULED"
                    for w in workloads
                    if w.workload_id == r["workload_id"]
                ) / max(metrics["scheduled"], 1), 3
            ),
            "runtime_ms": round(runtime_ms, 4),
        })

        for row in rows:
            detail_rows.append({
                "scenario": scenario_name,
                "strategy": strategy,
                **row,
            })

    baseline = next(
        r for r in summary_rows
        if r["scenario"] == scenario_name and r["strategy"] == "baseline"
    )
    green = next(
        r for r in summary_rows
        if r["scenario"] == scenario_name and r["strategy"] == "greenops"
    )

    metadata[scenario_name] = {
        "reduction_percent": reduction_percent(
            baseline["carbon_g"], green["carbon_g"]
        ),
        "baseline": baseline,
        "greenops": green,
    }

summary_file = RESULTS / "scenario_summary.csv"
details_file = RESULTS / "scenario_details.csv"
json_file = RESULTS / "scenario_results.json"

for filename, rows in (
    (summary_file, summary_rows),
    (details_file, detail_rows),
):
    with filename.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

json_file.write_text(json.dumps(metadata, indent=2))

print("\nGREENOPS SCENARIO EXPERIMENT RESULTS")
print("=" * 65)

for name, result in metadata.items():
    print(f"\n{name}")
    print("Baseline emissions:", result["baseline"]["carbon_g"], "g")
    print("GreenOps emissions:", result["greenops"]["carbon_g"], "g")
    print("Reduction:", result["reduction_percent"], "%")
    print("Baseline SLA misses:", result["baseline"]["sla_misses"])
    print("GreenOps SLA misses:", result["greenops"]["sla_misses"])

print("\nSaved:")
print(summary_file)
print(details_file)
print(json_file)
