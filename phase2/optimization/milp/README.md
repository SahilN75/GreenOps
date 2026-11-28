# MILP formulation status

This directory is reserved for a paper-faithful mixed-integer linear programming implementation.

It is deliberately not labelled as implemented: the reference paper's exact decision variables, objective terms, constraints, and parameter definitions have not yet been checked against the full paper. Implementing a guessed MILP would create misleading research claims.

Before implementation, extract and cite:
1. Task-to-node/time assignment variables.
2. Resource capacity and non-overlap constraints.
3. Release-time and deadline constraints.
4. Energy and carbon objective coefficients.
5. SLA penalty/constraint definitions.
6. Any cloud/edge/fog, renewable, or battery state equations.

Then choose and pin a solver (for example, OR-Tools or SciPy MILP) and validate small instances against exhaustive enumeration.
