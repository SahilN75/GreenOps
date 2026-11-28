import pytest
from fastapi.testclient import TestClient
from app.main import app, deployments

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_deployments():
    deployments.clear()
    yield
    deployments.clear()

def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["project"] == "GreenOps"

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_create_deployment():
    response = client.post("/api/v1/deployments", json={
        "application_name": "test-app", "image": "nginx:latest",
        "cpu_cores": 0.5, "memory_mb": 512
    })
    assert response.status_code == 201
    assert response.json()["status"] == "PENDING"

def test_list_deployments():
    client.post("/api/v1/deployments", json={
        "application_name": "test-app", "image": "nginx:latest",
        "cpu_cores": 0.5, "memory_mb": 512
    })
    response = client.get("/api/v1/deployments")
    assert response.status_code == 200
    assert response.json()["total"] == 1

def test_invalid_cpu():
    response = client.post("/api/v1/deployments", json={
        "application_name": "test-app", "image": "nginx:latest",
        "cpu_cores": 5, "memory_mb": 512
    })
    assert response.status_code == 422

def test_missing_deployment():
    response = client.get("/api/v1/deployments/nonexistent")
    assert response.status_code == 404

def test_api_calls_shared_greenops_scheduler():
    response = client.post("/api/v1/schedule", json={
        "strategy": "greenops",
        "slot_hours": 1,
        "workloads": [{
            "workload_id": "batch-a", "release_slot": 0,
            "duration_slots": 1, "deadline_slot": 3,
            "average_power_w": 100, "flexible": True
        }],
        "slots": [
            {"index": 0, "carbon_intensity": 500},
            {"index": 1, "carbon_intensity": 200},
            {"index": 2, "carbon_intensity": 300}
        ]
    })
    assert response.status_code == 200
    body = response.json()
    assert body["summary"]["scheduled"] == 1
    assert body["schedule"][0]["start_slot"] == 1
    assert body["schedule"][0]["carbon_g"] == 20.0

def test_api_rejects_unknown_strategy():
    response = client.post("/api/v1/schedule", json={
        "strategy": "unknown",
        "workloads": [{
            "workload_id": "x", "release_slot": 0,
            "duration_slots": 1, "deadline_slot": 1,
            "average_power_w": 10
        }],
        "slots": [{"index": 0, "carbon_intensity": 100}]
    })
    assert response.status_code == 422
