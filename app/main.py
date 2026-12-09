from fastapi import FastAPI
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

import hashlib
from fastapi import Header
from sqlalchemy.exc import IntegrityError

from app.db import get_db
from app.models import Refund
from app.schemas import RefundCreate, RefundOut

from app.schemas import StatusChange
from app.state_machine import can_transition

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/refunds", response_model=RefundOut, status_code=201)
def create_refund(
        payload: RefundCreate,
        idempotency_key: str | None = Header(default=None),
        db: Session = Depends(get_db)
):
    request_hash = None
    if idempotency_key:
        request_hash = hashlib.sha256(
            payload.model_dump_json().encode()
        ).hexdigest()
        existing = (
            db.query(Refund)
            .filter(Refund.idempotency_key == idempotency_key)
            .first()
        )

        if existing:
            if existing.request_hash != request_hash:
                raise HTTPException(409, "Idempotency-Key reused with a different request")
            return existing

    refund = Refund(
        order_id=payload.order_id,
        amount=payload.amount,
        currency=payload.currency,
        idempotency_key=idempotency_key,
        request_hash=request_hash,
    )

    db.add(refund)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = (
            db.query(Refund)
            .filter(Refund.idempotency_key == idempotency_key)
            .first()
        )
        if existing and existing.request_hash == request_hash:
            return existing
        raise HTTPException(409, "Idempotency-Key conflict")
    db.refresh(refund)
    return refund


@app.get("/refunds/{refund_id}", response_model=RefundOut)
def get_refund(refund_id: int, db: Session = Depends(get_db)):
    refund = db.get(Refund, refund_id)
    if refund is None:
        raise HTTPException(status_code=404, detail="Refund not found")
    return refund

@app.post("/refunds/{refund_id}/status", response_model=RefundOut)
def change_status(refund_id: int, change: StatusChange, db: Session = Depends(get_db)):
    refund = db.get(Refund, refund_id)
    if refund is None:
        raise HTTPException(404, "Refund not found")
    if not can_transition(refund.status, change.status):
        raise HTTPException(
            409, f"Cannot move from {refund.status} to {change.status.value}"
        )
    refund.status = change.status.value
    db.commit()
    db.refresh(refund)
    return refund

