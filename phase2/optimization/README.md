# Optimization methods

- `baselines/earliest_feasible.py`: implemented earliest-feasible baseline.
- `milp/`: formulation checklist; solver implementation pending extraction of the paper's exact model.
- `nsga2/`: NSGA-II design checklist; implementation pending verified objectives and constraints.

The carbon-aware heuristic currently lives in `greenops_scheduler/engine.py`. It is a heuristic, not a MILP or NSGA-II solver.
