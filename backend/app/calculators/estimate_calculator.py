import decimal
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Optional

from app.calculators.labour_calculator import LabourCalculationResult
from app.calculators.material_calculator import MaterialCalculationResult
from app.calculators.paint_calculator import PaintCalculationResult


@dataclass(frozen=True)
class EstimateCalculationResult:
    """Immutable data transfer object representing the aggregated cost summary of an estimate."""

    paint_subtotal: Decimal
    material_subtotal: Decimal
    labour_subtotal: Decimal

    subtotal: Decimal
    discount_percentage: float
    discount_amount: Decimal
    taxable_amount: Decimal
    tax_percentage: float
    tax_amount: Decimal
    final_total: Decimal

    paint_results: List[PaintCalculationResult] = field(default_factory=list)
    material_results: List[MaterialCalculationResult] = field(default_factory=list)
    labour_results: List[LabourCalculationResult] = field(default_factory=list)


class EstimateCalculator:
    """Pure mathematical aggregator for combining paint, material, and labour calculations into subtotal, discount, tax, and final total."""

    @staticmethod
    def calculate(
        paint_results: Optional[List[PaintCalculationResult]] = None,
        material_results: Optional[List[MaterialCalculationResult]] = None,
        labour_results: Optional[List[LabourCalculationResult]] = None,
        discount_percentage: float = 0.0,
        tax_percentage: float = 0.0,
    ) -> EstimateCalculationResult:
        """Aggregate item cost outputs and compute subtotal, discount, tax, and final total.

        Order of Operations:
          1. Subtotal = sum(paint_costs) + sum(material_costs) + sum(labour_costs)
          2. Discount Amount = Subtotal * (discount_percentage / 100)
          3. Taxable Amount = Subtotal - Discount Amount
          4. Tax Amount = Taxable Amount * (tax_percentage / 100)
          5. Final Total = Taxable Amount + Tax Amount
        """
        if discount_percentage < 0 or discount_percentage > 100:
            raise ValueError("Discount percentage must be between 0 and 100")
        if tax_percentage < 0 or tax_percentage > 100:
            raise ValueError("Tax percentage must be between 0 and 100")

        p_list = paint_results or []
        m_list = material_results or []
        l_list = labour_results or []

        paint_subtotal = sum((p.paint_cost for p in p_list), Decimal("0.00"))
        material_subtotal = sum((m.material_cost for m in m_list), Decimal("0.00"))
        labour_subtotal = sum((l.labour_cost for l in l_list), Decimal("0.00"))

        subtotal = (paint_subtotal + material_subtotal + labour_subtotal).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        discount_pct_dec = Decimal(str(round(discount_percentage, 4)))
        discount_amount = (subtotal * discount_pct_dec / Decimal("100")).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        taxable_amount = subtotal - discount_amount

        tax_pct_dec = Decimal(str(round(tax_percentage, 4)))
        tax_amount = (taxable_amount * tax_pct_dec / Decimal("100")).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        final_total = taxable_amount + tax_amount

        return EstimateCalculationResult(
            paint_subtotal=paint_subtotal,
            material_subtotal=material_subtotal,
            labour_subtotal=labour_subtotal,
            subtotal=subtotal,
            discount_percentage=round(discount_percentage, 2),
            discount_amount=discount_amount,
            taxable_amount=taxable_amount,
            tax_percentage=round(tax_percentage, 2),
            tax_amount=tax_amount,
            final_total=final_total,
            paint_results=p_list,
            material_results=m_list,
            labour_results=l_list,
        )


estimate_calculator = EstimateCalculator()
