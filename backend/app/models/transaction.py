from sqlalchemy import Column, Integer, String, DateTime, Enum, Text, DECIMAL, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.db.base import Base


class TransactionStatus(str, enum.Enum):
    PENDING = "pending"
    PAYMENT_PENDING = "payment_pending"
    PAID = "paid"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    offer_id = Column(Integer, ForeignKey("offers.id"), nullable=False)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    buyer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    seller_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Transaction details
    amount = Column(DECIMAL(10, 2), nullable=False)
    platform_fee = Column(DECIMAL(10, 2), default=0)  # Platform commission
    seller_amount = Column(DECIMAL(10, 2), nullable=False)  # Amount seller receives
    
    # Payment
    stripe_payment_intent_id = Column(String)  # Stripe PaymentIntent ID
    payment_method = Column(String, default="stripe")
    status = Column(Enum(TransactionStatus), default=TransactionStatus.PENDING, index=True)
    
    # Escrow simulation
    escrow_released = Column(Boolean, default=False)
    escrow_released_at = Column(DateTime(timezone=True))
    
    # Notes
    notes = Column(Text)
    cancellation_reason = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True))

    # Relationships
    offer = relationship("Offer", back_populates="transaction")
    vehicle = relationship("Vehicle")
    buyer = relationship("User", back_populates="buyer_transactions", foreign_keys=[buyer_id])
    seller = relationship("User", back_populates="seller_transactions", foreign_keys=[seller_id])
    reviews = relationship("Review", back_populates="transaction")
