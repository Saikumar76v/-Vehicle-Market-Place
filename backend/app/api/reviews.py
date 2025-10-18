from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_active_user
from app.crud.crud_review import crud_review
from app.crud.crud_transaction import crud_transaction
from app.db.session import get_db
from app.schemas.review import (
    ReviewCreate,
    ReviewUpdate,
    ReviewResponse,
    ReviewSummary,
)
from app.models.user import User
from app.models.transaction import TransactionStatus

router = APIRouter()


@router.post("/", response_model=ReviewResponse)
async def create_review(
    *,
    db: AsyncSession = Depends(get_db),
    review_in: ReviewCreate,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Create a new review."""
    # Get transaction to verify eligibility
    transaction = await crud_transaction.get_with_details(db, id=review_in.transaction_id)
    if not transaction:
        raise HTTPException(
            status_code=404, detail="Transaction not found"
        )
    
    # Check if transaction is completed
    if transaction.status != TransactionStatus.COMPLETED:
        raise HTTPException(
            status_code=400, detail="Can only review completed transactions"
        )
    
    # Check if current user is part of this transaction
    if current_user.id not in [transaction.buyer_id, transaction.seller_id]:
        raise HTTPException(
            status_code=403, detail="You can only review transactions you're part of"
        )
    
    # Check if reviewee is the other party in the transaction
    if review_in.reviewee_id not in [transaction.buyer_id, transaction.seller_id]:
        raise HTTPException(
            status_code=400, detail="Can only review the other party in the transaction"
        )
    
    if review_in.reviewee_id == current_user.id:
        raise HTTPException(
            status_code=400, detail="Cannot review yourself"
        )
    
    # Check if review already exists
    can_review = await crud_review.check_review_eligibility(
        db, 
        transaction_id=review_in.transaction_id,
        reviewer_id=current_user.id,
        reviewee_id=review_in.reviewee_id
    )
    if not can_review:
        raise HTTPException(
            status_code=400, detail="Review already exists for this transaction"
        )
    
    # Create review
    review = await crud_review.create_with_transaction(
        db,
        obj_in=review_in,
        reviewer_id=current_user.id,
        vehicle_id=transaction.vehicle_id,
    )
    
    return await crud_review.get_with_details(db, id=review.id)


@router.get("/user/{user_id}", response_model=List[ReviewResponse])
async def get_user_reviews(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
) -> Any:
    """Get reviews for a user."""
    reviews = await crud_review.get_by_reviewee(
        db, reviewee_id=user_id, skip=skip, limit=limit
    )
    return reviews


@router.get("/user/{user_id}/summary", response_model=ReviewSummary)
async def get_user_review_summary(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
) -> Any:
    """Get review summary for a user."""
    summary = await crud_review.get_review_summary(db, user_id=user_id)
    return ReviewSummary(**summary)


@router.get("/vehicle/{vehicle_id}", response_model=List[ReviewResponse])
async def get_vehicle_reviews(
    *,
    db: AsyncSession = Depends(get_db),
    vehicle_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
) -> Any:
    """Get reviews for a vehicle."""
    reviews = await crud_review.get_by_vehicle(
        db, vehicle_id=vehicle_id, skip=skip, limit=limit
    )
    return reviews


@router.get("/{review_id}", response_model=ReviewResponse)
async def get_review(
    *,
    db: AsyncSession = Depends(get_db),
    review_id: int,
) -> Any:
    """Get review by ID."""
    review = await crud_review.get_with_details(db, id=review_id)
    if not review:
        raise HTTPException(
            status_code=404, detail="Review not found"
        )
    
    if not review.is_public:
        raise HTTPException(
            status_code=404, detail="Review not found"
        )
    
    return review


@router.put("/{review_id}", response_model=ReviewResponse)
async def update_review(
    *,
    db: AsyncSession = Depends(get_db),
    review_id: int,
    review_in: ReviewUpdate,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Update review."""
    review = await crud_review.get(db, id=review_id)
    if not review:
        raise HTTPException(
            status_code=404, detail="Review not found"
        )
    
    if review.reviewer_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Can only update your own reviews"
        )
    
    review = await crud_review.update(db, db_obj=review, obj_in=review_in)
    
    # Update reviewee's rating if rating changed
    if review_in.rating is not None:
        await crud_user.update_rating(
            db, user_id=review.reviewee_id, new_rating=review_in.rating
        )
    
    return await crud_review.get_with_details(db, id=review.id)


@router.delete("/{review_id}")
async def delete_review(
    *,
    db: AsyncSession = Depends(get_db),
    review_id: int,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Delete review."""
    review = await crud_review.get(db, id=review_id)
    if not review:
        raise HTTPException(
            status_code=404, detail="Review not found"
        )
    
    if review.reviewer_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=403, detail="Not enough permissions"
        )
    
    await crud_review.remove(db, id=review_id)
    return {"message": "Review deleted successfully"}
