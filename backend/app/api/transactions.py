from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import stripe
from decimal import Decimal

from app.core.config import settings
from app.core.security import get_current_active_user
from app.crud.crud_transaction import crud_transaction
from app.crud.crud_offer import crud_offer
from app.crud.crud_vehicle import crud_vehicle
from app.db.session import get_db
from app.schemas.transaction import (
    TransactionResponse,
    PaymentIntentCreate,
    PaymentIntentResponse,
    TransactionUpdate,
)
from app.models.user import User
from app.models.transaction import Transaction, TransactionStatus
from app.models.offer import OfferStatus

router = APIRouter()

# Initialize Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


@router.post("/{offer_id}/create", response_model=TransactionResponse)
async def create_transaction_from_offer(
    *,
    db: AsyncSession = Depends(get_db),
    offer_id: int,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Create transaction from accepted offer."""
    # Get offer with details
    offer = await crud_offer.get_with_details(db, id=offer_id)
    if not offer:
        raise HTTPException(
            status_code=404, detail="Offer not found"
        )
    
    if offer.status != OfferStatus.ACCEPTED:
        raise HTTPException(
            status_code=400, detail="Offer must be accepted to create transaction"
        )
    
    if offer.buyer_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Only the buyer can create a transaction"
        )
    
    # Check if transaction already exists
    existing = await db.execute(
        select(Transaction).where(Transaction.offer_id == offer_id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=400, detail="Transaction already exists for this offer"
        )
    
    # Create transaction
    transaction = await crud_transaction.create_from_offer(
        db,
        offer_id=offer_id,
        vehicle_id=offer.vehicle_id,
        buyer_id=offer.buyer_id,
        seller_id=offer.seller_id,
        amount=offer.amount,
    )
    
    return await crud_transaction.get_with_details(db, id=transaction.id)


@router.post("/payment-intent", response_model=PaymentIntentResponse)
async def create_payment_intent(
    *,
    db: AsyncSession = Depends(get_db),
    payment_data: PaymentIntentCreate,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Create Stripe payment intent for transaction."""
    transaction = await crud_transaction.get_with_details(db, id=payment_data.transaction_id)
    if not transaction:
        raise HTTPException(
            status_code=404, detail="Transaction not found"
        )
    
    if transaction.buyer_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Only the buyer can create payment intent"
        )
    
    if transaction.status not in [TransactionStatus.PENDING, TransactionStatus.PAYMENT_PENDING]:
        raise HTTPException(
            status_code=400, detail="Transaction is not in a state to accept payment"
        )
    
    try:
        # Create Stripe payment intent
        intent = stripe.PaymentIntent.create(
            amount=int(transaction.amount * 100),  # Convert to cents
            currency='usd',
            automatic_payment_methods={'enabled': True},
            metadata={
                'transaction_id': transaction.id,
                'buyer_id': transaction.buyer_id,
                'seller_id': transaction.seller_id,
                'vehicle_id': transaction.vehicle_id,
            }
        )
        
        # Update transaction with payment intent ID
        await crud_transaction.update_payment_intent(
            db, transaction_id=transaction.id, payment_intent_id=intent.id
        )
        
        return PaymentIntentResponse(
            client_secret=intent.client_secret,
            payment_intent_id=intent.id
        )
    
    except stripe.error.StripeError as e:
        raise HTTPException(
            status_code=400, detail=f"Payment intent creation failed: {str(e)}"
        )


@router.get("/my-purchases", response_model=List[TransactionResponse])
async def get_my_purchases(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
) -> Any:
    """Get current user's purchases."""
    transactions = await crud_transaction.get_by_buyer(
        db, buyer_id=current_user.id, skip=skip, limit=limit
    )
    return transactions


@router.get("/my-sales", response_model=List[TransactionResponse])
async def get_my_sales(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
) -> Any:
    """Get current user's sales."""
    transactions = await crud_transaction.get_by_seller(
        db, seller_id=current_user.id, skip=skip, limit=limit
    )
    return transactions


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    *,
    db: AsyncSession = Depends(get_db),
    transaction_id: int,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Get transaction by ID."""
    transaction = await crud_transaction.get_with_details(db, id=transaction_id)
    if not transaction:
        raise HTTPException(
            status_code=404, detail="Transaction not found"
        )
    
    if (transaction.buyer_id != current_user.id and 
        transaction.seller_id != current_user.id and 
        current_user.role != "admin"):
        raise HTTPException(
            status_code=403, detail="Not enough permissions"
        )
    
    return transaction


@router.post("/{transaction_id}/complete", response_model=TransactionResponse)
async def complete_transaction(
    *,
    db: AsyncSession = Depends(get_db),
    transaction_id: int,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Complete transaction (simulate escrow release)."""
    transaction = await crud_transaction.get_with_details(db, id=transaction_id)
    if not transaction:
        raise HTTPException(
            status_code=404, detail="Transaction not found"
        )
    
    # For simplicity, allow both buyer and seller to complete
    if (transaction.buyer_id != current_user.id and 
        transaction.seller_id != current_user.id and 
        current_user.role != "admin"):
        raise HTTPException(
            status_code=403, detail="Not enough permissions"
        )
    
    if transaction.status != TransactionStatus.PAID:
        raise HTTPException(
            status_code=400, detail="Transaction must be paid before completion"
        )
    
    # Complete transaction
    transaction = await crud_transaction.complete_transaction(db, transaction_id=transaction_id)
    
    # Update vehicle status to sold
    vehicle = await crud_vehicle.get(db, id=transaction.vehicle_id)
    if vehicle:
        await crud_vehicle.update(db, db_obj=vehicle, obj_in={"status": "sold"})
    
    return transaction


@router.post("/{transaction_id}/cancel", response_model=TransactionResponse)
async def cancel_transaction(
    *,
    db: AsyncSession = Depends(get_db),
    transaction_id: int,
    transaction_update: TransactionUpdate,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Cancel transaction."""
    transaction = await crud_transaction.get_with_details(db, id=transaction_id)
    if not transaction:
        raise HTTPException(
            status_code=404, detail="Transaction not found"
        )
    
    if (transaction.buyer_id != current_user.id and 
        transaction.seller_id != current_user.id and 
        current_user.role != "admin"):
        raise HTTPException(
            status_code=403, detail="Not enough permissions"
        )
    
    if transaction.status in [TransactionStatus.COMPLETED, TransactionStatus.CANCELLED]:
        raise HTTPException(
            status_code=400, detail="Cannot cancel completed or already cancelled transaction"
        )
    
    # Cancel transaction
    reason = transaction_update.cancellation_reason or "Cancelled by user"
    transaction = await crud_transaction.cancel_transaction(
        db, transaction_id=transaction_id, reason=reason
    )
    
    return transaction


@router.post("/webhook/stripe")
async def stripe_webhook(
    *,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Handle Stripe webhooks (payment confirmations)."""
    # This is a stub implementation
    # In a real application, you would:
    # 1. Verify the webhook signature
    # 2. Handle different event types (payment_intent.succeeded, etc.)
    # 3. Update transaction status accordingly
    
    return {"status": "received"}
