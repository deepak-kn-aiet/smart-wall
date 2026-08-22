import decimal
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


@dataclass(frozen=True)
class MaterialCalculationResult:
    """Immutable data transfer object representing the deterministic result of a material calculation."""

    area_sqft: float
    consumption_rate: float
    consumption_unit: str

    required_quantity: float
    unit: str

    price: Decimal
    material_cost: Decimal


class MaterialCalculator:
    """Pure mathematical calculator for material quantity and material cost calculations."""

    @staticmethod
    def calculate(
        area_sqft: float,
        consumption_rate: float,
        consumption_unit: str,
        unit: str,
        price: Decimal,
    ) -> MaterialCalculationResult:
        """Calculate material quantity requirement and monetary cost based on consumption unit semantics.

        Supported unit semantics:
          - Rate per sqft (e.g. KG_PER_SQFT, LITRE_PER_SQFT, PIECE_PER_SQFT):
            required_quantity = area_sqft * consumption_rate
          - Sqft per unit (e.g. SQFT_PER_UNIT, SQFT_PER_LITRE, SQFT_PER_KG):
            required_quantity = area_sqft / consumption_rate
        """
        if area_sqft <= 0:
            raise ValueError("Area must be greater than zero")
        if consumption_rate <= 0:
            raise ValueError("Consumption rate must be greater than zero")
        if price < 0:
            raise ValueError("Price cannot be negative")

        c_unit_upper = consumption_unit.strip().upper()

        if "SQFT_PER" in c_unit_upper or c_unit_upper == "SQFT_PER_UNIT":
            # Coverage based calculation: area / rate
            required_qty = area_sqft / consumption_rate
        else:
            # Rate per area calculation: area * rate
            required_qty = area_sqft * consumption_rate

        # Decimal monetary precision calculation
        required_qty_dec = Decimal(str(round(required_qty, 6)))
        raw_cost = required_qty_dec * price
        material_cost = raw_cost.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        return MaterialCalculationResult(
            area_sqft=round(area_sqft, 2),
            consumption_rate=round(consumption_rate, 6),
            consumption_unit=consumption_unit,
            required_quantity=round(required_qty, 4),
            unit=unit,
            price=price,
            material_cost=material_cost,
        )


material_calculator = MaterialCalculator()
