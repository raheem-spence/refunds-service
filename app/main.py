from fastapi import FastAPI
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

import hashlib
from fastapi import Header
from sqlalchemy.exc import IntegrityError

from app.db import get_db
from app.models import Refund, RefundEvent
from app.schemas import RefundCreate, RefundOut, RefundEventOut, StatusChange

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


# response_model=RefundOut is the shape of what goes back. Whatever the function returns, FastAPI filters it through
# RefundOut and sends only those fields as JSON
@app.post("/refunds/{refund_id}/status", response_model=RefundOut)

# : int is a type hint that python ignores but FastAPI reads it and turns the URL text "7" for example into the number 7
# if someone sends "abc" instead, FastAPI rejects it with 422 before the code runs

# Depends means "before you run my functions, call get_db, and give me whatever it hands back". Depends tells FastAPI to
# supply the parameter itself by running the function it was given instead of depending on the client
# FastAPI is steps through get_db which is a generator function, essentially a function with a yield that can pause and resume
# a generator function does nothing by itself, it only runs when something steps through itr

# get_db here gives each request its own database session and closes it when the request is done
# the : Session is a hint saying what kind of thing db is

# Session: one short working conversation with the database. You load rows into it as python objects, change them, and
# nothing is saved until committed.
# Each request gets its own session so requests don't trample each other

def change_status(refund_id: int, change: StatusChange, db: Session = Depends(get_db)):
    # db.get looks up one row by its primary key and returns a Refund object, or None if no row exists
    refund = db.get(Refund, refund_id)
    if refund is None:
        raise HTTPException(404, "Refund not found")
    if not can_transition(refund.status, change.status):
        raise HTTPException(
            409, f"Cannot move from {refund.status} to {change.status.value}"
        )

    # refund.status is the current status, as stored in the database
    # change.status is the new status the client asked for
    # 409 means Conflict, the request is valid, but it conflicts with the refund's current state
    # change.status is an enum member, an object and .value gives the plain text inside and .name gives the name of
    # member in my code
    old_status = refund.status
    refund.status = change.status.value
    db.add(RefundEvent(
        refund_id=refund.id,
        from_status=old_status,
        to_status=change.status.value,
    ))

    # this line writes the change to MySQL, until commit the change lives only in the session so think of this line as
    # pressing Save
    # refund update and audit row saved together or not at all
    db.commit()

    # this reloads the refund object from the database, so it holds what MySQL really stored including anything the db
    # filled in itself like an updated timestamp. It makes sure what is returned matches reality
    db.refresh(refund)

    # FastAPI takes the Refund object and shapes it through RefundOut from the decorator then sends it back as JSON
    return refund


@app.get("/refunds/{refund_id}/history", response_model=list[RefundEventOut])
def refund_history(refund_id: int, db: Session = Depends(get_db)):
    if db.get(Refund, refund_id) is None:
        raise HTTPException(404, "Refund not found")
    stmt = (
        select(RefundEvent)
        .where(RefundEvent.refund_id == refund_id)
        .order_by(RefundEvent.id)
    )
    return db.scalars(stmt).all()