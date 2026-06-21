import httpx
from app.config import settings

BASE_URL = f"http://127.0.0.1:{settings.port}"

def _test_health():
    with httpx.Client() as client:
        resp = client.get(f"{BASE_URL}/api/health")
        return resp

def _test_validation():
    payload = {"name": "A", "phone": "123", "email": "bad", "comment": "short"}
    with httpx.Client() as client:
        resp = client.post(f"{BASE_URL}/api/contact", json=payload)
        return resp

def _test_metrics():
    with httpx.Client() as client:
        resp = client.get(f"{BASE_URL}/api/metrics")
        return resp

def _test_contacts():
    with httpx.Client() as client:
        resp = client.get(f"{BASE_URL}/api/contacts?limit=5")
        return resp

def run_all_tests_sync():
    results = []

    resp = _test_health()
    results.append({
        "name": "Health Check",
        "status": "passed" if resp.status_code == 200 else "failed",
        "details": resp.json()
    })

    resp = _test_validation()
    data = resp.json()
    results.append({
        "name": "Validation (422)",
        "status": "passed" if (resp.status_code == 422 and "detail" in data) else "failed",
        "details": "Correct 422 response" if resp.status_code == 422 else f"Status {resp.status_code}"
    })

    resp = _test_metrics()
    data = resp.json()
    results.append({
        "name": "Metrics Endpoint",
        "status": "passed" if (resp.status_code == 200 and "total_contacts" in data) else "failed",
        "details": data if resp.status_code == 200 else f"Status {resp.status_code}"
    })

    resp = _test_contacts()
    data = resp.json()
    results.append({
        "name": "Contacts Endpoint",
        "status": "passed" if (resp.status_code == 200 and "contacts" in data) else "failed",
        "details": f"Returned {len(data['contacts'])} contacts" if resp.status_code == 200 else f"Status {resp.status_code}"
    })

    return results