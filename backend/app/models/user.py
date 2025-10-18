from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.db.base import Base


class UserRole(str, enum.Enum):
    BUYER = "buyer"
    SELLER = "seller"
    ADMIN = "admin"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    phone = Column(String)
    location = Column(String)
    role = Column(Enum(UserRole), default=UserRole.BUYER)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    avatar_url = Column(String)
    rating = Column(Integer, default=0)  # Average rating * 100 (to avoid floats)
    total_ratings = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    vehicles = relationship("Vehicle", back_populates="owner")
    sent_offers = relationship("Offer", back_populates="buyer", foreign_keys="Offer.buyer_id")
    received_offers = relationship("Offer", back_populates="seller", foreign_keys="Offer.seller_id")
    buyer_transactions = relationship("Transaction", back_populates="buyer", foreign_keys="Transaction.buyer_id")
    seller_transactions = relationship("Transaction", back_populates="seller", foreign_keys="Transaction.seller_id")
    given_reviews = relationship("Review", back_populates="reviewer", foreign_keys="Review.reviewer_id")
    received_reviews = relationship("Review", back_populates="reviewee", foreign_keys="Review.reviewee_id")
