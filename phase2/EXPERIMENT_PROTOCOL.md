# Phase 2 experiment protocol

## Purpose
Compare the earliest-feasible baseline with the GreenOps carbon-aware heuristic on identical workload and carbon-intensity inputs.

## Fixed inputs
Use the CSV files in `scenarios/`. Record the commit SHA, slot length, scenario filenames, and any changes to input values for every run.

## Procedure
1. Run the automated test suite.
2. Run baseline scheduling against the selected workload and carbon profile.
3. Run GreenOps scheduling against exactly the same inputs.
4. Export both per-workload schedules and aggregate metrics.
5. Repeat with multiple workload scenarios and carbon profiles before drawing conclusions.

## Metrics
- Number of submitted, scheduled, and SLA-missed workloads.
- Estimated energy (kWh).
- Estimated emissions (gCO2e).
- Waiting time in slots.
- Scheduling runtime.
- Emissions change relative to baseline.

## Interpretation
The current power values and carbon profile are synthetic demonstration inputs. Report outputs as simulated estimates. Do not call them measured energy savings or real grid-carbon reductions. The single-lane model is not a multi-node cloud-edge placement model.

## Required paper validation
Before claiming this reproduces the IEEE reference, map each implemented variable, objective, and constraint to the corresponding equation/table/page in the full paper. Where the prototype differs, document the deviation explicitly.
