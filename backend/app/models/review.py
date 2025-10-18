from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.db.base import Base


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # Who is writing the review
    reviewee_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # Who is being reviewed
    
    # Review content
    rating = Column(Integer, nullable=False)  # 1-5 stars
    title = Column(String)
    comment = Column(Text)
    
    # Review type (buyer reviewing seller or vice versa)
    review_type = Column(String, nullable=False)  # "buyer_to_seller" or "seller_to_buyer"
    
    # Status
    is_public = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=True)  # Reviews from completed transactions are verified
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    transaction = relationship("Transaction", back_populates="reviews")
    vehicle = relationship("Vehicle", back_populates="reviews")
    reviewer = relationship("User", back_populates="given_reviews", foreign_keys=[reviewer_id])
    reviewee = relationship("User", back_populates="received_reviews", foreign_keys=[reviewee_id])
