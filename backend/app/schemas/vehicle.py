from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from enum import Enum

from app.schemas.user import UserPublic


class VehicleType(str, Enum):
    CAR = "car"
    TRUCK = "truck"
    SUV = "suv"
    VAN = "van"
    MOTORCYCLE = "motorcycle"
    OTHER = "other"


class VehicleCondition(str, Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"


class VehicleStatus(str, Enum):
    ACTIVE = "active"
    PENDING = "pending"
    SOLD = "sold"
    INACTIVE = "inactive"


# Vehicle Image schemas
class VehicleImageBase(BaseModel):
    image_url: str
    is_main: bool = False
    order: int = 0


class VehicleImageCreate(VehicleImageBase):
    pass


class VehicleImageResponse(VehicleImageBase):
    id: int
    vehicle_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Vehicle schemas
class VehicleBase(BaseModel):
    make: str
    model: str
    year: int
    vehicle_type: VehicleType
    condition: VehicleCondition
    price: Decimal
    negotiable: bool = True
    mileage: Optional[int] = None
    fuel_type: Optional[str] = None
    transmission: Optional[str] = None
    body_color: Optional[str] = None
    vin: Optional[str] = None
    registration_number: Optional[str] = None
    location: str
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    title: str
    description: Optional[str] = None
    
    @validator('year')
    def validate_year(cls, v):
        current_year = datetime.now().year
        if v < 1900 or v > current_year + 1:
            raise ValueError(f'Year must be between 1900 and {current_year + 1}')
        return v
    
    @validator('price')
    def validate_price(cls, v):
        if v <= 0:
            raise ValueError('Price must be greater than 0')
        return v


class VehicleCreate(VehicleBase):
    pass


class VehicleUpdate(BaseModel):
    make: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    vehicle_type: Optional[VehicleType] = None
    condition: Optional[VehicleCondition] = None
    price: Optional[Decimal] = None
    negotiable: Optional[bool] = None
    mileage: Optional[int] = None
    fuel_type: Optional[str] = None
    transmission: Optional[str] = None
    body_color: Optional[str] = None
    vin: Optional[str] = None
    registration_number: Optional[str] = None
    location: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[VehicleStatus] = None


class VehicleResponse(VehicleBase):
    id: int
    owner_id: int
    main_image: Optional[str] = None
    status: VehicleStatus
    is_featured: bool
    views_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Relations
    owner: UserPublic
    images: List[VehicleImageResponse] = []

    class Config:
        from_attributes = True


class VehicleListResponse(BaseModel):
    id: int
    make: str
    model: str
    year: int
    vehicle_type: VehicleType
    condition: VehicleCondition
    price: Decimal
    location: str
    title: str
    main_image: Optional[str] = None
    views_count: int
    created_at: datetime
    owner: UserPublic

    class Config:
        from_attributes = True


# Search and filter schemas
class VehicleSearchFilters(BaseModel):
    make: Optional[str] = None
    model: Optional[str] = None
    year_min: Optional[int] = None
    year_max: Optional[int] = None
    price_min: Optional[Decimal] = None
    price_max: Optional[Decimal] = None
    vehicle_type: Optional[VehicleType] = None
    condition: Optional[List[VehicleCondition]] = None
    location: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    fuel_type: Optional[str] = None
    transmission: Optional[str] = None
    negotiable: Optional[bool] = None
    search_term: Optional[str] = None  # Search in title and description


class VehicleSort(str, Enum):
    CREATED_DESC = "created_desc"
    CREATED_ASC = "created_asc"
    PRICE_DESC = "price_desc"
    PRICE_ASC = "price_asc"
    YEAR_DESC = "year_desc"
    YEAR_ASC = "year_asc"
    VIEWS_DESC = "views_desc"


class VehicleSearchResponse(BaseModel):
    vehicles: List[VehicleListResponse]
    total: int
    page: int
    size: int
    total_pages: int
