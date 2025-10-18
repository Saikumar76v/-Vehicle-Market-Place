from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from sqlalchemy.ext.asyncio import AsyncSession
import os
import uuid
from decimal import Decimal

from app.core.security import get_current_active_user, get_current_seller
from app.core.config import settings
from app.crud.crud_vehicle import crud_vehicle, crud_vehicle_image
from app.db.session import get_db
from app.schemas.vehicle import (
    VehicleCreate,
    VehicleUpdate,
    VehicleResponse,
    VehicleListResponse,
    VehicleSearchFilters,
    VehicleSort,
    VehicleSearchResponse,
    VehicleType,
    VehicleCondition,
)
from app.models.user import User
from app.models.vehicle import VehicleStatus
from app.utils.file_upload import save_uploaded_file

router = APIRouter()


@router.post("/", response_model=VehicleResponse)
async def create_vehicle(
    *,
    db: AsyncSession = Depends(get_db),
    vehicle_in: VehicleCreate,
    current_user: User = Depends(get_current_seller),
) -> Any:
    """Create new vehicle listing."""
    vehicle = await crud_vehicle.create_with_owner(
        db, obj_in=vehicle_in, owner_id=current_user.id
    )
    return vehicle


@router.get("/search", response_model=VehicleSearchResponse)
async def search_vehicles(
    *,
    db: AsyncSession = Depends(get_db),
    # Filter parameters
    make: str = Query(None),
    model: str = Query(None),
    year_min: int = Query(None),
    year_max: int = Query(None),
    price_min: Decimal = Query(None),
    price_max: Decimal = Query(None),
    vehicle_type: str = Query(None),
    condition: List[str] = Query(None),
    location: str = Query(None),
    city: str = Query(None),
    state: str = Query(None),
    fuel_type: str = Query(None),
    transmission: str = Query(None),
    negotiable: bool = Query(None),
    search_term: str = Query(None),
    # Sorting and pagination
    sort: VehicleSort = Query(VehicleSort.CREATED_DESC),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=settings.MAX_PAGE_SIZE),
) -> Any:
    """Search vehicles with filters."""
    # Convert string parameters to proper types
    vehicle_type_enum = None
    if vehicle_type and vehicle_type.strip():
        try:
            vehicle_type_enum = VehicleType(vehicle_type.lower())
        except ValueError:
            # Invalid vehicle type, ignore it
            pass
    
    condition_enums = None
    if condition:
        condition_enums = []
        for cond in condition:
            if cond and cond.strip():
                try:
                    condition_enums.append(VehicleCondition(cond.lower()))
                except ValueError:
                    # Invalid condition, skip it
                    pass
        if not condition_enums:
            condition_enums = None
    
    filters = VehicleSearchFilters(
        make=make if make and make.strip() else None,
        model=model if model and model.strip() else None,
        year_min=year_min,
        year_max=year_max,
        price_min=price_min,
        price_max=price_max,
        vehicle_type=vehicle_type_enum,
        condition=condition_enums,
        location=location if location and location.strip() else None,
        city=city if city and city.strip() else None,
        state=state if state and state.strip() else None,
        fuel_type=fuel_type if fuel_type and fuel_type.strip() else None,
        transmission=transmission if transmission and transmission.strip() else None,
        negotiable=negotiable,
        search_term=search_term if search_term and search_term.strip() else None,
    )
    
    skip = (page - 1) * size
    vehicles, total = await crud_vehicle.search(
        db, filters=filters, sort=sort, skip=skip, limit=size
    )
    
    total_pages = (total + size - 1) // size
    
    return VehicleSearchResponse(
        vehicles=vehicles,
        total=total,
        page=page,
        size=size,
        total_pages=total_pages,
    )


@router.get("/featured", response_model=List[VehicleListResponse])
async def get_featured_vehicles(
    *,
    db: AsyncSession = Depends(get_db),
    limit: int = Query(10, ge=1, le=50),
) -> Any:
    """Get featured vehicles."""
    vehicles = await crud_vehicle.get_featured(db, limit=limit)
    return vehicles


@router.get("/my", response_model=List[VehicleListResponse])
async def get_my_vehicles(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
) -> Any:
    """Get current user's vehicles."""
    vehicles = await crud_vehicle.get_by_owner(
        db, owner_id=current_user.id, skip=skip, limit=limit
    )
    return vehicles


@router.get("/{vehicle_id}", response_model=VehicleResponse)
async def get_vehicle(
    *,
    db: AsyncSession = Depends(get_db),
    vehicle_id: int,
) -> Any:
    """Get vehicle by ID."""
    vehicle = await crud_vehicle.get_with_details(db, id=vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=404, detail="Vehicle not found"
        )
    
    # Increment view count
    await crud_vehicle.increment_views(db, vehicle_id=vehicle_id)
    
    return vehicle


@router.put("/{vehicle_id}", response_model=VehicleResponse)
async def update_vehicle(
    *,
    db: AsyncSession = Depends(get_db),
    vehicle_id: int,
    vehicle_in: VehicleUpdate,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Update vehicle."""
    vehicle = await crud_vehicle.get(db, id=vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=404, detail="Vehicle not found"
        )
    
    if vehicle.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=403, detail="Not enough permissions"
        )
    
    vehicle = await crud_vehicle.update(db, db_obj=vehicle, obj_in=vehicle_in)
    return vehicle


@router.delete("/{vehicle_id}")
async def delete_vehicle(
    *,
    db: AsyncSession = Depends(get_db),
    vehicle_id: int,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Delete vehicle."""
    vehicle = await crud_vehicle.get(db, id=vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=404, detail="Vehicle not found"
        )
    
    if vehicle.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=403, detail="Not enough permissions"
        )
    
    await crud_vehicle.remove(db, id=vehicle_id)
    return {"message": "Vehicle deleted successfully"}


@router.post("/{vehicle_id}/images")
async def upload_vehicle_images(
    *,
    db: AsyncSession = Depends(get_db),
    vehicle_id: int,
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Upload images for a vehicle."""
    vehicle = await crud_vehicle.get(db, id=vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=404, detail="Vehicle not found"
        )
    
    if vehicle.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=403, detail="Not enough permissions"
        )
    
    # Validate and save images
    image_urls = []
    for file in files:
        if not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=400, detail=f"File {file.filename} is not an image"
            )
        
        # Save file
        file_url = await save_uploaded_file(file, "vehicles")
        image_urls.append(file_url)
    
    # Create image records
    images = await crud_vehicle_image.create_images(
        db, vehicle_id=vehicle_id, image_urls=image_urls
    )
    
    # Update main image if not set
    if not vehicle.main_image and image_urls:
        await crud_vehicle.update(
            db, db_obj=vehicle, obj_in={"main_image": image_urls[0]}
        )
    
    return {"message": f"Uploaded {len(images)} images successfully", "images": images}


@router.get("/{vehicle_id}/similar", response_model=List[VehicleListResponse])
async def get_similar_vehicles(
    *,
    db: AsyncSession = Depends(get_db),
    vehicle_id: int,
    limit: int = Query(5, ge=1, le=20),
) -> Any:
    """Get similar vehicles."""
    vehicles = await crud_vehicle.get_similar(db, vehicle_id=vehicle_id, limit=limit)
    return vehicles
