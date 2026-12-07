import json
import uuid
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_same_key_same_request_returns_same_refund():
    key = str(uuid.uuid4())
    body = {"order_id": "1", "amount": "10.00"}
    r1 = client.post("/refunds", json=body, headers={"Idempotency-Key": key})
    r2 = client.post("/refunds", json=body, headers={"Idempotency-Key": key})
    assert r1.status_code == 201
    assert r2.json()["id"] == r1.json()["id"]

def test_same_key_different_request_returns_409():
    key = str(uuid.uuid4())
    client.post("/refunds", json={"order_id": "1", "amount": "10.00"},
                headers={"Idempotency-Key": key})
    r = client.post("/refunds", json={"order_id": "1", "amount": "20.00"},
                    headers={"Idempotency-Key": key})
    assert r.status_code == 409
