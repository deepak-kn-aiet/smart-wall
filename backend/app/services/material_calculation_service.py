from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.calculators.area_calculator import (
    calculate_ceiling_area,
    calculate_paintable_wall_area,
    calculate_wall_area,
)
from app.calculators.material_calculator import MaterialCalculator
from app.core.exceptions import (
    EstimateNotFoundException,
    EstimateValidationException,
    MaterialNotFoundException,
)
from app.models.estimate import EstimateStatus
from app.repositories.estimate_repository import (
    EstimateRepository,
    estimate_repository,
)
from app.repositories.material_repository import (
    MaterialRepository,
    material_repository,
)
from app.repositories.room_repository import RoomRepository, room_repository
from app.schemas.material_calculation import (
    MaterialCalculationRequest,
    MaterialCalculationResponse,
)


class MaterialCalculationService:
    """Orchestrates material quantity and cost calculation by retrieving catalog data, building rooms, and calling the pure material calculator."""

    def __init__(
        self,
        estimate_repo: EstimateRepository = estimate_repository,
        material_repo: MaterialRepository = material_repository,
        room_repo: RoomRepository = room_repository,
    ):
        self.estimate_repo = estimate_repo
        self.material_repo = material_repo
        self.room_repo = room_repo

    async def calculate_material(
        self,
        db: AsyncSession,
        user_id: UUID,
        estimate_id: UUID,
        payload: MaterialCalculationRequest,
    ) -> MaterialCalculationResponse:
        """Calculate material requirement for an estimate."""
        # 1. Ownership & estimate access check
        estimate = await self.estimate_repo.get_by_id(db, estimate_id, user_id)
        if not estimate:
            raise EstimateNotFoundException("Estimate not found or access denied")

        # 2. Status verification
        if estimate.status != EstimateStatus.DRAFT:
            raise EstimateValidationException("Only draft estimates can be calculated")

        # 3. Catalog material lookup
        material = await self.material_repo.get_by_id(
            db, payload.material_id, include_inactive=True
        )
        if not material:
            raise MaterialNotFoundException("Material not found")
        if not material.is_active:
            raise MaterialNotFoundException("Selected material is inactive")

        if not material.consumption_rate or material.consumption_rate <= 0:
            raise EstimateValidationException(
                "Material has invalid or unconfigured consumption rate"
            )
        if not material.consumption_unit:
            raise EstimateValidationException(
                "Material has unconfigured consumption unit"
            )

        # 4. Rooms and surface area calculation
        rooms = await self.room_repo.list_by_building(db, estimate.building_id, user_id)
        if not rooms:
            raise EstimateValidationException(
                "Building has no rooms configured for material calculation"
            )

        scope = payload.area_scope.strip().upper()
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
            else:  # TOTAL_PAINTABLE_AREA
                applicable_area += net_wall + ceiling_area

        if applicable_area <= 0:
            raise EstimateValidationException(
                "Applicable surface area must be greater than zero"
            )

        # 5. Call pure calculator using official catalog attributes (prevent client parameter overrides)
        calc_result = MaterialCalculator.calculate(
            area_sqft=applicable_area,
            consumption_rate=material.consumption_rate,
            consumption_unit=material.consumption_unit,
            unit=material.unit,
            price=material.price,
        )

        return MaterialCalculationResponse(
            estimate_id=estimate.id,
            material_id=material.id,
            material_name=material.name,
            category=material.category,
            area_sqft=calc_result.area_sqft,
            area_scope=scope,
            consumption_rate=calc_result.consumption_rate,
            consumption_unit=calc_result.consumption_unit,
            required_quantity=calc_result.required_quantity,
            unit=calc_result.unit,
            price=calc_result.price,
            material_cost=calc_result.material_cost,
        )


material_calculation_service = MaterialCalculationService()
