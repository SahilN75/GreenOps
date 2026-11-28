# GreenOps Phase 2 — Experiment Findings

Results are scheduler estimates using configured workload power and carbon profiles.

| Scenario | Strategy | Scheduled | SLA misses | Energy (kWh) | Carbon (g) |
|---|---|---:|---:|---:|---:|
| A_high_carbon_variation | baseline | 3 | 0 | 0.48 | 241.0 |
| A_high_carbon_variation | greenops | 3 | 0 | 0.48 | 173.5 |
| B_workload_contention | baseline | 5 | 0 | 0.96 | 342.6 |
| B_workload_contention | greenops | 5 | 0 | 0.96 | 363.4 |
| C_tight_deadlines | baseline | 4 | 0 | 0.77 | 308.75 |
| C_tight_deadlines | greenops | 3 | 1 | 0.59 | 245.15 |

## Findings

- High carbon variation: GreenOps reduced estimated emissions by 28.01%, with all workloads scheduled.
- Workload contention: GreenOps increased estimated emissions by 6.07%.
- Tight deadlines: GreenOps missed one workload deadline; its lower total emissions are not a fair like-for-like improvement.

## Limitations

- The scheduler is a lightweight heuristic, not MILP or NSGA-II.
- Energy is estimated from configured average workload power, not measured using Kepler.
- Historical grid readings are not a 40-hour forecast.
- The WMA and Gatekeeper scripts are standalone demonstrations, not production integrations.
