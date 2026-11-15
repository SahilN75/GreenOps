# GreenOps --- Phase 1 Implementation Report

## 1. Project overview

**Project:** GreenOps\
**Phase:** Phase 1 --- Cloud Platform Foundation and Platform
Engineering\
**Repository:** https://github.com/SahilN75/GreenOps\
**Cloud provider:** Amazon Web Services (AWS)\
**Region:** Asia Pacific (Sydney), `ap-southeast-2`\
**Application:** FastAPI\
**Developer portal:** Streamlit\
**Container registry:** GitHub Container Registry (GHCR)\
**Container orchestration:** K3s (Kubernetes)\
**Infrastructure as Code:** Terraform\
**CI/CD:** GitHub Actions with an EC2 self-hosted runner

GreenOps is a cloud-native platform engineering project. Phase 1
establishes the cloud infrastructure, application packaging, automated
testing and image publishing, Kubernetes deployment, infrastructure
provisioning, and a developer-facing portal. This foundation is intended
to support the energy-, carbon-, and SLA-aware workload scheduling
research planned for Phase 2.

**Scope note:** Phase 1 implements the cloud platform foundation. It
does not yet implement the Phase 2 energy/carbon-aware scheduling
algorithms or claim measured data-centre energy consumption.

## 2. Phase 1 objectives

1.  Provision a cloud-hosted Linux environment on AWS.
2.  Containerize the GreenOps API using Docker.
3.  Expose application endpoints through FastAPI.
4.  Automate testing, Docker image building, and image publishing using
    a CI pipeline.
5.  Store versioned container images in GHCR.
6.  Establish a Kubernetes environment for container orchestration.
7.  Provision Kubernetes resources through Terraform.
8.  Implement Continuous Deployment (CD) after a successful build.
9.  Build a Streamlit developer portal for API and Kubernetes
    information.
10. Collect implementation evidence and operational information.

## 3. Cloud infrastructure --- AWS EC2

An AWS EC2 virtual machine was provisioned as the cloud host.

  Configuration                                 Implemented value
  --------------------------------------------- -------------------------------
  Instance name                                 `greenops-server`
  Operating system                              Ubuntu Server 24.04 LTS
  Instance type                                 `t3.micro`
  Region                                        `ap-southeast-2` (Sydney)
  Public IPv4 recorded during implementation    `52.62.9.242`
  Private IPv4 recorded during implementation   `172.31.32.41`
  Root EBS volume                               Expanded from 8 GiB to 16 GiB

The root EBS volume was expanded after the initial 8 GiB filesystem ran
short of space during GitHub Actions runner setup. The EBS volume was
modified to 16 GiB, and the Linux partition and filesystem were expanded
using `growpart` and `resize2fs`.

The instance security group was configured for required access. SSH
access was restricted rather than opened to the entire internet.
Application ports were configured for testing access.

**Operational consideration:** The EC2 instance is a small,
resource-constrained host. Kubernetes, the API, the self-hosted runner,
and the developer portal share its CPU and memory. The implementation
therefore uses modest resource requests and limits and avoids a
heavyweight monitoring stack.

## 4. Application development --- FastAPI

The GreenOps application was implemented as a FastAPI service in
`phase1/application/`.

  -------------------------------------------------------------------------------
  Endpoint                                    Purpose
  ------------------------------------------- -----------------------------------
  `GET /`                                     Root endpoint

  `GET /health`                               Health check

  `GET /api/v1/info`                          Application/platform information

  `GET /api/v1/deployments`                   List deployment records

  `POST /api/v1/deployments`                  Create a deployment record

  `GET /api/v1/deployments/{deployment_id}`   Retrieve a deployment record
  -------------------------------------------------------------------------------

The deployment-record API accepts information such as an application
name, container image, CPU allocation, and memory allocation. A sample
request used during testing was:

``` json
{
  "application_name": "greenops-demo",
  "image": "nginx:latest",
  "cpu_cores": 0.5,
  "memory_mb": 512
}
```

The API returns a deployment record and a generated deployment
identifier. The current deployment-record storage is in-memory, not a
persistent database-backed deployment store.

The application was tested locally and later run as a Docker container
and as a Kubernetes workload. FastAPI interactive documentation is
available at `/docs` on the API host.

## 5. Containerization --- Docker

A Dockerfile was created for the FastAPI application under
`phase1/application/`. Dependencies are defined in its
`requirements.txt`.

The image is published to GHCR as:

`ghcr.io/sahiln75/greenops-api`

The `latest` tag is published for convenience, and the GitHub Actions
workflow also publishes a commit-specific image tag based on the Git
commit SHA. The Kubernetes deployment uses the commit-specific tag
during automated deployment.

