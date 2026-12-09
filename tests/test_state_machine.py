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

def test_pending_to_approved_to_paid():
    rid = make_refund()
    assert client.post(f"/refunds/{rid}/status", json={"status": "approved"}).status_code == 200
    r = client.post(f"/refunds/{rid}/status", json={"status": "paid"})
    assert r.json()["status"] == "paid"

def test_cannot_skip_approval():
    rid = make_refund()
    r = client.post(f"/refunds/{rid}/status", json={"status": "paid"})
    assert r.status_code == 409

def test_paid_is_final():
    rid = make_refund()
    client.post(f"/refunds/{rid}/status", json={"status": "approved"})
    client.post(f"/refunds/{rid}/status", json={"status": "paid"})
    r = client.post(f"/refunds/{rid}/status", json={"status": "failed"})
    assert r.status_code == 409

def test_unknown_status_is_422():
    rid = make_refund()
    r = client.post(f"/refunds/{rid}/status", json={"status": "banana"})
    assert r.status_code == 422