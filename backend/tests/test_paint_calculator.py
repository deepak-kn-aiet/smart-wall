import decimal
import pytest
from app.calculators.paint_calculator import PaintCalculator


def test_paint_calculator_exact_section_22_example():
    """Verify Section 22 mandatory test case calculations."""
    res = PaintCalculator.calculate(
        paintable_area_sqft=2000.0,
        coverage_sqft_per_litre=100.0,
        coats=2,
        wastage_percentage=10.0,
        price_per_litre=decimal.Decimal("650.00"),
    )

    assert res.base_quantity_litres == 40.0
    assert res.wastage_quantity_litres == 4.0
    assert res.required_quantity_litres == 44.0
    assert res.paint_cost == decimal.Decimal("28600.00")


def test_paint_calculator_zero_wastage():
    res = PaintCalculator.calculate(
        paintable_area_sqft=1000.0,
        coverage_sqft_per_litre=100.0,
        coats=2,
        wastage_percentage=0.0,
        price_per_litre=decimal.Decimal("500.00"),
    )

    assert res.base_quantity_litres == 20.0
    assert res.wastage_quantity_litres == 0.0
    assert res.required_quantity_litres == 20.0
    assert res.paint_cost == decimal.Decimal("10000.00")


def test_paint_calculator_decimal_inputs():
    res = PaintCalculator.calculate(
        paintable_area_sqft=1250.75,
        coverage_sqft_per_litre=105.50,
        coats=2,
        wastage_percentage=12.5,
        price_per_litre=decimal.Decimal("650.25"),
    )

    assert res.base_quantity_litres > 0
    assert res.required_quantity_litres > res.base_quantity_litres
    assert isinstance(res.paint_cost, decimal.Decimal)


def test_paint_calculator_validation():
    # Zero / negative area
    with pytest.raises(ValueError, match="Paintable area"):
        PaintCalculator.calculate(0, 100, 2, 10, decimal.Decimal("650"))

    # Zero / negative coverage
    with pytest.raises(ValueError, match="Coverage"):
        PaintCalculator.calculate(2000, 0, 2, 10, decimal.Decimal("650"))

    # Zero / negative coats
    with pytest.raises(ValueError, match="Coats"):
        PaintCalculator.calculate(2000, 100, 0, 10, decimal.Decimal("650"))

    # Invalid wastage
    with pytest.raises(ValueError, match="Wastage"):
        PaintCalculator.calculate(2000, 100, 2, -5, decimal.Decimal("650"))
    with pytest.raises(ValueError, match="Wastage"):
        PaintCalculator.calculate(2000, 100, 2, 105, decimal.Decimal("650"))

    # Negative price
    with pytest.raises(ValueError, match="Price"):
        PaintCalculator.calculate(2000, 100, 2, 10, decimal.Decimal("-50"))
