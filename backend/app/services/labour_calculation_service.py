from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.calculators.area_calculator import (
    calculate_ceiling_area,
    calculate_paintable_wall_area,
    calculate_wall_area,
)
from app.calculators.labour_calculator import LabourCalculator
from app.core.exceptions import (
    EstimateNotFoundException,
    EstimateValidationException,
    LabourRateNotFoundException,
)
from app.models.estimate import EstimateStatus
from app.repositories.estimate_repository import (
    EstimateRepository,
    estimate_repository,
)
from app.repositories.labour_rate_repository import (
    LabourRateRepository,
    labour_rate_repository,
)
from app.repositories.room_repository import RoomRepository, room_repository
from app.schemas.labour_calculation import (
    LabourCalculationRequest,
    LabourCalculationResponse,
)


class LabourCalculationService:
    """Orchestrates labour quantity and cost calculation by retrieving catalog rates, building rooms, and calling the pure labour calculator."""

    def __init__(
        self,
        estimate_repo: EstimateRepository = estimate_repository,
        labour_rate_repo: LabourRateRepository = labour_rate_repository,
        room_repo: RoomRepository = room_repository,
    ):
        self.estimate_repo = estimate_repo
        self.labour_rate_repo = labour_rate_repo
        self.room_repo = room_repo

    async def calculate_labour(
        self,
        db: AsyncSession,
        user_id: UUID,
        estimate_id: UUID,
        payload: LabourCalculationRequest,
    ) -> LabourCalculationResponse:
        """Calculate labour requirement and cost for an estimate."""
        # 1. Ownership & estimate access check
        estimate = await self.estimate_repo.get_by_id(db, estimate_id, user_id)
        if not estimate:
            raise EstimateNotFoundException("Estimate not found or access denied")

        # 2. Status verification
        if estimate.status != EstimateStatus.DRAFT:
            raise EstimateValidationException("Only draft estimates can be calculated")

        # 3. Catalog labour rate lookup
        labour_rate = await self.labour_rate_repo.get_by_id(
            db, payload.labour_rate_id, include_inactive=True
        )
        if not labour_rate:
            raise LabourRateNotFoundException("Labour rate not found")
        if not labour_rate.is_active:
            raise LabourRateNotFoundException("Selected labour rate is inactive")

        if not labour_rate.labour_role or not labour_rate.labour_role.is_active:
            raise LabourRateNotFoundException("Associated labour role is inactive or not found")
        if not labour_rate.work_type or not labour_rate.work_type.is_active:
            raise LabourRateNotFoundException("Associated labour work type is inactive or not found")

        unit_upper = labour_rate.unit.strip().upper()

        # 4. Rooms and surface area / room count calculation if needed
        area_sqft: Optional[float] = None
        room_count: Optional[int] = None

        if unit_upper in ("PER_SQFT", "PER_SQFT_PER_COAT", "PER_ROOM"):
            rooms = await self.room_repo.list_by_building(db, estimate.building_id, user_id)
            if not rooms:
                raise EstimateValidationException(
                    "Building has no rooms configured for labour calculation"
                )

            if unit_upper == "PER_ROOM":
                room_count = len(rooms)
            else:
                scope = (payload.area_scope or "TOTAL_PAINTABLE_AREA").strip().upper()
                if scope not in ("WALLS", "CEILINGS", "TOTAL_PAINTABLE_AREA"):
                    scope = "TOTAL_PAINTABLE_AREA"

                applicable_area = 0.0
                for r in rooms:
                    gross_wall = calculate_wall_area(r.length, r.width, r.height)
                    net_wall = calculate_paintable_wall_area(gross_wall, r.door_area, r.window_area)
                    ceiling_area = calculate_ceiling_area(r.length, r.width) if r.ceiling_required else 0.0

                    if scope == "WALLS":
                        applicable_area += net_wall
                    elif scope == "CEILINGS":
                        applicable_area += ceiling_area
                    else:
                        applicable_area += net_wall + ceiling_area

                if applicable_area <= 0:
                    raise EstimateValidationException(
                        "Applicable surface area must be greater than zero"
                    )
                area_sqft = applicable_area

        # 5. Call pure calculator with official catalog rate and unit
        try:
            calc_result = LabourCalculator.calculate(
                rate=labour_rate.rate,
                unit=labour_rate.unit,
                area_sqft=area_sqft,
                room_count=room_count,
                coats=payload.coats,
                labour_days=payload.labour_days,
                labour_hours=payload.labour_hours,
            )
        except ValueError as exc:
            raise EstimateValidationException(str(exc))

        return LabourCalculationResponse(
            estimate_id=estimate.id,
            labour_rate_id=labour_rate.id,
            labour_role_id=labour_rate.labour_role_id,
            labour_role_name=labour_rate.labour_role.name,
            work_type_id=labour_rate.work_type_id,
            work_type_name=labour_rate.work_type.name,
            rate=calc_result.rate,
            unit=calc_result.unit,
            area_sqft=calc_result.area_sqft,
            room_count=calc_result.room_count,
            coats=calc_result.coats,
            labour_days=calc_result.labour_days,
            labour_hours=calc_result.labour_hours,
            labour_quantity=calc_result.labour_quantity,
            labour_cost=calc_result.labour_cost,
        )


labour_calculation_service = LabourCalculationService()
