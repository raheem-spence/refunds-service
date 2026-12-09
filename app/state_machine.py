from enum import Enum

class RefundStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    PAID = "paid"
    FAILED = "failed"

ALLOWED = {
    RefundStatus.PENDING: {RefundStatus.APPROVED, RefundStatus.FAILED},
    RefundStatus.APPROVED: {RefundStatus.PAID, RefundStatus.FAILED},
    RefundStatus.PAID: set(),
    RefundStatus.FAILED: set(),
}

def can_transition(current: str, new: RefundStatus) -> bool:
    return new in ALLOWED[RefundStatus(current)]