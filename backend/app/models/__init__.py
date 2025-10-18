# Import all models to ensure they are registered with SQLAlchemy
from app.models.user import User
from app.models.vehicle import Vehicle, VehicleImage
from app.models.offer import Offer
from app.models.transaction import Transaction
from app.models.review import Review

__all__ = ["User", "Vehicle", "VehicleImage", "Offer", "Transaction", "Review"]
