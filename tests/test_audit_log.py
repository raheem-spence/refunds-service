import uuid
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def make_refund():
    r = client.post(
        "/refunds",
        json={"order_id": "1", "amount": "10.00"},
        headers={"Idempotency-Key": str(uuid.uuid4())},
    )
    return r.json()["id"]

def test_history_records_each_change():
    rid = make_refund()
    client.post(f"/refunds/{rid}/status", json={"status": "approved"})
    client.post(f"/refunds/{rid}/status", json={"status": "paid"})

    r = client.get(f"/refunds/{rid}/history")
    assert r.status_code == 200
    changes = [(e["from_status"], e["to_status"]) for e in r.json()]
    assert changes == [("pending", "approved"), ("approved", "paid")]

def test_rejected_change_is_not_logged():
    rid = make_refund()
    r = client.post(f"/refunds/{rid}/status", json={"status": "paid"})
    assert r.status_code == 409

    assert client.get(f"/refunds/{rid}/history").json() == []

def test_history_of_missing_refund_is_404():
    assert client.get("/refunds/00000000000/history").status_code == 404