import streamlit as st
import requests
import subprocess

API = "http://127.0.0.1:8000"

st.set_page_config(page_title="GreenOps Portal", page_icon="🌱", layout="wide")
st.title("🌱 GreenOps Developer Portal")
st.caption("Cloud-native workload management dashboard")

if st.button("Refresh Dashboard"):
    st.rerun()

try:
    health = requests.get(f"{API}/health", timeout=3)
    deployments = requests.get(f"{API}/api/v1/deployments", timeout=3).json()

    st.success("GreenOps API is healthy")
    st.metric("Total Deployments", deployments.get("total", 0))
    st.json(deployments)

except Exception as e:
    st.error(f"API unavailable: {e}")

st.subheader("Kubernetes Cluster")

for title, command in [
    ("Nodes", ["kubectl", "get", "nodes"]),
    ("Pods", ["kubectl", "get", "pods", "-A"]),
    ("Namespaces", ["kubectl", "get", "namespaces"])
]:
    st.write(f"**{title}**")
    result = subprocess.run(
        [command[0], "--kubeconfig=/home/ubuntu/.kube/config", *command[1:]],
        capture_output=True, text=True
    )
    st.code(result.stdout or result.stderr)

