import decimal
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


@dataclass(frozen=True)
class PaintCalculationResult:
    """Immutable data transfer object representing the deterministic result of a paint calculation."""

    paintable_area_sqft: float
    coverage_sqft_per_litre: float
    coats: int
    wastage_percentage: float

    base_quantity_litres: float
    wastage_quantity_litres: float
    required_quantity_litres: float

    price_per_litre: Decimal
    paint_cost: Decimal


class PaintCalculator:
    """Pure mathematical calculator for paint quantity and paint cost calculations."""

    @staticmethod
    def calculate(
        paintable_area_sqft: float,
        coverage_sqft_per_litre: float,
        coats: int,
        wastage_percentage: float,
        price_per_litre: Decimal,
    ) -> PaintCalculationResult:
        """Calculate paint quantity requirement and monetary cost.

        Formulas:
          base_quantity_litres = (paintable_area_sqft * coats) / coverage_sqft_per_litre
          wastage_quantity_litres = base_quantity_litres * (wastage_percentage / 100)
          required_quantity_litres = base_quantity_litres + wastage_quantity_litres
          paint_cost = required_quantity_litres * price_per_litre
        """
        if paintable_area_sqft <= 0:
            raise ValueError("Paintable area must be greater than zero")
        if coverage_sqft_per_litre <= 0:
            raise ValueError("Coverage sqft per litre must be greater than zero")
        if coats <= 0:
            raise ValueError("Coats must be a positive integer")
        if wastage_percentage < 0 or wastage_percentage > 100:
            raise ValueError("Wastage percentage must be between 0 and 100")
        if price_per_litre < 0:
            raise ValueError("Price per litre cannot be negative")

        base_quantity = (paintable_area_sqft * coats) / coverage_sqft_per_litre
        wastage_quantity = base_quantity * (wastage_percentage / 100.0)
        required_quantity = base_quantity + wastage_quantity

        # Decimal monetary precision calculation
        required_qty_dec = Decimal(str(round(required_quantity, 6)))
        raw_cost = required_qty_dec * price_per_litre
        paint_cost = raw_cost.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        return PaintCalculationResult(
            paintable_area_sqft=round(paintable_area_sqft, 2),
            coverage_sqft_per_litre=round(coverage_sqft_per_litre, 2),
            coats=coats,
            wastage_percentage=round(wastage_percentage, 2),
            base_quantity_litres=round(base_quantity, 4),
            wastage_quantity_litres=round(wastage_quantity, 4),
            required_quantity_litres=round(required_quantity, 4),
            price_per_litre=price_per_litre,
            paint_cost=paint_cost,
        )


paint_calculator = PaintCalculator()
