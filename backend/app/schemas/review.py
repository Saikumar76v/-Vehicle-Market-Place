from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime

from app.schemas.user import UserPublic
from app.schemas.vehicle import VehicleListResponse


class ReviewBase(BaseModel):
    rating: int
    title: Optional[str] = None
    comment: Optional[str] = None
    
    @validator('rating')
    def validate_rating(cls, v):
        if v < 1 or v > 5:
            raise ValueError('Rating must be between 1 and 5')
        return v


class ReviewCreate(ReviewBase):
    transaction_id: int
    reviewee_id: int  # Who is being reviewed
    review_type: str  # "buyer_to_seller" or "seller_to_buyer"


class ReviewUpdate(BaseModel):
    rating: Optional[int] = None
    title: Optional[str] = None
    comment: Optional[str] = None
    
    @validator('rating')
    def validate_rating(cls, v):
        if v is not None and (v < 1 or v > 5):
            raise ValueError('Rating must be between 1 and 5')
        return v


class ReviewResponse(ReviewBase):
    id: int
    transaction_id: int
    vehicle_id: int
    reviewer_id: int
    reviewee_id: int
    review_type: str
    is_public: bool
    is_verified: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Relations
    reviewer: UserPublic
    reviewee: UserPublic
    vehicle: VehicleListResponse

    class Config:
        from_attributes = True


class ReviewSummary(BaseModel):
    total_reviews: int
    average_rating: float
    rating_distribution: dict  # {1: count, 2: count, ...}
    recent_reviews: list  # List of recent reviews
