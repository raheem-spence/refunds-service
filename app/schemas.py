# schemas.py defines the shape of data going in and out of the API (Pydantic). Like DTOs in Java

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field
from app.state_machine import RefundStatus

class RefundCreate(BaseModel):
    order_id: str = Field(min_length=1, max_length=64)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: str = Field(default="USD", min_length=3, max_length=3)

class RefundOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: str
    amount: Decimal
    currency: str
    status: str
    created_at: datetime

# BaseModel is a Pydantic class. It describes the shape of incoming data and validates it.
# so StatusChange says the status field must be a member of the RefundStatus class  which is the enum with the four allowed values
# a bad value like "banana" gets rejected automatically with a 422

# FastAPI converts the incoming text into that member
class StatusChange(BaseModel):
    status: RefundStatus

class RefundEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    refund_id: int
    from_status: str
    to_status: str
    created_at: datetime