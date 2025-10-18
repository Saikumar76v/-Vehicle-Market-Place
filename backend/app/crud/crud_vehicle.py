from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, or_, func, desc, asc
from decimal import Decimal

from app.crud.base import CRUDBase
from app.models.vehicle import Vehicle, VehicleImage, VehicleStatus, VehicleType, VehicleCondition
from app.schemas.vehicle import VehicleCreate, VehicleUpdate, VehicleSearchFilters, VehicleSort


class CRUDVehicle(CRUDBase[Vehicle, VehicleCreate, VehicleUpdate]):
    async def create_with_owner(
        self, db: AsyncSession, *, obj_in: VehicleCreate, owner_id: int
    ) -> Vehicle:
        """Create vehicle with owner."""
        db_obj = Vehicle(
            **obj_in.dict(),
            owner_id=owner_id,
        )
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        return db_obj

    async def get_with_details(self, db: AsyncSession, *, id: int) -> Optional[Vehicle]:
        """Get vehicle with all related data."""
        result = await db.execute(
            select(Vehicle)
            .options(
                selectinload(Vehicle.owner),
                selectinload(Vehicle.images),
                selectinload(Vehicle.offers),
            )
            .where(Vehicle.id == id)
        )
        return result.scalar_one_or_none()

    async def get_by_owner(
        self, db: AsyncSession, *, owner_id: int, skip: int = 0, limit: int = 100
    ) -> List[Vehicle]:
        """Get vehicles by owner."""
        result = await db.execute(
            select(Vehicle)
            .options(selectinload(Vehicle.images))
            .where(Vehicle.owner_id == owner_id)
            .offset(skip)
            .limit(limit)
            .order_by(desc(Vehicle.created_at))
        )
        return result.scalars().all()

    async def search(
        self,
        db: AsyncSession,
        *,
        filters: VehicleSearchFilters,
        sort: VehicleSort = VehicleSort.CREATED_DESC,
        skip: int = 0,
        limit: int = 20
    ) -> tuple[List[Vehicle], int]:
        """Search vehicles with filters."""
        query = select(Vehicle).options(
            selectinload(Vehicle.owner),
            selectinload(Vehicle.images)
        )

        # Build filter conditions
        conditions = [Vehicle.status == VehicleStatus.ACTIVE]

        if filters.make:
            conditions.append(Vehicle.make.ilike(f"%{filters.make}%"))
        
        if filters.model:
            conditions.append(Vehicle.model.ilike(f"%{filters.model}%"))
        
        if filters.year_min:
            conditions.append(Vehicle.year >= filters.year_min)
        
        if filters.year_max:
            conditions.append(Vehicle.year <= filters.year_max)
        
        if filters.price_min:
            conditions.append(Vehicle.price >= filters.price_min)
        
        if filters.price_max:
            conditions.append(Vehicle.price <= filters.price_max)
        
        if filters.vehicle_type:
            conditions.append(Vehicle.vehicle_type == filters.vehicle_type)
        
        if filters.condition:
            conditions.append(Vehicle.condition.in_(filters.condition))
        
        if filters.location:
            conditions.append(
                or_(
                    Vehicle.location.ilike(f"%{filters.location}%"),
                    Vehicle.city.ilike(f"%{filters.location}%"),
                    Vehicle.state.ilike(f"%{filters.location}%")
                )
            )
        
        if filters.fuel_type:
            conditions.append(Vehicle.fuel_type.ilike(f"%{filters.fuel_type}%"))
        
        if filters.transmission:
            conditions.append(Vehicle.transmission.ilike(f"%{filters.transmission}%"))
        
        if filters.negotiable is not None:
            conditions.append(Vehicle.negotiable == filters.negotiable)
        
        if filters.search_term:
            conditions.append(
                or_(
                    Vehicle.title.ilike(f"%{filters.search_term}%"),
                    Vehicle.description.ilike(f"%{filters.search_term}%"),
                    Vehicle.make.ilike(f"%{filters.search_term}%"),
                    Vehicle.model.ilike(f"%{filters.search_term}%")
                )
            )

        query = query.where(and_(*conditions))

        # Add sorting
        sort_column = {
            VehicleSort.CREATED_DESC: desc(Vehicle.created_at),
            VehicleSort.CREATED_ASC: asc(Vehicle.created_at),
            VehicleSort.PRICE_DESC: desc(Vehicle.price),
            VehicleSort.PRICE_ASC: asc(Vehicle.price),
            VehicleSort.YEAR_DESC: desc(Vehicle.year),
            VehicleSort.YEAR_ASC: asc(Vehicle.year),
            VehicleSort.VIEWS_DESC: desc(Vehicle.views_count),
        }.get(sort, desc(Vehicle.created_at))
        
        query = query.order_by(sort_column)

        # Get total count
        count_query = select(func.count(Vehicle.id)).where(and_(*conditions))
        count_result = await db.execute(count_query)
        total = count_result.scalar()

        # Get paginated results
        result = await db.execute(query.offset(skip).limit(limit))
        vehicles = result.scalars().all()

        return vehicles, total

    async def increment_views(self, db: AsyncSession, *, vehicle_id: int) -> Optional[Vehicle]:
        """Increment vehicle view count."""
        vehicle = await self.get(db, id=vehicle_id)
        if vehicle:
            vehicle.views_count += 1
            await db.flush()
            await db.refresh(vehicle)
        return vehicle

    async def get_featured(self, db: AsyncSession, *, limit: int = 10) -> List[Vehicle]:
        """Get featured vehicles."""
        result = await db.execute(
            select(Vehicle)
            .options(
                selectinload(Vehicle.owner),
                selectinload(Vehicle.images)
            )
            .where(and_(Vehicle.is_featured == True, Vehicle.status == VehicleStatus.ACTIVE))
            .order_by(desc(Vehicle.created_at))
            .limit(limit)
        )
        return result.scalars().all()

    async def get_similar(
        self, db: AsyncSession, *, vehicle_id: int, limit: int = 5
    ) -> List[Vehicle]:
        """Get similar vehicles based on make, model, and price range."""
        vehicle = await self.get(db, id=vehicle_id)
        if not vehicle:
            return []

        price_range = vehicle.price * Decimal("0.3")  # 30% price range
        
        result = await db.execute(
            select(Vehicle)
            .options(
                selectinload(Vehicle.owner),
                selectinload(Vehicle.images)
            )
            .where(
                and_(
                    Vehicle.id != vehicle_id,
                    Vehicle.status == VehicleStatus.ACTIVE,
                    Vehicle.make == vehicle.make,
                    Vehicle.price.between(
                        vehicle.price - price_range,
                        vehicle.price + price_range
                    )
                )
            )
            .order_by(desc(Vehicle.created_at))
            .limit(limit)
        )
        return result.scalars().all()


