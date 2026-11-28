# GreenOps Phase 2 — Scheduling Research Prototype

This folder contains a reproducible, scenario-based prototype for carbon-aware and deadline-constrained workload scheduling.

## What is implemented

- Workload model: release slot, execution duration, deadline, average power estimate, and flexibility.
- Carbon profile input in gCO2e/kWh.
- Earliest-feasible baseline scheduler.
- Carbon-aware heuristic that chooses the lowest-average-carbon feasible consecutive time window for flexible workloads; inflexible workloads run at the earliest feasible slot.
- SLA-miss reporting when no complete execution window exists before the deadline.
- Energy estimate: **kWh = average power (W) × duration (hours) / 1000**.
- Emissions estimate: **gCO2e = energy (kWh) × average carbon intensity (gCO2e/kWh)**.
- Streamlit dashboard and unit tests.

## Run locally

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r phase2/requirements.txt
python -m unittest discover -s phase2/tests -v
streamlit run phase2/dashboard.py
```

## Input data

Edit:
- `scenarios/carbon_forecast.csv`: sequential slot index and carbon intensity.
- `scenarios/workloads.csv`: workload release, duration, deadline, estimated average power, and flexibility.

The bundled values are **synthetic demonstration data**, not a live regional forecast. Replace them with a cited grid-intensity data source before making claims about a real region.

## Model boundaries and limitations

- This is a transparent heuristic prototype, **not a verified reproduction of the cited IEEE paper's MILP/NSGA-II formulation**. The full paper and its equations/constraints must be reviewed before claiming algorithmic fidelity.
- Energy is estimated from configured average power. It is not Kepler or hardware telemetry.
- One abstract execution lane is modelled; this is not yet multi-node/cloud-edge placement.
- Carbon intensity is assumed constant within each slot.
- No renewable generation, battery state, network energy, or measured SLA penalty is modelled.
- The scheduler minimizes carbon emissions for flexible jobs under release/deadline feasibility; it does not claim globally optimal multi-objective scheduling.

## Next validation steps

1. Extract exact objective functions, constraints, and parameters from the base paper.
2. Replace synthetic carbon data with a documented source and timestamped profile.
3. Calibrate workload power estimates or integrate validated node/pod energy telemetry (e.g. Kepler where supported).
4. Extend the model to multiple resource tiers and capacity constraints.
5. Run repeated scenarios and report emissions, energy, SLA misses, waiting time, and runtime with uncertainty/assumptions.
