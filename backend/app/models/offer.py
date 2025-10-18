from sqlalchemy import Column, Integer, String, DateTime, Enum, Text, DECIMAL, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.db.base import Base


class OfferStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    EXPIRED = "expired"
    WITHDRAWN = "withdrawn"


class Offer(Base):
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    buyer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    seller_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Offer details
    amount = Column(DECIMAL(10, 2), nullable=False)
    message = Column(Text)
    status = Column(Enum(OfferStatus), default=OfferStatus.PENDING, index=True)
    
    # Response
    response_message = Column(Text)
    responded_at = Column(DateTime(timezone=True))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    expires_at = Column(DateTime(timezone=True))  # Optional expiration

    # Relationships
    vehicle = relationship("Vehicle", back_populates="offers")
    buyer = relationship("User", back_populates="sent_offers", foreign_keys=[buyer_id])
    seller = relationship("User", back_populates="received_offers", foreign_keys=[seller_id])
    transaction = relationship("Transaction", back_populates="offer", uselist=False)
