from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime
from decimal import Decimal
from enum import Enum

from app.schemas.user import UserPublic
from app.schemas.vehicle import VehicleListResponse


class OfferStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    EXPIRED = "expired"
    WITHDRAWN = "withdrawn"


class OfferBase(BaseModel):
    amount: Decimal
    message: Optional[str] = None
    
    @validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('Offer amount must be greater than 0')
        return v


class OfferCreate(OfferBase):
    vehicle_id: int


class OfferUpdate(BaseModel):
    amount: Optional[Decimal] = None
    message: Optional[str] = None


class OfferResponse(BaseModel):
    response_message: Optional[str] = None


class OfferFull(OfferBase):
    id: int
    vehicle_id: int
    buyer_id: int
    seller_id: int
    status: OfferStatus
    response_message: Optional[str] = None
    responded_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    
    # Relations
    buyer: UserPublic
    seller: UserPublic
    vehicle: VehicleListResponse

    class Config:
        from_attributes = True


class OfferListResponse(BaseModel):
    id: int
    vehicle_id: int
    amount: Decimal
    message: Optional[str] = None
    status: OfferStatus
    created_at: datetime
    expires_at: Optional[datetime] = None
    
    # Relations based on user perspective
    other_party: UserPublic  # buyer for seller, seller for buyer
    vehicle: VehicleListResponse

    class Config:
        from_attributes = True
