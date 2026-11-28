# GreenOps Phase 2 — Implementation and Evaluation Notes

## Scope delivered in this prototype

The prototype compares an earliest-feasible baseline against a carbon-aware scheduling heuristic using the same workload and carbon-profile inputs. Flexible workloads may move to a lower-carbon feasible interval; inflexible workloads execute at the earliest feasible interval. Workloads are ordered by deadline and share one abstract execution lane.

## Equations

For average workload power (P) in watts, execution duration (T) in hours:

`Energy (kWh) = P × T / 1000`

For average grid carbon intensity (I) in gCO2e/kWh:

`Emissions (gCO2e) = Energy (kWh) × I`

For baseline emissions (C_b > 0) and GreenOps emissions (C_g):

`Reduction (%) = 100 × (C_b - C_g) / C_b`

## Evidence discipline

Bundled scenario data is synthetic. Power is a configurable estimate. Consequently, dashboard emissions are illustrative model outputs, not measured environmental savings. No numeric result should be represented as a real-world reduction until inputs are sourced, calibrated, and experiments are repeated.

## Results

Run the automated tests and dashboard using the instructions in [README.md](README.md). Record the actual test output and experiment outputs here after execution. Do not fabricate benchmark results.

## Relationship to the research paper

The implementation is a baseline research prototype only. The exact paper formulation has not been validated against the full paper text. MILP/NSGA-II or other paper-specific claims are intentionally not made.