Docker was installed on EC2 and verified with a successful `hello-world`
container test. The GreenOps API container was also run and checked
through its health endpoint.

## 6. Continuous Integration --- GitHub Actions

The workflow is stored at `.github/workflows/ci-cd.yml`.

The CI pipeline is triggered by pushes and pull requests targeting
`main`. It contains an automated test job followed by a Docker image
build-and-publish job.

### 6.1 Automated testing

The test job checks out the repository, sets up Python 3.12, installs
application dependencies, and runs `pytest` from `phase1/application`.

The workflow successfully executed the project's six automated tests.

### 6.2 Docker image build and publish

After tests succeed, the build-and-publish job authenticates to GHCR
using the workflow's `GITHUB_TOKEN`, configures Docker Buildx, builds
using `phase1/application` as the build context, and publishes:

-   `ghcr.io/sahiln75/greenops-api:latest`
-   `ghcr.io/sahiln75/greenops-api:<commit-sha>`

The GHCR package was made public so Kubernetes can pull the image
without a private-registry pull secret. The package page shows the
published image versions.

## 7. Self-hosted GitHub Actions runner

A GitHub Actions self-hosted runner was installed on EC2 and registered
to the GreenOps repository.

  Setting                    Value
  -------------------------- -------------------------------------------------
  Runner name                `greenops-ec2`
  Operating system           Linux
  Architecture               x64
  Runner version installed   `2.338.2`
  Runner service             systemd
  Service name               `actions.runner.SahilN75-GreenOps.greenops-ec2`

The runner was installed and started as a system service. Its service
status showed it was active, connected to GitHub, and listening for
jobs.

The runner allows the deployment workflow to execute Kubernetes commands
against the K3s cluster on the same EC2 host. It uses the standard
`self-hosted`, `Linux`, and `X64` labels.

**Security note:** Runner registration tokens are temporary secrets.
Never commit them to the repository or include them in screenshots or
documentation.

## 8. Container orchestration --- K3s / Kubernetes

K3s was installed on EC2 to provide a lightweight Kubernetes cluster
suitable for the available host resources. `kubectl get nodes` verified
that the EC2 node reported `Ready`.

The cluster includes K3s system components such as CoreDNS and the
local-path storage provisioner. Traefik, ServiceLB, and metrics-server
were disabled during installation to reduce resource overhead.

### 8.1 Kubernetes workloads

  --------------------------------------------------------------------------
  Namespace               Workload                   Purpose
  ----------------------- -------------------------- -----------------------
  `greenops`              `greenops-api`             GreenOps FastAPI
                                                     application

  `greenops`              `terraform-demo`           Terraform-provisioned
                                                     demonstration
                                                     deployment

  `default`               `greenops-demo`            Nginx demonstration
                                                     deployment

  `kube-system`           `coredns`                  Cluster DNS

  `kube-system`           `local-path-provisioner`   Local persistent-volume
                                                     provisioning
  --------------------------------------------------------------------------

The GreenOps API deployment uses the GHCR image
`ghcr.io/sahiln75/greenops-api`. Resource requests and limits were
configured for the API container to reduce the risk of exhausting the
small EC2 host.

### 8.2 Kubernetes Service

A `ClusterIP` Service named `greenops-api` was created in the `greenops`
namespace.

  Property                                    Value
  ------------------------------------------- ----------------
  Service                                     `greenops-api`
  Namespace                                   `greenops`
  Type                                        `ClusterIP`
  Port                                        `8000`
  Target port                                 `8000`
  Cluster IP recorded during implementation   `10.43.39.178`

The Service provides internal cluster networking; it is not a public
LoadBalancer endpoint.

### 8.3 API verification inside Kubernetes

The API was tested from a temporary Kubernetes pod using the internal
service DNS name:

`greenops-api.greenops.svc.cluster.local:8000/health`

The request returned a healthy JSON response:

``` json
{
  "status": "healthy",
  "timestamp": "2026-11-15T16:22:21.368711+00:00"
}
```

The deployment rollout completed successfully. Application logs showed
Uvicorn started and health-check requests returned HTTP 200.

Some old demonstration pods were evicted while operating on the
resource-constrained node. Failed pods were cleaned up. The API and
Terraform demonstration deployments were verified as available during
final checks.

## 9. Infrastructure as Code --- Terraform

Terraform was installed on EC2 and used to provision Kubernetes
resources.

The Terraform configuration was created on the EC2 host under
`~/greenops-terraform/main.tf`. It uses the Kubernetes provider and the
K3s kubeconfig at `/home/ubuntu/.kube/config`.

