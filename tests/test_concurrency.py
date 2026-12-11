import uuid
from fastapi.testclient import TestClient
from app.main import app
from concurrent.futures import ThreadPoolExecutor
from app.db import SessionLocal
from app.models import Refund

client1 = TestClient(app)
client2 = TestClient(app)

json_body = {"order_id": "1", "amount": "10.00"}

def make_refund(client, body, key):
    r = client.post(
        "/refunds",
        json=body,
        headers={"Idempotency-Key": key},
    )
    return r


def test_concurrent_same_key_creates_one_refund():
    idempotency_key = str(uuid.uuid4())

    with ThreadPoolExecutor(max_workers=2) as executor:
        future1 = executor.submit(make_refund,client1, json_body, idempotency_key)
        future2 = executor.submit(make_refund,client2, json_body, idempotency_key)

        r1 = future1.result()
        r2 = future2.result()

    assert r1.status_code == 201
    assert r2.status_code == 201

    assert r1.json()["id"] == r2.json()["id"]

    db = SessionLocal()
    try:
        existing = (db.query(Refund)
                        .filter(Refund.idempotency_key == idempotency_key)
                        .count())
        assert existing == 1
    finally:
        db.close()


