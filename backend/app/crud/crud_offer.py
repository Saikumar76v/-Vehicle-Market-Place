from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, or_, desc
from datetime import datetime, timedelta

from app.crud.base import CRUDBase
from app.models.vehicle import Vehicle
from app.models.offer import Offer, OfferStatus
from app.schemas.offer import OfferCreate, OfferUpdate


class CRUDOffer(CRUDBase[Offer, OfferCreate, OfferUpdate]):
    async def create_with_parties(
        self,
        db: AsyncSession,
        *,
        obj_in: OfferCreate,
        buyer_id: int,
        seller_id: int
    ) -> Offer:
        """Create offer with buyer and seller."""
        # Set expiration to 7 days from now
        expires_at = datetime.utcnow() + timedelta(days=7)
        
        db_obj = Offer(
            vehicle_id=obj_in.vehicle_id,
            buyer_id=buyer_id,
            seller_id=seller_id,
            amount=obj_in.amount,
            message=obj_in.message,
            expires_at=expires_at,
        )
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        return db_obj

    async def get_with_details(self, db: AsyncSession, *, id: int) -> Optional[Offer]:
        """Get offer with all related data."""
        result = await db.execute(
            select(Offer)
            .options(
                selectinload(Offer.buyer),
                selectinload(Offer.seller),
                selectinload(Offer.vehicle).selectinload("owner"),
            )
            .where(Offer.id == id)
        )
        return result.scalar_one_or_none()

    async def get_by_buyer(
        self, db: AsyncSession, *, buyer_id: int, skip: int = 0, limit: int = 100
    ) -> List[Offer]:
        """Get offers made by buyer."""
        result = await db.execute(
            select(Offer)
            .options(
                selectinload(Offer.seller),
                selectinload(Offer.vehicle).selectinload(Vehicle.owner),
            )
            .where(Offer.buyer_id == buyer_id)
            .order_by(desc(Offer.created_at))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_seller(
        self, db: AsyncSession, *, seller_id: int, skip: int = 0, limit: int = 100
    ) -> List[Offer]:
        """Get offers received by seller."""
        result = await db.execute(
            select(Offer)
            .options(
                selectinload(Offer.buyer),
                selectinload(Offer.vehicle).selectinload(Vehicle.owner),
            )
            .where(Offer.seller_id == seller_id)
            .order_by(desc(Offer.created_at))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_vehicle(
        self, db: AsyncSession, *, vehicle_id: int, skip: int = 0, limit: int = 100
    ) -> List[Offer]:
        """Get offers for a vehicle."""
        result = await db.execute(
            select(Offer)
            .options(
                selectinload(Offer.buyer),
                selectinload(Offer.seller),
            )
            .where(Offer.vehicle_id == vehicle_id)
            .order_by(desc(Offer.created_at))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def accept_offer(
        self, db: AsyncSession, *, offer_id: int, response_message: Optional[str] = None
    ) -> Optional[Offer]:
        """Accept an offer."""
        offer = await self.get(db, id=offer_id)
        if not offer:
            return None
        
        offer.status = OfferStatus.ACCEPTED
        offer.response_message = response_message
        offer.responded_at = datetime.utcnow()
        
        await db.flush()
        await db.refresh(offer)
        return offer

    async def reject_offer(
        self, db: AsyncSession, *, offer_id: int, response_message: Optional[str] = None
    ) -> Optional[Offer]:
        """Reject an offer."""
        offer = await self.get(db, id=offer_id)
        if not offer:
            return None
        
        offer.status = OfferStatus.REJECTED
        offer.response_message = response_message
        offer.responded_at = datetime.utcnow()
        
        await db.flush()
        await db.refresh(offer)
        return offer

    async def withdraw_offer(self, db: AsyncSession, *, offer_id: int) -> Optional[Offer]:
        """Withdraw an offer."""
        offer = await self.get(db, id=offer_id)
        if not offer:
            return None
        
        if offer.status != OfferStatus.PENDING:
            return None  # Can only withdraw pending offers
        
        offer.status = OfferStatus.WITHDRAWN
        offer.responded_at = datetime.utcnow()
        
        await db.flush()
        await db.refresh(offer)
        return offer

    async def get_pending_offers(
        self, db: AsyncSession, *, user_id: int, skip: int = 0, limit: int = 100
    ) -> List[Offer]:
        """Get pending offers for a user (both sent and received)."""
        result = await db.execute(
            select(Offer)
            .options(
                selectinload(Offer.buyer),
                selectinload(Offer.seller),
                selectinload(Offer.vehicle).selectinload("owner"),
            )
            .where(
                and_(
                    or_(Offer.buyer_id == user_id, Offer.seller_id == user_id),
                    Offer.status == OfferStatus.PENDING
                )
            )
            .order_by(desc(Offer.created_at))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()


crud_offer = CRUDOffer(Offer)
