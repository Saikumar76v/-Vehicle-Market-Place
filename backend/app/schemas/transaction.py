from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal
from enum import Enum

from app.schemas.user import UserPublic
from app.schemas.vehicle import VehicleListResponse


class TransactionStatus(str, Enum):
    PENDING = "pending"
    PAYMENT_PENDING = "payment_pending"
    PAID = "paid"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class TransactionBase(BaseModel):
    amount: Decimal
    notes: Optional[str] = None


class TransactionCreate(TransactionBase):
    offer_id: int


class TransactionUpdate(BaseModel):
    notes: Optional[str] = None
    cancellation_reason: Optional[str] = None


class TransactionResponse(TransactionBase):
    id: int
    offer_id: int
    vehicle_id: int
    buyer_id: int
    seller_id: int
    platform_fee: Decimal
    seller_amount: Decimal
    stripe_payment_intent_id: Optional[str] = None
    payment_method: str
    status: TransactionStatus
    escrow_released: bool
    escrow_released_at: Optional[datetime] = None
    cancellation_reason: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Relations
    buyer: UserPublic
    seller: UserPublic
    vehicle: VehicleListResponse

    class Config:
        from_attributes = True


class PaymentIntentCreate(BaseModel):
    transaction_id: int


class PaymentIntentResponse(BaseModel):
    client_secret: str
    payment_intent_id: str