The implemented configuration provisions: 1. A Kubernetes namespace
named `greenops`. 2. A demonstration Nginx deployment named
`terraform-demo` in that namespace.

The configuration was initialized and validated using `terraform init`
and `terraform validate`, followed by a plan and apply. The successful
apply reported:

``` text
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
```

This demonstrates Infrastructure as Code (IaC): Kubernetes
infrastructure is described declaratively and provisioned through
Terraform rather than created only through manual console operations.

**Repository note:** The Terraform configuration was created on EC2. If
it has not yet been committed to GitHub, add the configuration and safe
supporting files to the repository before treating it as
version-controlled project source. Do not commit kubeconfig files,
private keys, credentials, or Terraform state containing secrets.

## 10. Continuous Deployment --- Kubernetes rollout

A deployment job was added to `.github/workflows/ci-cd.yml`.

The job waits for `build-and-publish`, runs only for pushes to `main`,
uses the EC2 self-hosted runner, updates the `greenops-api` Kubernetes
deployment to the image tagged with the current commit SHA, and waits
for the Kubernetes rollout to complete.

The implemented sequence is:

**Code push → Automated tests → Docker build → GHCR publish → Kubernetes
deployment → Rollout verification**

The final demonstrated GitHub Actions run showed all three jobs passing:

  Job                              Result
  -------------------------------- ---------
  Run Automated Tests              Success
  Build and Publish Docker Image   Success
  Deploy to Kubernetes             Success

The recorded workflow duration was approximately 1 minute 45 seconds.

## 11. Platform Engineering --- Streamlit Developer Portal

A Streamlit-based developer portal was created on EC2 under
`~/greenops-dashboard/`.

The portal provides a lightweight interface for viewing: - GreenOps API
health information. - API deployment records. - Kubernetes node
information. - Kubernetes pod information. - Kubernetes namespaces. - A
refresh control.

The dashboard uses Python packages including Streamlit and Requests.
Kubernetes information is retrieved using `kubectl` with the EC2 user's
kubeconfig.

The dashboard was successfully opened in a browser during
implementation. It brings application and cluster information into one
developer-facing interface.

The portal is a basic platform dashboard, not a full observability
platform or production-grade monitoring solution.

## 12. Monitoring and operational checks

The following lightweight checks were used:

  --------------------------------------------------------------------------------------------------
  Area                                Check
  ----------------------------------- --------------------------------------------------------------
  Host memory and swap                `free -h`

  Disk capacity                       `df -h /`

  Docker containers                   `docker ps`, `docker stats --no-stream`

  Kubernetes node                     `kubectl get nodes`

  Kubernetes workloads                `kubectl get deployments -A`, `kubectl get pods -A`

  Kubernetes Services                 `kubectl get services -A`

  Application health                  `GET /health`

  Application logs                    `kubectl logs deployment/greenops-api -n greenops`

  Deployment rollout                  `kubectl rollout status deployment/greenops-api -n greenops`

  K3s service                         `systemctl status k3s`

  GitHub Actions runner               `sudo ./svc.sh status`
  --------------------------------------------------------------------------------------------------

A text evidence file was generated on EC2 at
`/home/ubuntu/greenops-evidence.txt`. It records system memory, disk
usage, Docker container status, Kubernetes node status, deployments,
pods, Services, API rollout status, and API logs. It was copied to the
local project folder.

**Monitoring limitation:** metrics-server was disabled to conserve
resources. These checks provide basic operational visibility, but not
historical metrics, time-series dashboards, distributed tracing, or
alerting.

## 13. Final architecture

``` mermaid
flowchart TD
    A[Developer pushes code to GitHub] --> B[GitHub Actions CI]
    B --> C[Install dependencies and run pytest]
    C --> D[Build Docker image]
    D --> E[Publish image to GHCR]
    E --> F[GitHub Actions CD job]
    F --> G[Self-hosted runner on AWS EC2]
    G --> H[K3s Kubernetes cluster]
    H --> I[GreenOps FastAPI Deployment]
    I --> J[ClusterIP Service :8000]
    K[Terraform] --> H
    L[Streamlit Developer Portal] --> M[FastAPI health and deployment endpoints]
    L --> N[Kubernetes node, pod and namespace information]
    O[Lightweight host and cluster checks] --> L
```

## 14. Evidence collected

