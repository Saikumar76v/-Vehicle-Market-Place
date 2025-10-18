from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Text, DECIMAL, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.db.base import Base


class VehicleType(str, enum.Enum):
    CAR = "car"
    TRUCK = "truck"
    SUV = "suv"
    VAN = "van"
    MOTORCYCLE = "motorcycle"
    OTHER = "other"


class VehicleCondition(str, enum.Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"


class VehicleStatus(str, enum.Enum):
    ACTIVE = "active"
    PENDING = "pending"
    SOLD = "sold"
    INACTIVE = "inactive"


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Vehicle basic info
    make = Column(String, nullable=False, index=True)
    model = Column(String, nullable=False, index=True)
    year = Column(Integer, nullable=False, index=True)
    vehicle_type = Column(Enum(VehicleType), nullable=False, index=True)
    condition = Column(Enum(VehicleCondition), nullable=False, index=True)
    
    # Pricing
    price = Column(DECIMAL(10, 2), nullable=False, index=True)
    negotiable = Column(Boolean, default=True)
    
    # Details
    mileage = Column(Integer)
    fuel_type = Column(String)  # gasoline, diesel, electric, hybrid
    transmission = Column(String)  # manual, automatic
    body_color = Column(String)
    vin = Column(String)
    registration_number = Column(String)
    
    # Location
    location = Column(String, nullable=False, index=True)
    city = Column(String, index=True)
    state = Column(String, index=True)
    zip_code = Column(String)
    
    # Description
    title = Column(String, nullable=False)
    description = Column(Text)
    
    # Images
    main_image = Column(String)  # URL to main image
    
    # Status
    status = Column(Enum(VehicleStatus), default=VehicleStatus.ACTIVE, index=True)
    is_featured = Column(Boolean, default=False)
    views_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    owner = relationship("User", back_populates="vehicles")
    images = relationship("VehicleImage", back_populates="vehicle", cascade="all, delete-orphan")
    offers = relationship("Offer", back_populates="vehicle", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="vehicle")


class VehicleImage(Base):
    __tablename__ = "vehicle_images"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    image_url = Column(String, nullable=False)
    is_main = Column(Boolean, default=False)
    order = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    vehicle = relationship("Vehicle", back_populates="images")
