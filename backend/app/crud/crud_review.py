from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, desc
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.review import Review
from app.schemas.review import ReviewCreate, ReviewUpdate
from app.crud.crud_user import crud_user


class CRUDReview(CRUDBase[Review, ReviewCreate, ReviewUpdate]):
    async def create_with_transaction(
        self,
        db: AsyncSession,
        *,
        obj_in: ReviewCreate,
        reviewer_id: int,
        vehicle_id: int,
    ) -> Review:
        """Create review with transaction and vehicle info."""
        db_obj = Review(
            transaction_id=obj_in.transaction_id,
            vehicle_id=vehicle_id,
            reviewer_id=reviewer_id,
            reviewee_id=obj_in.reviewee_id,
            review_type=obj_in.review_type,
            rating=obj_in.rating,
            title=obj_in.title,
            comment=obj_in.comment,
        )
        db.add(db_obj)
        await db.flush()
        
        # Update reviewee's rating
        await crud_user.update_rating(db, user_id=obj_in.reviewee_id, new_rating=obj_in.rating)
        
        await db.refresh(db_obj)
        return db_obj

    async def get_with_details(self, db: AsyncSession, *, id: int) -> Optional[Review]:
        """Get review with all related data."""
        result = await db.execute(
            select(Review)
            .options(
                selectinload(Review.reviewer),
                selectinload(Review.reviewee),
                selectinload(Review.vehicle),
                selectinload(Review.transaction),
            )
            .where(Review.id == id)
        )
        return result.scalar_one_or_none()

    async def get_by_reviewee(
        self, db: AsyncSession, *, reviewee_id: int, skip: int = 0, limit: int = 100
    ) -> List[Review]:
        """Get reviews for a user (reviews they received)."""
        result = await db.execute(
            select(Review)
            .options(
                selectinload(Review.reviewer),
                selectinload(Review.vehicle),
            )
            .where(and_(Review.reviewee_id == reviewee_id, Review.is_public == True))
            .order_by(desc(Review.created_at))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_vehicle(
        self, db: AsyncSession, *, vehicle_id: int, skip: int = 0, limit: int = 100
    ) -> List[Review]:
        """Get reviews for a vehicle."""
        result = await db.execute(
            select(Review)
            .options(
                selectinload(Review.reviewer),
                selectinload(Review.reviewee),
            )
            .where(and_(Review.vehicle_id == vehicle_id, Review.is_public == True))
            .order_by(desc(Review.created_at))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_review_summary(self, db: AsyncSession, *, user_id: int) -> dict:
        """Get review summary for a user."""
        # Get total reviews and average rating
        result = await db.execute(
            select(
                func.count(Review.id),
                func.avg(Review.rating),
            )
            .where(and_(Review.reviewee_id == user_id, Review.is_public == True))
        )
        count, avg_rating = result.one()
        
        # Get rating distribution
        distribution_result = await db.execute(
            select(Review.rating, func.count(Review.id))
            .where(and_(Review.reviewee_id == user_id, Review.is_public == True))
            .group_by(Review.rating)
        )
        rating_distribution = {i: 0 for i in range(1, 6)}
        for rating, count in distribution_result:
            rating_distribution[rating] = count
        
        # Get recent reviews
        recent_reviews = await self.get_by_reviewee(db, reviewee_id=user_id, limit=5)
        
        return {
            "total_reviews": count or 0,
            "average_rating": float(avg_rating or 0),
            "rating_distribution": rating_distribution,
            "recent_reviews": recent_reviews,
        }

    async def check_review_eligibility(
        self, db: AsyncSession, *, transaction_id: int, reviewer_id: int, reviewee_id: int
    ) -> bool:
        """Check if user can review another user for this transaction."""
        # Check if review already exists
        result = await db.execute(
            select(Review.id)
            .where(
                and_(
                    Review.transaction_id == transaction_id,
                    Review.reviewer_id == reviewer_id,
                    Review.reviewee_id == reviewee_id
                )
            )
        )
        existing_review = result.scalar_one_or_none()
        
        return existing_review is None


crud_review = CRUDReview(Review)