The Phase 1 evidence folder contains:

  -----------------------------------------------------------------------
  Evidence file                       Demonstrates
  ----------------------------------- -----------------------------------
  `GitHubCICD.png`                    Successful GitHub Actions test,
                                      build/publish, and deployment jobs

  `Kubernetes_deployment.png`         Kubernetes deployments and pods

  `Streamlit.png`                     GreenOps developer portal

  `greenops-evidence.txt`             Host, Docker, Kubernetes, rollout,
                                      and API log output

  `GHCR_Image.png`                    Published GHCR package and image
                                      versions

  `AWS_EC2.png`                       AWS EC2 instance configuration and
                                      status

  `Terraform.png`                     Successful Terraform provisioning

  `FastAPI_Docs.png`                  FastAPI interactive API
                                      documentation
  -----------------------------------------------------------------------

## 15. Limitations and follow-up work

These scope boundaries should be stated accurately in the report and
presentation.

1.  **Single-node cluster:** K3s runs on one EC2 instance. This is a
    development/demo environment, not a highly available production
    cluster.
2.  **Resource constraints:** The `t3.micro` host has limited memory.
    Some demonstration pods were evicted during resource pressure.
    Resource requests and limits were applied to the GreenOps API, and
    failed pods were cleaned up.
3.  **In-memory deployment records:** API deployment records are held in
    memory and are lost when the application process restarts.
    Persistent storage/database integration is future work.
4.  **Basic monitoring:** Host and Kubernetes status checks are
    implemented, but Prometheus, Grafana, metrics-server, alerting, and
    historical observability are not part of the completed
    implementation.
5.  **Internal API Service:** The Kubernetes `greenops-api` Service is
    `ClusterIP`, so it is reachable inside the cluster. External access
    during testing was also provided through the separately exposed host
    Docker API port, subject to EC2 security-group rules.
6.  **Terraform location:** The Terraform configuration was created on
    EC2. Confirm that it is committed to Git if repository-based
    reproducibility is required.
7.  **Energy/carbon scheduling:** Phase 1 provides the platform
    foundation only. Energy modelling, carbon-intensity-aware
    scheduling, SLA-aware optimization, and scheduling algorithm
    comparisons belong to Phase 2.
8.  **Cloud energy claims:** Future energy or carbon values should be
    identified as estimates based on stated assumptions unless actual
    provider-level energy measurements are available.

## 16. Phase 1 completion summary

Phase 1 established a working cloud-native platform foundation for
GreenOps. An AWS EC2 instance hosts the FastAPI application, Docker
runtime, K3s Kubernetes cluster, Terraform tooling, GitHub Actions
self-hosted runner, and Streamlit developer portal.

The GitHub Actions pipeline successfully runs automated tests, builds
and publishes a Docker image to GHCR, and deploys the commit-specific
image to Kubernetes. The GreenOps API deployment was verified through a
successful Kubernetes rollout, application logs, and an internal
`/health` request returning a healthy response.

Terraform was used to provision Kubernetes resources, and the Streamlit
portal provides a lightweight developer-facing view of API and cluster
status. The implementation demonstrates platform engineering practices,
Infrastructure as Code, containerization, Kubernetes orchestration,
Continuous Integration, Continuous Deployment, and basic operational
visibility.

This Phase 1 foundation is the infrastructure base on which Phase 2 can
implement and evaluate energy-efficient, carbon-aware, and SLA-aware
workload scheduling.

------------------------------------------------------------------------

## Appendix A --- Useful verification commands

``` bash
# Host resources
free -h
df -h /

# Docker
docker ps
docker stats --no-stream

# Kubernetes
sudo kubectl get nodes
sudo kubectl get deployments -A
sudo kubectl get pods -A
sudo kubectl get services -A

# GreenOps API
sudo kubectl rollout status deployment/greenops-api -n greenops
sudo kubectl logs deployment/greenops-api -n greenops --tail=20

# K3s service
sudo systemctl status k3s

# GitHub Actions runner service
sudo ./svc.sh status
```

## Appendix B --- Recommended repository structure

Check that the Git repository contains the source and configuration
needed to reproduce the implementation:

``` text
GreenOps/
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── docs/
│   ├── ARCHITECTURE.md
│   ├── PROJECT_PLAN.md
│   └── PHASE1_IMPLEMENTATION.md
├── phase1/
│   ├── application/
│   │   ├── app/
│   │   ├── requirements.txt
│   │   ├── Dockerfile
│   │   └── tests
│   ├── infrastructure/
│   ├── kubernetes/
│   └── platform/
├── research/
├── .env.example
├── .gitignore
└── README.md
```

Never commit `.env` files containing secrets, private SSH keys, GitHub
runner registration tokens, kubeconfig credentials, cloud access keys,
or sensitive Terraform state.
