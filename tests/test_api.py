from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_incident_and_list():
    # create rule so alerts are "delivered"
    r = client.post("/api/v1/rules", json={
        "name": "Payments high alerts",
        "service": "payments",
        "min_severity": "HIGH",
        "keyword": "latency",
        "enabled": True
    })
    assert r.status_code == 200

    resp = client.post("/api/v1/incidents", json={
        "title": "Payment latency spike",
        "description": "p95 latency > 2s",
        "service": "payments",
        "severity": "HIGH"
    })
    assert resp.status_code == 200
    inc_id = resp.json()["id"]

    lst = client.get("/api/v1/incidents").json()
    assert any(x["id"] == inc_id for x in lst)

    ack = client.post(f"/api/v1/incidents/{inc_id}/ack")
    assert ack.status_code == 200
    assert ack.json()["status"] in ["ACKED", "OPEN"]