class CRUDVehicleImage(CRUDBase[VehicleImage, None, None]):
    async def create_images(
        self, db: AsyncSession, *, vehicle_id: int, image_urls: List[str]
    ) -> List[VehicleImage]:
        """Create multiple vehicle images."""
        images = []
        for idx, url in enumerate(image_urls):
            image = VehicleImage(
                vehicle_id=vehicle_id,
                image_url=url,
                is_main=(idx == 0),
                order=idx
            )
            images.append(image)
            db.add(image)
        
        await db.flush()
        for image in images:
            await db.refresh(image)
        
        return images

    async def get_by_vehicle(self, db: AsyncSession, *, vehicle_id: int) -> List[VehicleImage]:
        """Get all images for a vehicle."""
        result = await db.execute(
            select(VehicleImage)
            .where(VehicleImage.vehicle_id == vehicle_id)
            .order_by(VehicleImage.order)
        )
        return result.scalars().all()

    async def delete_by_vehicle(self, db: AsyncSession, *, vehicle_id: int) -> None:
        """Delete all images for a vehicle."""
        images = await self.get_by_vehicle(db, vehicle_id=vehicle_id)
        for image in images:
            await db.delete(image)
        await db.flush()


crud_vehicle = CRUDVehicle(Vehicle)
crud_vehicle_image = CRUDVehicleImage(VehicleImage)
