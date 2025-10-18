from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, desc
from decimal import Decimal
from datetime import datetime

from app.crud.base import CRUDBase
from app.models.transaction import Transaction, TransactionStatus
from app.schemas.transaction import TransactionCreate, TransactionUpdate


class CRUDTransaction(CRUDBase[Transaction, TransactionCreate, TransactionUpdate]):
    async def create_from_offer(
        self,
        db: AsyncSession,
        *,
        offer_id: int,
        vehicle_id: int,
        buyer_id: int,
        seller_id: int,
        amount: Decimal,
        platform_fee_rate: Decimal = Decimal("0.05")  # 5% platform fee
    ) -> Transaction:
        """Create transaction from accepted offer."""
        platform_fee = amount * platform_fee_rate
        seller_amount = amount - platform_fee
        
        db_obj = Transaction(
            offer_id=offer_id,
            vehicle_id=vehicle_id,
            buyer_id=buyer_id,
            seller_id=seller_id,
            amount=amount,
            platform_fee=platform_fee,
            seller_amount=seller_amount,
        )
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        return db_obj

    async def get_with_details(self, db: AsyncSession, *, id: int) -> Optional[Transaction]:
        """Get transaction with all related data."""
        result = await db.execute(
            select(Transaction)
            .options(
                selectinload(Transaction.buyer),
                selectinload(Transaction.seller),
                selectinload(Transaction.vehicle).selectinload("owner"),
                selectinload(Transaction.offer),
            )
            .where(Transaction.id == id)
        )
        return result.scalar_one_or_none()

    async def get_by_buyer(
        self, db: AsyncSession, *, buyer_id: int, skip: int = 0, limit: int = 100
    ) -> List[Transaction]:
        """Get transactions for buyer."""
        result = await db.execute(
            select(Transaction)
            .options(
                selectinload(Transaction.seller),
                selectinload(Transaction.vehicle),
            )
            .where(Transaction.buyer_id == buyer_id)
            .order_by(desc(Transaction.created_at))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_seller(
        self, db: AsyncSession, *, seller_id: int, skip: int = 0, limit: int = 100
    ) -> List[Transaction]:
        """Get transactions for seller."""
        result = await db.execute(
            select(Transaction)
            .options(
                selectinload(Transaction.buyer),
                selectinload(Transaction.vehicle),
            )
            .where(Transaction.seller_id == seller_id)
            .order_by(desc(Transaction.created_at))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def update_payment_intent(
        self, db: AsyncSession, *, transaction_id: int, payment_intent_id: str
    ) -> Optional[Transaction]:
        """Update transaction with Stripe payment intent ID."""
        transaction = await self.get(db, id=transaction_id)
        if transaction:
            transaction.stripe_payment_intent_id = payment_intent_id
            transaction.status = TransactionStatus.PAYMENT_PENDING
            await db.flush()
            await db.refresh(transaction)
        return transaction

    async def mark_as_paid(self, db: AsyncSession, *, transaction_id: int) -> Optional[Transaction]:
        """Mark transaction as paid."""
        transaction = await self.get(db, id=transaction_id)
        if transaction:
            transaction.status = TransactionStatus.PAID
            await db.flush()
            await db.refresh(transaction)
        return transaction

    async def complete_transaction(
        self, db: AsyncSession, *, transaction_id: int
    ) -> Optional[Transaction]:
        """Complete transaction and release escrow."""
        transaction = await self.get(db, id=transaction_id)
        if transaction:
            transaction.status = TransactionStatus.COMPLETED
            transaction.completed_at = datetime.utcnow()
            transaction.escrow_released = True
            transaction.escrow_released_at = datetime.utcnow()
            await db.flush()
            await db.refresh(transaction)
        return transaction

    async def cancel_transaction(
        self, db: AsyncSession, *, transaction_id: int, reason: str
    ) -> Optional[Transaction]:
        """Cancel transaction."""
        transaction = await self.get(db, id=transaction_id)
        if transaction:
            transaction.status = TransactionStatus.CANCELLED
            transaction.cancellation_reason = reason
            await db.flush()
            await db.refresh(transaction)
        return transaction


crud_transaction = CRUDTransaction(Transaction)
