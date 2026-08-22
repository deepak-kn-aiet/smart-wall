import decimal
from typing import List, Optional
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.calculators.estimate_calculator import EstimateCalculator
from app.calculators.labour_calculator import LabourCalculationResult
from app.calculators.material_calculator import MaterialCalculationResult
from app.calculators.paint_calculator import PaintCalculationResult
from app.core.exceptions import (
    EstimateNotFoundException,
    EstimateValidationException,
)
from app.models.estimate import Estimate, EstimateStatus
from app.models.estimate_item import EstimateItem
from app.repositories.estimate_repository import (
    EstimateRepository,
    estimate_repository,
)
from app.schemas.estimate_calculation import (
    EstimateCalculateRequest,
    EstimateCalculationResponse,
)
from app.schemas.estimate_item import EstimateItemResponse
from app.services.labour_calculation_service import (
    LabourCalculationService,
    labour_calculation_service,
)
from app.services.material_calculation_service import (
    MaterialCalculationService,
    material_calculation_service,
)
from app.services.paint_calculation_service import (
    PaintCalculationService,
    paint_calculation_service,
)


class EstimateCalculationService:
    """Orchestrates full estimate cost aggregation, snapshot persistence, calculation retrieval, and controlled finalization."""

    def __init__(
        self,
        estimate_repo: EstimateRepository = estimate_repository,
        paint_service: PaintCalculationService = paint_calculation_service,
        material_service: MaterialCalculationService = material_calculation_service,
        labour_service: LabourCalculationService = labour_calculation_service,
    ):
        self.estimate_repo = estimate_repo
        self.paint_service = paint_service
        self.material_service = material_service
        self.labour_service = labour_service

    async def calculate_estimate(
        self,
        db: AsyncSession,
        user_id: UUID,
        estimate_id: UUID,
        payload: EstimateCalculateRequest,
    ) -> EstimateCalculationResponse:
        """Calculate complete estimate costs, aggregate subtotals, apply discount/tax, and persist an immutable calculation snapshot."""
        estimate = await self.estimate_repo.get_by_id(db, estimate_id, user_id)
        if not estimate:
            raise EstimateNotFoundException("Estimate not found or access denied")

        if estimate.status != EstimateStatus.DRAFT:
            raise EstimateValidationException("Only draft estimates can be calculated")

        # 1. Execute individual component calculations
        paint_results: List[PaintCalculationResult] = []
        for p_req in payload.paint:
            p_res = await self.paint_service.calculate_paint(db, user_id, estimate_id, p_req)
            paint_results.append(
                PaintCalculationResult(
                    paintable_area_sqft=p_res.paintable_area_sqft,
                    coverage_sqft_per_litre=p_res.coverage_sqft_per_litre,
                    coats=p_res.coats,
                    wastage_percentage=p_res.wastage_percentage,
                    base_quantity_litres=p_res.base_quantity_litres,
                    wastage_quantity_litres=p_res.wastage_quantity_litres,
                    required_quantity_litres=p_res.required_quantity_litres,
                    price_per_litre=p_res.price_per_litre,
                    paint_cost=p_res.paint_cost,
                )
            )

        material_results: List[MaterialCalculationResult] = []
        for m_req in payload.materials:
            m_res = await self.material_service.calculate_material(db, user_id, estimate_id, m_req)
            material_results.append(
                MaterialCalculationResult(
                    area_sqft=m_res.area_sqft,
                    consumption_rate=m_res.consumption_rate,
                    consumption_unit=m_res.consumption_unit,
                    required_quantity=m_res.required_quantity,
                    unit=m_res.unit,
                    price=m_res.price,
                    material_cost=m_res.material_cost,
                )
            )

        labour_results: List[LabourCalculationResult] = []
        for l_req in payload.labour:
            l_res = await self.labour_service.calculate_labour(db, user_id, estimate_id, l_req)
            labour_results.append(
                LabourCalculationResult(
                    rate=l_res.rate,
                    unit=l_res.unit,
                    area_sqft=l_res.area_sqft,
                    room_count=l_res.room_count,
                    coats=l_res.coats,
                    labour_days=l_res.labour_days,
                    labour_hours=l_res.labour_hours,
                    labour_quantity=l_res.labour_quantity,
                    labour_cost=l_res.labour_cost,
                )
            )

        # 2. Run pure estimate aggregation calculation
        agg_result = EstimateCalculator.calculate(
            paint_results=paint_results,
            material_results=material_results,
            labour_results=labour_results,
            discount_percentage=payload.discount_percentage,
            tax_percentage=payload.tax_percentage,
        )

        # 3. Snapshot persistence inside database session transaction
        # Delete existing items for draft estimate
        await db.execute(
            delete(EstimateItem).where(EstimateItem.estimate_id == estimate.id)
        )

        new_items: List[EstimateItem] = []

        # Create Paint items
        for p_req, p_res in zip(payload.paint, paint_results):
            # Fetch product details for description
            p_data = await self.paint_service.product_repo.get_by_id(
                db, p_req.paint_product_id, include_inactive=True
            )
            prod_name = p_data.name if p_data else "Paint Product"
            item = EstimateItem(
                estimate_id=estimate.id,
                item_type="PAINT",
                description=f"{prod_name} ({p_res.coats} coats)",
                quantity=p_res.required_quantity_litres,
                unit="LITRE",
                unit_price=p_res.price_per_litre,
                total_price=p_res.paint_cost,
                source_id=p_req.paint_product_id,
            )
            new_items.append(item)

        # Create Material items
        for m_req, m_res in zip(payload.materials, material_results):
            m_data = await self.material_service.material_repo.get_by_id(
                db, m_req.material_id, include_inactive=True
            )
            mat_name = m_data.name if m_data else "Material"
            item = EstimateItem(
                estimate_id=estimate.id,
                item_type="MATERIAL",
                description=f"{mat_name} ({m_res.consumption_unit})",
                quantity=m_res.required_quantity,
                unit=m_res.unit,
                unit_price=m_res.price,
                total_price=m_res.material_cost,
                source_id=m_req.material_id,
            )
            new_items.append(item)

        # Create Labour items
        for l_req, l_res in zip(payload.labour, labour_results):
            l_data = await self.labour_service.labour_rate_repo.get_by_id(
                db, l_req.labour_rate_id, include_inactive=True
            )
            role_name = l_data.labour_role.name if (l_data and l_data.labour_role) else "Role"
            work_name = l_data.work_type.name if (l_data and l_data.work_type) else "Work"
            item = EstimateItem(
                estimate_id=estimate.id,
                item_type="LABOUR",
                description=f"{role_name} - {work_name} ({l_res.unit})",
                quantity=l_res.labour_quantity,
                unit=l_res.unit,
                unit_price=l_res.rate,
                total_price=l_res.labour_cost,
                source_id=l_req.labour_rate_id,
            )
            new_items.append(item)

        db.add_all(new_items)

        # Update estimate financial totals
        estimate.subtotal = agg_result.subtotal
        estimate.discount = agg_result.discount_amount
        estimate.tax = agg_result.tax_amount
        estimate.total = agg_result.final_total

        await db.commit()

        # Expire items attribute on estimate and re-fetch to get fresh snapshot items
        db.expire(estimate, ["items"])
        reloaded = await self.estimate_repo.get_by_id(db, estimate.id, user_id)
        return self._build_response(
            reloaded,
            agg_result.discount_percentage,
            agg_result.tax_percentage,
            agg_result.paint_subtotal,
            agg_result.material_subtotal,
            agg_result.labour_subtotal,
        )

    async def get_calculation(
        self, db: AsyncSession, user_id: UUID, estimate_id: UUID
    ) -> EstimateCalculationResponse:
        """Retrieve persisted calculation snapshot for an estimate."""
        estimate = await self.estimate_repo.get_by_id(db, estimate_id, user_id)
        if not estimate:
            raise EstimateNotFoundException("Estimate not found or access denied")

        if not estimate.items and estimate.total == decimal.Decimal("0.00"):
            raise EstimateNotFoundException("No calculation snapshot found for estimate")

        # Derive subtotals from snapshot items
        paint_subtotal = sum((i.total_price for i in estimate.items if i.item_type == "PAINT"), decimal.Decimal("0.00"))
        material_subtotal = sum((i.total_price for i in estimate.items if i.item_type == "MATERIAL"), decimal.Decimal("0.00"))
        labour_subtotal = sum((i.total_price for i in estimate.items if i.item_type == "LABOUR"), decimal.Decimal("0.00"))

        discount_pct = 0.0
        if estimate.subtotal > 0 and estimate.discount > 0:
            discount_pct = float(round((estimate.discount / estimate.subtotal) * 100, 2))

        taxable = estimate.subtotal - estimate.discount
        tax_pct = 0.0
        if taxable > 0 and estimate.tax > 0:
            tax_pct = float(round((estimate.tax / taxable) * 100, 2))

        return self._build_response(estimate, discount_pct, tax_pct, paint_subtotal, material_subtotal, labour_subtotal)

    async def finalize_estimate(
        self, db: AsyncSession, user_id: UUID, estimate_id: UUID
    ) -> EstimateCalculationResponse:
        """Finalize draft estimate status to FINALIZED."""
        estimate = await self.estimate_repo.get_by_id(db, estimate_id, user_id)
        if not estimate:
            raise EstimateNotFoundException("Estimate not found or access denied")

        if estimate.status == EstimateStatus.FINALIZED:
            raise EstimateValidationException("Estimate is already finalized")
        if estimate.status == EstimateStatus.CANCELLED:
            raise EstimateValidationException("Cancelled estimate cannot be finalized")

        if not estimate.items or estimate.total <= 0:
            raise EstimateValidationException(
                "Estimate must be calculated before finalization"
            )

        estimate.status = EstimateStatus.FINALIZED
        await db.commit()

        reloaded = await self.estimate_repo.get_by_id(db, estimate.id, user_id)
        return await self.get_calculation(db, user_id, reloaded.id)

    @staticmethod
    def _build_response(
        estimate: Estimate,
        discount_percentage: float,
        tax_percentage: float,
        paint_subtotal: Optional[decimal.Decimal] = None,
        material_subtotal: Optional[decimal.Decimal] = None,
        labour_subtotal: Optional[decimal.Decimal] = None,
    ) -> EstimateCalculationResponse:
        if paint_subtotal is None:
            paint_subtotal = sum((i.total_price for i in estimate.items if i.item_type == "PAINT"), decimal.Decimal("0.00"))
        if material_subtotal is None:
            material_subtotal = sum((i.total_price for i in estimate.items if i.item_type == "MATERIAL"), decimal.Decimal("0.00"))
        if labour_subtotal is None:
            labour_subtotal = sum((i.total_price for i in estimate.items if i.item_type == "LABOUR"), decimal.Decimal("0.00"))

        taxable = estimate.subtotal - estimate.discount

        return EstimateCalculationResponse(
            estimate_id=estimate.id,
            estimate_number=estimate.estimate_number,
            status=estimate.status.value,
            paint_subtotal=paint_subtotal,
            material_subtotal=material_subtotal,
            labour_subtotal=labour_subtotal,
            subtotal=estimate.subtotal,
            discount_percentage=discount_percentage,
            discount_amount=estimate.discount,
            taxable_amount=taxable,
            tax_percentage=tax_percentage,
            tax_amount=estimate.tax,
            final_total=estimate.total,
            items=[EstimateItemResponse.model_validate(i) for i in estimate.items],
        )


estimate_calculation_service = EstimateCalculationService()
