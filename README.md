# GreenOps

**A Cloud-Native Platform for Energy-Efficient and SLA-Aware Workload Scheduling**

GreenOps combines a cloud-hosted application platform with a research prototype for carbon-aware, deadline-constrained workload scheduling.

## Project phases

### Phase 1 — Cloud platform foundation
- FastAPI application packaged with Docker.
- GitHub Actions tests, GHCR image publication, and Kubernetes deployment to K3s.
- CI/CD test and image-build jobs run in parallel.
- Latest recorded full pipeline duration: **59 seconds** (GitHub Actions run #19; timing is run-dependent).

### Phase 2 — Sustainable scheduling prototype
- Workload model with release time, duration, deadline, power estimate, and flexibility.
- Earliest-feasible baseline and carbon-aware scheduling heuristic.
- SLA-miss reporting, energy and CO2e estimation, reproducible scenario inputs.
- Streamlit dashboard and automated unit tests.

See [Phase 2 README](phase2/README.md) and [Phase 2 report](phase2/REPORT.md).

## Research foundation

The intended reference is *A Comprehensive Model for Energy-Efficient and SLA-Aware Task Scheduling in the Cloud–Edge Computing Continuum*, IEEE Transactions on Sustainable Computing, Early Access.

**Research limitation:** the current Phase 2 code is a transparent heuristic prototype. It has not been verified as an implementation of the paper's exact MILP/NSGA-II formulation. The bundled carbon profile and workload inputs are synthetic, and energy values are estimates—not live grid data or hardware measurements. Review the full paper and replace/calibrate inputs before making research-performance claims.

## Repository layout

```text
phase1/       Cloud platform, CI/CD, Kubernetes and application
phase2/       Scheduler, scenario inputs, tests, dashboard and report
research/     Paper notes and literature review (to be completed)
docs/         Project plan and architecture
```

## Run Phase 2 locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r phase2/requirements.txt
python -m unittest discover -s phase2/tests -v
streamlit run phase2/dashboard.py
```

Phase 2 scheduler tests are also included in GitHub Actions.
