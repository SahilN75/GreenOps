# GreenOps Repository Guide — Complete File Inventory and Implementation Notes

**Repository:** [SahilN75/GreenOps](https://github.com/SahilN75/GreenOps)  
**Branch reviewed:** `main`  
**Repository revision reviewed:** `426e14deb0fbbdabd27b0a21d00979e58803d233`  
**Purpose:** A file-by-file guide to the tracked repository, what each component does, how the phases fit together, what has been tested, and which capabilities are demonstrations or intentionally out of scope.

> **Scope and accuracy.** This guide describes the GitHub repository tree at the revision above. It does not claim that every file is deployed or executed. Empty `.gitkeep` files are directory placeholders. The EC2 working copy has also had local dashboard edits and local replay-history/backup files that were not part of this GitHub revision; those are called out near the end.

---

## 1. Project overview

GreenOps is a cloud-hosted application platform plus a research prototype for energy/carbon-aware, deadline-constrained workload scheduling.

### Phase 1 — Cloud platform foundation

- FastAPI backend for health, platform information, scheduling and simple deployment-record endpoints.
- Docker image for the API.
- GitHub Actions workflow for tests, GHCR image publishing and K3s deployment through a self-hosted runner.
- K3s namespace/deployment infrastructure represented in Terraform.
- Streamlit developer portal for API and cluster visibility.

### Phase 2 — Sustainable scheduling prototype

- Workload and carbon-slot models.
- Earliest-feasible baseline and a carbon-aware scheduling heuristic.
- Estimated energy and emissions calculations.
- Historical NSW grid-intensity data source, EC2 CloudWatch CPU telemetry, and a Streamlit research dashboard.
- Synthetic scenario inputs, experiment runners, test suite and WMA/Gatekeeper demonstration scripts.

### Important research boundaries

- The implemented scheduler is a deterministic greedy heuristic. It is **not** an implementation of MILP or NSGA-II.
- The bundled hourly scenario CSVs are synthetic demonstration inputs.
- Live Open Electricity readings are historical five-minute NSW1 readings, not a 40-hour forecast.
- Workload energy is estimated from configured average power and duration. It is not a Kepler/Joule hardware measurement.
- The scheduler models one abstract execution lane, not multi-node cloud/edge placement.
- The WMA and Gatekeeper scripts are standalone demonstrations. They are not connected to the production API, Kubernetes admission/scheduling, or GitHub Actions deployment gate.
- Kepler and the 40-hour AEMO forecast integration were deliberately not installed/implemented on the small EC2 t3.micro environment.

---

## 2. Repository map

```text
GreenOps/
├── .env.example
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── .gitignore
├── README.md
├── docs/
│   ├── ARCHITECTURE.md
│   ├── PHASE1_IMPLEMENTATION.md
│   └── PROJECT_PLAN.md
├── phase1/
│   ├── application/
│   │   ├── .dockerignore
│   │   ├── .gitkeep
│   │   ├── Dockerfile
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   └── main.py
│   │   ├── requirements.txt
│   │   └── tests/
│   │       ├── __init__.py
│   │       └── test_main.py
│   ├── cicd/.gitkeep
│   ├── infrastructure/
│   │   ├── .gitkeep
│   │   └── main.tf
│   ├── kubernetes/.gitkeep
│   ├── monitoring/.gitkeep
│   └── platform/
│       ├── .gitkeep
│       ├── app.py
│       └── requirements.txt
├── phase2/
│   ├── .env.example
│   ├── EXPERIMENT_PROTOCOL.md
│   ├── README.md
│   ├── REPORT.md
│   ├── carbon_model/
│   │   ├── .gitkeep
│   │   └── intensity.py
│   ├── dashboard.py
│   ├── dashboard/.gitkeep
│   ├── data_sources/
│   │   ├── ec2_metrics.py
│   │   ├── live_slots.py
│   │   └── open_electricity.py
│   ├── datasets/
│   │   ├── .gitkeep
│   │   └── README.md
│   ├── demos/
│   │   ├── gatekeeper_demo.py
│   │   ├── wma_demo.py
│   │   └── workload-annotations.yaml
│   ├── docs/EXPERIMENT_FINDINGS.md
│   ├── energy_model/
│   │   ├── .gitkeep
│   │   └── estimate.py
│   ├── experiments/
│   │   ├── run_experiment.py
│   │   ├── run_scenarios.py
│   │   └── results/
│   │       ├── scenario_details.csv
│   │       ├── scenario_results.json
│   │       ├── scenario_summary.csv
│   │       ├── summary.json
│   │       └── workload_results.csv
│   ├── greenops_scheduler/
│   │   ├── __init__.py
│   │   └── engine.py
│   ├── optimization/
│   │   ├── README.md
│   │   ├── baselines/
│   │   │   ├── .gitkeep
│   │   │   └── earliest_feasible.py
│   │   ├── milp/
│   │   │   ├── .gitkeep
│   │   │   └── README.md
│   │   └── nsga2/
│   │       ├── .gitkeep
│   │       └── README.md
│   ├── requirements-dev.txt
│   ├── requirements.txt
│   ├── research/methodology/BASE_PAPER_EXTRACTION.md
│   ├── scenarios/
│   │   ├── carbon_forecast.csv
│   │   └── workloads.csv
│   ├── scheduler/
│   │   ├── .gitkeep
│   │   └── policy.py
│   ├── tests/
│   │   ├── test_engine.py
│   │   └── test_models.py
│   └── workload_model/
│       ├── .gitkeep
│       └── model.py
└── research/
    └── methodology/
        └── BASE_PAPER_EXTRACTION.md
```

---

## 3. Root-level files and GitHub automation

| Path | Purpose |
|---|---|
| `.env.example` | Safe example for local environment configuration. It contains `APP_ENV=development`; it is not a real secret file. |
| `.gitignore` | Excludes local environments, secrets, Python caches, test artefacts and other generated files from Git. |
| `README.md` | Main project overview, phases, research foundation, repository layout and local Phase 2 run instructions. |
| `.github/workflows/ci-cd.yml` | GitHub Actions pipeline: tests, Docker build/publish to GHCR, then deploy to K3s on the self-hosted runner. |

### CI/CD workflow details

The current workflow:

1. Runs on pushes and pull requests targeting `main`.
2. Uses concurrency control; cancellation is enabled for pull-request runs.
3. Runs on GitHub-hosted Ubuntu for tests and image build.
4. Sets up Python 3.12 and pip caching.
5. Runs Phase 1/API tests with pytest.
6. Runs Phase 2 scheduler tests with unittest discovery.
7. On a push to `main`, builds the API Docker image and publishes `latest` and commit-SHA tags to GHCR.
8. Uses GitHub Actions cache for Docker layers.
9. Deploys the commit-tagged image to the `greenops` namespace using the self-hosted Linux x64 runner and waits for rollout.

**Not present in the current workflow:** path-based trigger filters. Do not describe path filters as implemented. The workflow also does not invoke the WMA/Gatekeeper demo as a deployment gate.

---

## 4. Documentation files

| Path | Purpose and content |
|---|---|
| `docs/ARCHITECTURE.md` | Initial/provisional architecture diagrams for Phase 1 and Phase 2. It contains planning components and explicitly says the paper model was pending review; it is not a fully updated diagram of every current deployment detail. |
| `docs/PHASE1_IMPLEMENTATION.md` | Detailed Phase 1 implementation record. Consult this for the historical Phase 1 build/deployment narrative. |
| `docs/PROJECT_PLAN.md` | Project problem statement, objectives, two-phase plan, exit criteria, research-integrity gate and initial timeline/metrics. |
| `phase2/README.md` | Phase 2 setup, implemented scheduler behaviour, equations, run instructions and limitations. |
| `phase2/REPORT.md` | Phase 2 implementation/evaluation notes and research-claim boundaries. It stresses synthetic inputs and estimated energy. |
| `phase2/EXPERIMENT_PROTOCOL.md` | Reproducible baseline-versus-GreenOps experiment procedure, input controls, metrics and interpretation rules. |
| `phase2/docs/EXPERIMENT_FINDINGS.md` | Findings from the three current scenario simulations, including the negative result and SLA-miss caveat. |
| `phase2/datasets/README.md` | Dataset provenance guidance: provider, timestamp, region/time zone, units, cleaning, license and raw/clean copies. |
| `phase2/dashboard/README.md` | Short note for the dashboard directory; the primary implemented dashboard script is `phase2/dashboard.py` at the Phase 2 root. |
| `phase2/optimization/README.md` | States which optimization approaches are implemented versus documented/pending. |
| `phase2/optimization/milp/README.md` | Checklist of paper-specific variables, objectives and constraints needed before a faithful MILP can be built. |
| `phase2/optimization/nsga2/README.md` | Design requirements for a real NSGA-II implementation; explicitly not an implementation. |
| `phase2/research/methodology/BASE_PAPER_EXTRACTION.md` | Phase 2 paper-extraction notes and methodology record. |
| `research/methodology/BASE_PAPER_EXTRACTION.md` | Root-level research methodology/paper-extraction notes. This is a separate tracked file from the Phase 2 copy. |

---

## 5. Phase 1 — application, platform and infrastructure

| Path | Purpose |
|---|---|
| `phase1/application/.dockerignore` | Controls which files are excluded from the Docker build context. |
| `phase1/application/.gitkeep` | Empty Git placeholder; not executable application code. |
| `phase1/application/Dockerfile` | Builds the Python 3.12-slim API image, installs Phase 1 application requirements, copies the FastAPI app and Phase 2 scheduler package, and starts Uvicorn on port 8000. |
| `phase1/application/app/__init__.py` | Marks the app directory as a Python package; currently empty. |
| `phase1/application/app/main.py` | FastAPI service. Provides root, health and platform-info endpoints; Pydantic request models; POST scheduling endpoint that imports the shared Phase 2 engine; and simple in-memory deployment-record endpoints. |
| `phase1/application/requirements.txt` | Python dependencies for the API container/application. |
| `phase1/application/tests/__init__.py` | Makes the tests directory a Python package; currently empty. |
| `phase1/application/tests/test_main.py` | API tests for root/health, deployment record creation/listing, validation errors, missing deployment, and API-to-Phase-2 scheduler integration. |
| `phase1/platform/app.py` | Streamlit developer portal. Calls the API health/deployment endpoints and runs kubectl read commands to display nodes, pods and namespaces. |
| `phase1/platform/requirements.txt` | Dependencies for the Phase 1 Streamlit portal. |
| `phase1/infrastructure/main.tf` | Terraform Kubernetes provider configuration, creates the `greenops` namespace and a small nginx demo Deployment named `terraform-demo`. |
| `phase1/cicd/.gitkeep` | Empty placeholder for CI/CD-related assets; the actual workflow is under `.github/workflows/`. |
| `phase1/kubernetes/.gitkeep` | Empty placeholder directory; no tracked Kubernetes manifest is stored here in this revision. |
| `phase1/monitoring/.gitkeep` | Empty placeholder directory; monitoring integration code is in Phase 2 data sources/dashboard rather than this folder. |

### API endpoints in `phase1/application/app/main.py`

- `GET /`: service identity/version response.
- `GET /health`: health status and timestamp.
- `GET /api/v1/info`: platform metadata.
- `POST /api/v1/schedule`: accepts workloads, carbon slots, slot duration and `baseline` or `greenops` strategy; calls the shared Phase 2 scheduler and returns schedule plus summary.
- `POST /api/v1/deployments`: creates an in-memory deployment record with status `PENDING`.
- `GET /api/v1/deployments`: lists in-memory deployment records.
- `GET /api/v1/deployments/{deployment_id}`: retrieves one record or returns 404.

**Deployment endpoint limitation:** these deployment records are mock/in-memory API records. They do not themselves create Kubernetes workloads. The actual CI/CD deploy job updates the API Deployment image in K3s.

---

## 6. Phase 2 — scheduler and workload/carbon models

| Path | Purpose |
|---|---|
| `phase2/greenops_scheduler/__init__.py` | Exposes the scheduler package interface. |
| `phase2/greenops_scheduler/engine.py` | Main deterministic scheduling engine. Defines `Workload` and `Slot`, validates inputs, finds feasible consecutive slots, schedules by deadline/release/ID ordering, calculates estimated energy/emissions, reports SLA misses, summarizes results and calculates percentage reduction. |
| `phase2/scheduler/policy.py` | Small public/re-export interface for `schedule`, `summarize` and `reduction_percent`. |
| `phase2/workload_model/model.py` | Validated `WorkloadSpec` dataclass, including release, duration, deadline, average power, flexibility and priority. |
| `phase2/carbon_model/intensity.py` | `CarbonPoint` dataclass plus carbon-profile validation and average-intensity helper. |
| `phase2/energy_model/estimate.py` | Transparent functions to estimate kWh from average power/duration and grams of CO2e from energy/intensity. Explicitly not hardware telemetry. |
| `phase2/optimization/baselines/earliest_feasible.py` | Wrapper that runs the shared engine using the `baseline` strategy. |
| `phase2/scenarios/carbon_forecast.csv` | Bundled synthetic slot-based carbon-intensity profile for reproducible demonstrations; despite its filename, it is not a live 40-hour forecast. |
| `phase2/scenarios/workloads.csv` | Bundled synthetic workload definitions for the single-scenario experiment/dashboard. |

### Scheduler behaviour

- One abstract execution lane is assumed.
- Workloads are considered in deadline, release-time and workload-ID order.
- Each workload needs a consecutive sequence of available, unoccupied slots.
- Baseline chooses the earliest feasible start.
- GreenOps chooses the lowest-average-carbon feasible window for flexible workloads; inflexible workloads use the earliest feasible window.
- If no complete feasible span exists before the deadline, the workload is marked `SLA_MISS`.
- Estimated energy is calculated from configured average power × duration; estimated emissions are energy × average slot carbon intensity.
- The greedy policy is not globally optimal and can perform worse or miss work under contention.

---

## 7. Phase 2 — external data sources and dashboard

| Path | Purpose |
|---|---|
| `phase2/data_sources/open_electricity.py` | Calls the Open Electricity API for NSW1/NEM emissions and energy metrics at five-minute intervals, matches readings by timestamp and converts the paired values into carbon intensity in gCO2e/kWh. Reads the API key from the process environment or the protected local `~/.config/greenops/api.env` file. |
| `phase2/data_sources/live_slots.py` | Converts recent NSW1 intensity readings into scheduler `Slot` objects. |
| `phase2/data_sources/ec2_metrics.py` | Retrieves AWS/EC2 CloudWatch CPUUtilization statistics for the configured EC2 instance in `ap-southeast-2`, using five-minute periods. |
| `phase2/dashboard.py` | Main Phase 2 Streamlit research dashboard. The EC2 version has been extended locally with live historical grid monitoring, CloudWatch CPU/memory telemetry, historical scheduling replay and a synthetic scheduling simulator. It auto-refreshes. See the local-vs-GitHub note below because the EC2 working copy has uncommitted edits. |

### Data and measurement interpretation

- Open Electricity provides historical NSW1 grid readings. Dashboard refresh can show the same five-minute observation repeatedly until a new source interval arrives.
- CloudWatch CPUUtilization is CPU percentage, not direct energy or Joule measurement.
- Guest memory is a host-level memory snapshot where collected; it is not pod energy.
- The scheduler's workload energy/emissions are model estimates from configured average power and carbon intensity.
- Kepler is not installed and pod-level Joule metrics are not available in this implementation.

---

## 8. WMA and Gatekeeper demonstration files

| Path | Purpose |
|---|---|
| `phase2/demos/wma_demo.py` | Standalone weighted-moving-average helper and sample run over a short hard-coded intensity series. Prints WMA values and the index of the lowest value. It demonstrates smoothing/weighting; it does not fetch a forecast. |
| `phase2/demos/gatekeeper_demo.py` | Standalone decision demonstration. Critical/non-flexible work returns `RUN NOW`; flexible work compares WMA values in a limited candidate slice and may return `DELAY` with a selected slot index. It does not sleep until that slot or trigger a deployment. |
| `phase2/demos/workload-annotations.yaml` | Example Kubernetes Job manifest with `greenops.io/flexible` and `greenops.io/deadline-hours` annotations. It is an example only and was not applied to the cluster as part of this work. |

### Commands used to demonstrate them

From the repository root:

```bash
python phase2/demos/wma_demo.py
python phase2/demos/gatekeeper_demo.py --flexible
python phase2/demos/gatekeeper_demo.py
```

Observed Gatekeeper demonstration outputs:

- Flexible workload: `DELAY`, selected slot 5 for the sample input.
- Non-flexible workload: `RUN NOW`, selected slot 0.

These verify the standalone decision demo only—not production deployment gating.

---

## 9. Phase 2 — experiments and generated results

| Path | Purpose |
|---|---|
| `phase2/experiments/run_experiment.py` | Runs the original bundled single-scenario baseline-versus-GreenOps experiment using the workload and synthetic carbon CSV inputs; exports per-workload and summary results. |
| `phase2/experiments/run_scenarios.py` | Runs three deterministic scenario variants (high carbon variation, workload contention and tight deadlines), comparing baseline and GreenOps and exporting detailed and aggregate outputs. |
| `phase2/experiments/results/workload_results.csv` | Per-workload output from the original single-scenario experiment. |
| `phase2/experiments/results/summary.json` | Aggregate JSON summary from the original single-scenario experiment. |
| `phase2/experiments/results/scenario_details.csv` | Per-workload schedules/statuses for the three-scenario experiment. |
| `phase2/experiments/results/scenario_summary.csv` | Per-scenario/per-strategy summary metrics: workload count, scheduled count, SLA misses, estimated energy, estimated carbon, average wait and runtime. |
| `phase2/experiments/results/scenario_results.json` | Structured JSON containing scenario-level baseline and GreenOps summaries and reduction percentages. |

### Recorded three-scenario results

| Scenario | Baseline carbon | GreenOps carbon | Reported change | SLA misses (baseline → GreenOps) |
|---|---:|---:|---:|---:|
| A — High carbon variation | 241.0 g | 173.5 g | 28.01% reduction | 0 → 0 |
| B — Workload contention | 342.6 g | 363.4 g | 6.07% increase | 0 → 0 |
| C — Tight deadlines | 308.75 g | 245.15 g | 20.60% lower total | 0 → 1 |

**Interpretation:**

- Scenario A is the cleanest positive comparison: both strategies scheduled all three workloads and used the same estimated energy (0.48 kWh); GreenOps shifted flexible work to lower-intensity slots. Average wait increased from 0.667 to 2.667 slots.
- Scenario B shows the heuristic can perform worse: all five workloads were scheduled, but GreenOps estimated emissions were 6.07% higher and average wait increased from 2.6 to 4.2 slots.
- Scenario C is not a fair like-for-like emissions improvement: GreenOps scheduled only three of four workloads and missed one SLA. Its lower total emissions partly reflect less completed work. Report the SLA miss alongside the carbon total; do not present the 20.60% as an unqualified saving.
- These are simulated/modelled outputs from configured workload power and scenario carbon profiles, not measured real-world carbon savings.
- Runtime values are very small single-run measurements; they should not be used to claim a statistically meaningful performance advantage.

---

## 10. Tests and dependencies

| Path | Purpose |
|---|---|
| `phase1/application/requirements.txt` | API dependencies (FastAPI, Uvicorn and related packages). |
| `phase2/requirements.txt` | Phase 2 runtime/dashboard dependencies: Streamlit, pandas and Plotly. |
| `phase2/requirements-dev.txt` | Includes Phase 2 runtime dependencies plus pytest for development/testing. |
| `phase2/tests/test_engine.py` | Scheduler tests for lowest-carbon feasible window, inflexible earliest execution, SLA-miss reporting, energy/emissions units and zero-baseline reduction handling. |
| `phase2/tests/test_models.py` | Validation tests for Phase 2 workload/carbon model data. |
| `phase1/application/tests/test_main.py` | FastAPI endpoint and scheduler integration tests. |

**Last reported local test run during this work:** `16 passed`, with one Starlette/httpx deprecation warning. This is a recorded run result, not a guarantee that every future commit or environment will produce the same result.

### Typical local commands

```bash
# Phase 1/API tests (from phase1/application)
python -m pytest -q

# Phase 2 tests (from repository root)
PYTHONPATH=phase2 python -m unittest discover -s phase2/tests -v

# Phase 2 dashboard (after installing phase2/requirements.txt)
streamlit run phase2/dashboard.py
```

The GitHub Actions workflow runs the Phase 1/API pytest suite and Phase 2 unittest suite as separate steps.

---

## 11. Optimization folders: what is and is not implemented

- `phase2/optimization/baselines/earliest_feasible.py`: implemented baseline wrapper.
- `phase2/greenops_scheduler/engine.py`: implemented greedy carbon-aware heuristic.
- `phase2/optimization/milp/README.md`: requirements/checklist only; no MILP solver implementation.
- `phase2/optimization/nsga2/README.md`: design checklist only; no NSGA-II implementation.
- `phase2/optimization/README.md`: overview of these implementation boundaries.

The repository intentionally avoids claiming that the current heuristic reproduces the cited IEEE paper's exact optimization formulation. The full paper's decision variables, objective and constraints must be extracted and validated before making that claim.

---

## 12. Empty placeholder files

The following tracked files are empty `.gitkeep` markers. Their purpose is to keep planned directories visible in Git; they do not contain application logic:

- `phase1/application/.gitkeep`
- `phase1/cicd/.gitkeep`
- `phase1/infrastructure/.gitkeep`
- `phase1/kubernetes/.gitkeep`
- `phase1/monitoring/.gitkeep`
- `phase1/platform/.gitkeep`
- `phase2/carbon_model/.gitkeep`
- `phase2/dashboard/.gitkeep`
- `phase2/datasets/.gitkeep`
- `phase2/energy_model/.gitkeep`
- `phase2/optimization/baselines/.gitkeep`
- `phase2/optimization/milp/.gitkeep`
- `phase2/optimization/nsga2/.gitkeep`
- `phase2/scheduler/.gitkeep`
- `phase2/workload_model/.gitkeep`

---

## 13. Infrastructure and runtime context

The working deployment described during development uses:

- AWS EC2 Ubuntu 24.04, instance type `t3.micro`, region `ap-southeast-2` (Sydney).
- K3s Kubernetes distribution and namespace `greenops`.
- API Deployment `greenops-api` and Kubernetes Service `greenops-api`.
- FastAPI inside the API container on port 8000.
- Streamlit Phase 2 dashboard managed by systemd on port 8502.
- GitHub Actions self-hosted runner for the Kubernetes deployment job.
- AWS IAM instance role for CloudWatch metric reads.
- Open Electricity API key held on the EC2 host in a protected local configuration file; do not commit or publish the key.

The Phase 2 dashboard systemd service is separate from the API Deployment. The API health endpoint was tested successfully inside the pod. The dashboard service was last checked as `active`.

**Security:** never add real API keys, GitHub PATs, AWS credentials, private keys, or secret environment files to this repository. The tracked `.env.example` files are templates only.

---

## 14. GitHub revision and local-only files

This inventory is based on GitHub `main` at commit:

```text
426e14deb0fbbdabd27b0a21d00979e58803d233
```

The following files were observed on the EC2 working copy as local/untracked or modified during development and were **not** included in that GitHub tree snapshot:

- `phase2/dashboard.py` had local modifications (`git status` showed it as modified). The running EC2 dashboard may therefore contain changes not yet pushed to GitHub. Compare the local file with the repository version before assuming they are identical.
- `phase2/dashboard.py.backup` — local backup; not part of the repository.
- `phase2/dashboard.py.backup_before_simulator` — local backup; not part of the repository.
- `phase2/experiments/results/live_replay_history.jsonl` — local historical replay log; not committed in the reviewed revision.
- `phase2/experiments/results/live_replay_history.jsonl.corrupt-backup` — local recovery backup; not committed.

The Python `__pycache__` generated during execution is temporary and excluded by `.gitignore`.

---

## 15. Git commits recorded during the final Phase 2 work

| Commit | Message | Contents |
|---|---|---|
| `4efc94d` | Add repeatable GreenOps scheduling experiments | Added the scenario experiment runner, single-scenario runner and CSV/JSON experiment outputs. |
| `426e14d` | Add WMA and Gatekeeper demonstrations and experiment findings | Added WMA demo, Gatekeeper demo, example Kubernetes annotations and experiment findings report. |

Both commits were pushed to `origin/main` during the work described here.

---

## 16. Final implementation-status summary

### Implemented and exercised

- FastAPI application and health/info endpoints.
- Shared Phase 2 scheduler integrated into the API scheduling endpoint.
- Earliest-feasible baseline and carbon-aware greedy heuristic.
- Workload, slot, carbon-profile and energy-estimation models.
- Open Electricity historical NSW1 intensity integration.
- CloudWatch EC2 CPU metrics integration.
- Streamlit research dashboard on the EC2 host.
- Synthetic single-scenario and three-scenario experiment runners.
- WMA standalone demonstration.
- Gatekeeper RUN NOW/DELAY standalone demonstration.
- Example Kubernetes workload annotations.
- GitHub Actions tests, GHCR build/publish and K3s rollout deployment.
- 16 passing tests in the last reported local run.

### Deliberately not implemented in this small-instance prototype

- Kepler installation and pod-level Joule measurements.
- Full 40-hour AEMO forecast integration.
- Production Gatekeeper that waits until a future slot and then triggers deployment.
- Kubernetes admission controller or scheduler plugin that enforces annotations.
- GitHub Actions deployment gating using Gatekeeper.
- Paper-faithful MILP or NSGA-II.
- Multi-node cloud/edge/fog placement and measured end-to-end workload energy.

### Claims to avoid

Do not describe:
- Historical Open Electricity observations as a 40-hour forecast.
- CloudWatch CPU percentage as energy or Joules.
- Estimated workload energy as Kepler-measured energy.
- Standalone Gatekeeper logic as a production deployment gate.
- The greedy heuristic as MILP/NSGA-II or as globally optimal.
- Scenario C's lower total emissions as a fair saving without disclosing the SLA miss.
- The synthetic scenario results as measured real-world carbon reductions.

**Bottom line:** GreenOps is a working cloud-hosted prototype with a tested scheduling API, live historical grid/EC2 telemetry, an experiment suite, and standalone WMA/Gatekeeper demonstrations. The limits above are explicit design/resource boundaries, not hidden implemented features.
