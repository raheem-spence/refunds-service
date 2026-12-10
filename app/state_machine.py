# enum short for enumeration is a class that defines a fixed set of named choices
from enum import Enum

# the only four statuses allowed for refund are below
# str and Enum are parent classes that RefundStatus inherits from
# str makes each status behave like a string
# Enum makes the class a set of fixed named choices
class RefundStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    PAID = "paid"
    FAILED = "failed"

# dictionary that defines how refund status move from one state to another
 # the keys are a refund status and the values are a set that contain the allowed states the status can move to or an
 # empty set if it's the final state
ALLOWED = {
    RefundStatus.PENDING: {RefundStatus.APPROVED, RefundStatus.FAILED},
    RefundStatus.APPROVED: {RefundStatus.PAID, RefundStatus.FAILED},
    RefundStatus.PAID: set(),
    RefundStatus.FAILED: set(),
}

# colon after a parameter is a type hint and the arrow bool is also a hint
# python ignores them actually, but they are just notes for readability etc.
def can_transition(current: str, new: RefundStatus) -> bool:
    return new in ALLOWED[RefundStatus(current)]