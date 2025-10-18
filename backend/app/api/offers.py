from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_active_user
from app.crud.crud_offer import crud_offer
from app.crud.crud_vehicle import crud_vehicle
from app.db.session import get_db
from app.schemas.offer import (
    OfferCreate,
    OfferUpdate,
    OfferFull,
    OfferResponse,
    OfferListResponse,
)
from app.models.user import User
from app.models.offer import OfferStatus

router = APIRouter()


@router.post("/", response_model=OfferFull)
async def create_offer(
    *,
    db: AsyncSession = Depends(get_db),
    offer_in: OfferCreate,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Create a new offer."""
    # Get vehicle to verify it exists and get seller info
    vehicle = await crud_vehicle.get(db, id=offer_in.vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=404, detail="Vehicle not found"
        )
    
    if vehicle.owner_id == current_user.id:
        raise HTTPException(
            status_code=400, detail="Cannot make offer on your own vehicle"
        )
    
    if vehicle.status != "active":
        raise HTTPException(
            status_code=400, detail="Vehicle is not available for offers"
        )
    
    # Create offer
    offer = await crud_offer.create_with_parties(
        db,
        obj_in=offer_in,
        buyer_id=current_user.id,
        seller_id=vehicle.owner_id,
    )
    
    return await crud_offer.get_with_details(db, id=offer.id)


@router.get("/sent", response_model=List[OfferListResponse])
async def get_sent_offers(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
) -> Any:
    """Get offers sent by current user."""
    offers = await crud_offer.get_by_buyer(
        db, buyer_id=current_user.id, skip=skip, limit=limit
    )
    
    # Transform to list response format
    result = []
    for offer in offers:
        result.append(
            OfferListResponse(
                id=offer.id,
                vehicle_id=offer.vehicle_id,
                amount=offer.amount,
                message=offer.message,
                status=offer.status,
                created_at=offer.created_at,
                expires_at=offer.expires_at,
                other_party=offer.seller,
                vehicle=offer.vehicle,
            )
        )
    
    return result


@router.get("/received", response_model=List[OfferListResponse])
async def get_received_offers(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
) -> Any:
    """Get offers received by current user."""
    offers = await crud_offer.get_by_seller(
        db, seller_id=current_user.id, skip=skip, limit=limit
    )
    
    # Transform to list response format
    result = []
    for offer in offers:
        result.append(
            OfferListResponse(
                id=offer.id,
                vehicle_id=offer.vehicle_id,
                amount=offer.amount,
                message=offer.message,
                status=offer.status,
                created_at=offer.created_at,
                expires_at=offer.expires_at,
                other_party=offer.buyer,
                vehicle=offer.vehicle,
            )
        )
    
    return result


@router.get("/{offer_id}", response_model=OfferFull)
async def get_offer(
    *,
    db: AsyncSession = Depends(get_db),
    offer_id: int,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Get offer by ID."""
    offer = await crud_offer.get_with_details(db, id=offer_id)
    if not offer:
        raise HTTPException(
            status_code=404, detail="Offer not found"
        )
    
    if offer.buyer_id != current_user.id and offer.seller_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Not enough permissions"
        )
    
    return offer


@router.put("/{offer_id}", response_model=OfferFull)
async def update_offer(
    *,
    db: AsyncSession = Depends(get_db),
    offer_id: int,
    offer_in: OfferUpdate,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Update offer (only by buyer and only if pending)."""
    offer = await crud_offer.get(db, id=offer_id)
    if not offer:
        raise HTTPException(
            status_code=404, detail="Offer not found"
        )
    
    if offer.buyer_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Only the buyer can update the offer"
        )
    
    if offer.status != OfferStatus.PENDING:
        raise HTTPException(
            status_code=400, detail="Can only update pending offers"
        )
    
    offer = await crud_offer.update(db, db_obj=offer, obj_in=offer_in)
    return await crud_offer.get_with_details(db, id=offer.id)


@router.post("/{offer_id}/accept", response_model=OfferFull)
async def accept_offer(
    *,
    db: AsyncSession = Depends(get_db),
    offer_id: int,
    response: OfferResponse,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Accept an offer."""
    offer = await crud_offer.get(db, id=offer_id)
    if not offer:
        raise HTTPException(
            status_code=404, detail="Offer not found"
        )
    
    if offer.seller_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Only the seller can accept the offer"
        )
    
    if offer.status != OfferStatus.PENDING:
        raise HTTPException(
            status_code=400, detail="Can only accept pending offers"
        )
    
    offer = await crud_offer.accept_offer(
        db, offer_id=offer_id, response_message=response.response_message
    )
    
    return await crud_offer.get_with_details(db, id=offer.id)


@router.post("/{offer_id}/reject", response_model=OfferFull)
async def reject_offer(
    *,
    db: AsyncSession = Depends(get_db),
    offer_id: int,
    response: OfferResponse,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Reject an offer."""
    offer = await crud_offer.get(db, id=offer_id)
    if not offer:
        raise HTTPException(
            status_code=404, detail="Offer not found"
        )
    
    if offer.seller_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Only the seller can reject the offer"
        )
    
    if offer.status != OfferStatus.PENDING:
        raise HTTPException(
            status_code=400, detail="Can only reject pending offers"
        )
    
    offer = await crud_offer.reject_offer(
        db, offer_id=offer_id, response_message=response.response_message
    )
    
    return await crud_offer.get_with_details(db, id=offer.id)


@router.post("/{offer_id}/withdraw", response_model=OfferFull)
async def withdraw_offer(
    *,
    db: AsyncSession = Depends(get_db),
    offer_id: int,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Withdraw an offer."""
    offer = await crud_offer.get(db, id=offer_id)
    if not offer:
        raise HTTPException(
            status_code=404, detail="Offer not found"
        )
    
    if offer.buyer_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Only the buyer can withdraw the offer"
        )
    
    offer = await crud_offer.withdraw_offer(db, offer_id=offer_id)
    if not offer:
        raise HTTPException(
            status_code=400, detail="Cannot withdraw this offer"
        )
    
    return await crud_offer.get_with_details(db, id=offer.id)
