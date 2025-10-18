from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_admin
from app.crud.crud_user import crud_user
from app.crud.crud_vehicle import crud_vehicle
from app.crud.crud_transaction import crud_transaction
from app.crud.crud_offer import crud_offer
from app.crud.crud_review import crud_review
from app.db.session import get_db
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.vehicle import VehicleResponse, VehicleUpdate
from app.schemas.transaction import TransactionResponse
from app.schemas.offer import OfferFull
from app.schemas.review import ReviewResponse
from app.models.user import User, UserRole

router = APIRouter()


@router.get("/users", response_model=List[UserResponse])
async def get_all_users(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    role: UserRole = Query(None),
    is_active: bool = Query(None),
) -> Any:
    """Get all users (admin only)."""
    if role:
        users = await crud_user.get_by_role(db, role=role.value, skip=skip, limit=limit)
    else:
        users = await crud_user.get_multi(db, skip=skip, limit=limit)
    
    if is_active is not None:
        users = [user for user in users if user.is_active == is_active]
    
    return users


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    current_user: User = Depends(get_current_admin),
) -> Any:
    """Get user by ID (admin only)."""
    user = await crud_user.get(db, id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    user_in: UserUpdate,
    current_user: User = Depends(get_current_admin),
) -> Any:
    """Update user (admin only)."""
    user = await crud_user.get(db, id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user = await crud_user.update(db, db_obj=user, obj_in=user_in)
    return user


@router.post("/users/{user_id}/deactivate")
async def deactivate_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    current_user: User = Depends(get_current_admin),
) -> Any:
    """Deactivate user (admin only)."""
    user = await crud_user.get(db, id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    await crud_user.update(db, db_obj=user, obj_in={"is_active": False})
    return {"message": "User deactivated successfully"}


@router.post("/users/{user_id}/activate")
async def activate_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    current_user: User = Depends(get_current_admin),
) -> Any:
    """Activate user (admin only)."""
    user = await crud_user.get(db, id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    await crud_user.update(db, db_obj=user, obj_in={"is_active": True})
    return {"message": "User activated successfully"}


@router.get("/vehicles", response_model=List[VehicleResponse])
async def get_all_vehicles(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
) -> Any:
    """Get all vehicles (admin only)."""
    vehicles = await crud_vehicle.get_multi(db, skip=skip, limit=limit)
    return vehicles


@router.put("/vehicles/{vehicle_id}", response_model=VehicleResponse)
async def update_vehicle_admin(
    *,
    db: AsyncSession = Depends(get_db),
    vehicle_id: int,
    vehicle_in: VehicleUpdate,
    current_user: User = Depends(get_current_admin),
) -> Any:
    """Update vehicle (admin only)."""
    vehicle = await crud_vehicle.get(db, id=vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    vehicle = await crud_vehicle.update(db, db_obj=vehicle, obj_in=vehicle_in)
    return vehicle


@router.delete("/vehicles/{vehicle_id}")
async def delete_vehicle_admin(
    *,
    db: AsyncSession = Depends(get_db),
    vehicle_id: int,
    current_user: User = Depends(get_current_admin),
) -> Any:
    """Delete vehicle (admin only)."""
    vehicle = await crud_vehicle.get(db, id=vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    await crud_vehicle.remove(db, id=vehicle_id)
    return {"message": "Vehicle deleted successfully"}


@router.get("/transactions", response_model=List[TransactionResponse])
async def get_all_transactions(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
) -> Any:
    """Get all transactions (admin only)."""
    transactions = await crud_transaction.get_multi(db, skip=skip, limit=limit)
    return transactions


@router.get("/offers", response_model=List[OfferFull])
async def get_all_offers(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
) -> Any:
    """Get all offers (admin only)."""
    offers = await crud_offer.get_multi(db, skip=skip, limit=limit)
    return offers


@router.get("/reviews", response_model=List[ReviewResponse])
async def get_all_reviews(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
) -> Any:
    """Get all reviews (admin only)."""
    reviews = await crud_review.get_multi(db, skip=skip, limit=limit)
    return reviews


@router.delete("/reviews/{review_id}")
async def delete_review_admin(
    *,
    db: AsyncSession = Depends(get_db),
    review_id: int,
    current_user: User = Depends(get_current_admin),
) -> Any:
    """Delete review (admin only)."""
    review = await crud_review.get(db, id=review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    await crud_review.remove(db, id=review_id)
    return {"message": "Review deleted successfully"}


@router.get("/stats")
async def get_admin_stats(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
) -> Any:
    """Get platform statistics (admin only)."""
    # Get counts
    total_users = await crud_user.count(db)
    total_vehicles = await crud_vehicle.count(db)
    total_transactions = await crud_transaction.count(db)
    total_offers = await crud_offer.count(db)
    total_reviews = await crud_review.count(db)
    
    return {
        "total_users": total_users,
        "total_vehicles": total_vehicles,
        "total_transactions": total_transactions,
        "total_offers": total_offers,
        "total_reviews": total_reviews,
    }
