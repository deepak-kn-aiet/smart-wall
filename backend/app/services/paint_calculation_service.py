from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.calculators.area_calculator import (
    calculate_ceiling_area,
    calculate_paintable_wall_area,
    calculate_wall_area,
)
from app.calculators.paint_calculator import PaintCalculator
from app.core.exceptions import (
    EstimateNotFoundException,
    EstimateValidationException,
    PaintProductNotFoundException,
)
from app.models.estimate import EstimateStatus
from app.repositories.estimate_repository import (
    EstimateRepository,
    estimate_repository,
)
from app.repositories.paint_product_repository import (
    PaintProductRepository,
    paint_product_repository,
)
from app.repositories.room_repository import RoomRepository, room_repository
from app.schemas.paint_calculation import (
    PaintCalculationRequest,
    PaintCalculationResponse,
)
from app.schemas.paint_pack import PaintPackResponse


class PaintCalculationService:
    """Orchestrates paint quantity and cost calculation by retrieving catalog data, building rooms, and calling the pure calculator."""

    def __init__(
        self,
        estimate_repo: EstimateRepository = estimate_repository,
        product_repo: PaintProductRepository = paint_product_repository,
        room_repo: RoomRepository = room_repository,
    ):
        self.estimate_repo = estimate_repo
        self.product_repo = product_repo
        self.room_repo = room_repo

    async def calculate_paint(
        self,
        db: AsyncSession,
        user_id: UUID,
        estimate_id: UUID,
        payload: PaintCalculationRequest,
    ) -> PaintCalculationResponse:
        """Calculate paint requirements for an estimate."""
        # 1. Ownership & estimate access check
        estimate = await self.estimate_repo.get_by_id(db, estimate_id, user_id)
        if not estimate:
            raise EstimateNotFoundException("Estimate not found or access denied")

        # 2. Status verification
        if estimate.status != EstimateStatus.DRAFT:
            raise EstimateValidationException("Only draft estimates can be calculated")

        # 3. Product check
        product = await self.product_repo.get_by_id(
            db, payload.paint_product_id, include_inactive=True
        )
        if not product:
            raise PaintProductNotFoundException("Paint product not found")
        if not product.is_active:
            raise PaintProductNotFoundException("Selected paint product is inactive")

        # 4. Rooms and area calculation
        rooms = await self.room_repo.list_by_building(db, estimate.building_id, user_id)
        if not rooms:
            raise EstimateValidationException(
                "Building has no rooms configured for paint calculation"
            )

        total_area = 0.0
        for r in rooms:
            gross_wall = calculate_wall_area(r.length, r.width, r.height)
            wall_area = calculate_paintable_wall_area(gross_wall, r.door_area, r.window_area)
            ceiling_area = 0.0
            if payload.include_ceilings and r.ceiling_required:
                ceiling_area = calculate_ceiling_area(r.length, r.width)
            total_area += wall_area + ceiling_area

        if total_area <= 0:
            raise EstimateValidationException(
                "Total paintable area must be greater than zero"
            )

        # 5. Call pure calculator with catalog values (prevent client override of coverage/price)
        calc_result = PaintCalculator.calculate(
            paintable_area_sqft=total_area,
            coverage_sqft_per_litre=product.coverage_sqft_per_litre,
            coats=payload.coats,
            wastage_percentage=payload.wastage_percentage,
            price_per_litre=product.price_per_litre,
        )

        active_packs = [
            PaintPackResponse.model_validate(p)
            for p in product.packs
            if p.is_active
        ]

        return PaintCalculationResponse(
            estimate_id=estimate.id,
            paint_product_id=product.id,
            paint_product_name=product.name,
            brand_name=product.brand.name if product.brand else "",
            paintable_area_sqft=calc_result.paintable_area_sqft,
            coverage_sqft_per_litre=calc_result.coverage_sqft_per_litre,
            coats=calc_result.coats,
            wastage_percentage=calc_result.wastage_percentage,
            base_quantity_litres=calc_result.base_quantity_litres,
            wastage_quantity_litres=calc_result.wastage_quantity_litres,
            required_quantity_litres=calc_result.required_quantity_litres,
            price_per_litre=calc_result.price_per_litre,
            paint_cost=calc_result.paint_cost,
            available_packs=active_packs,
        )


paint_calculation_service = PaintCalculationService()
