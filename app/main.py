from fastapi import FastAPI
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Refund
from app.schemas import RefundCreate, RefundOut

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/refunds", response_model=RefundOut, status_code=201)
def create_refund(payload: RefundCreate, db: Session = Depends(get_db)):
    refund = Refund(**payload.model_dump())
    db.add(refund)
    db.commit()
    db.refresh(refund)
    return refund

@app.get("/refunds/{refund_id}", response_model=RefundOut)
def get_refund(refund_id: int, db: Session = Depends(get_db)):
    refund = db.get(Refund, refund_id)
    if refund is None:
        raise HTTPException(status_code=404, detail="Refund not found")
    return refund
