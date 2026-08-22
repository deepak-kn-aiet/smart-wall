import decimal
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional


@dataclass(frozen=True)
class LabourCalculationResult:
    """Immutable data transfer object representing the deterministic result of a labour calculation."""

    rate: Decimal
    unit: str

    area_sqft: Optional[float]
    room_count: Optional[int]
    coats: Optional[int]
    labour_days: Optional[float]
    labour_hours: Optional[float]

    labour_quantity: float
    labour_cost: Decimal


class LabourCalculator:
    """Pure mathematical calculator for labour quantity and monetary cost calculations."""

    @staticmethod
    def calculate(
        rate: Decimal,
        unit: str,
        area_sqft: Optional[float] = None,
        room_count: Optional[int] = None,
        coats: Optional[int] = None,
        labour_days: Optional[float] = None,
        labour_hours: Optional[float] = None,
    ) -> LabourCalculationResult:
        """Calculate labour quantity and cost based on unit-specific formulas.

        Supported rate units:
          - PER_SQFT: quantity = area_sqft, cost = area_sqft * rate
          - PER_SQFT_PER_COAT: quantity = area_sqft * coats, cost = quantity * rate
          - PER_ROOM: quantity = room_count, cost = room_count * rate
          - PER_DAY: quantity = labour_days, cost = labour_days * rate
          - PER_HOUR: quantity = labour_hours, cost = labour_hours * rate
          - FIXED: quantity = 1.0, cost = rate
        """
        if rate < 0:
            raise ValueError("Rate cannot be negative")

        unit_clean = unit.strip().upper()

        if unit_clean == "PER_SQFT":
            if area_sqft is None or area_sqft <= 0:
                raise ValueError("Area sqft must be greater than zero for PER_SQFT rate")
            quantity = area_sqft

        elif unit_clean == "PER_SQFT_PER_COAT":
            if area_sqft is None or area_sqft <= 0:
                raise ValueError("Area sqft must be greater than zero for PER_SQFT_PER_COAT rate")
            if coats is None or coats <= 0:
                raise ValueError("Coats must be a positive integer for PER_SQFT_PER_COAT rate")
            quantity = area_sqft * coats

        elif unit_clean == "PER_ROOM":
            if room_count is None or room_count <= 0:
                raise ValueError("Room count must be greater than zero for PER_ROOM rate")
            quantity = float(room_count)

        elif unit_clean == "PER_DAY":
            if labour_days is None or labour_days <= 0:
                raise ValueError("Labour days must be greater than zero for PER_DAY rate")
            quantity = float(labour_days)

        elif unit_clean == "PER_HOUR":
            if labour_hours is None or labour_hours <= 0:
                raise ValueError("Labour hours must be greater than zero for PER_HOUR rate")
            quantity = float(labour_hours)

        elif unit_clean == "FIXED":
            quantity = 1.0

        else:
            raise ValueError(f"Unsupported labour rate unit: {unit}")

        # Decimal monetary precision calculation
        quantity_dec = Decimal(str(round(quantity, 6)))
        raw_cost = quantity_dec * rate
        labour_cost = raw_cost.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        return LabourCalculationResult(
            rate=rate,
            unit=unit_clean,
            area_sqft=round(area_sqft, 2) if area_sqft is not None else None,
            room_count=room_count,
            coats=coats,
            labour_days=round(labour_days, 2) if labour_days is not None else None,
            labour_hours=round(labour_hours, 2) if labour_hours is not None else None,
            labour_quantity=round(quantity, 4),
            labour_cost=labour_cost,
        )


labour_calculator = LabourCalculator()
