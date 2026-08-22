import decimal
import pytest
from app.calculators.material_calculator import MaterialCalculator


def test_material_calculator_section_27_example():
    """Verify Section 27 mandatory test case calculations."""
    res = MaterialCalculator.calculate(
        area_sqft=2000.0,
        consumption_rate=0.08,
        consumption_unit="KG_PER_SQFT",
        unit="KG",
        price=decimal.Decimal("45.00"),
    )

    assert res.required_quantity == 160.0
    assert res.unit == "KG"
    assert res.material_cost == decimal.Decimal("7200.00")


def test_material_calculator_sqft_per_unit_section_28():
    """Verify Section 28 SQFT_PER_UNIT division calculation logic."""
    res = MaterialCalculator.calculate(
        area_sqft=1000.0,
        consumption_rate=100.0,
        consumption_unit="SQFT_PER_UNIT",
        unit="unit",
        price=decimal.Decimal("250.00"),
    )

    assert res.required_quantity == 10.0
    assert res.material_cost == decimal.Decimal("2500.00")


def test_material_calculator_zero_price():
    res = MaterialCalculator.calculate(
        area_sqft=1000.0,
        consumption_rate=0.05,
        consumption_unit="KG_PER_SQFT",
        unit="KG",
        price=decimal.Decimal("0.00"),
    )

    assert res.required_quantity == 50.0
    assert res.material_cost == decimal.Decimal("0.00")


def test_material_calculator_decimal_inputs():
    res = MaterialCalculator.calculate(
        area_sqft=1250.75,
        consumption_rate=0.085,
        consumption_unit="KG_PER_SQFT",
        unit="KG",
        price=decimal.Decimal("45.25"),
    )

    assert res.required_quantity > 0
    assert isinstance(res.material_cost, decimal.Decimal)


def test_material_calculator_validation():
    # Zero / negative area
    with pytest.raises(ValueError, match="Area"):
        MaterialCalculator.calculate(0, 0.08, "KG_PER_SQFT", "KG", decimal.Decimal("45"))

    # Zero / negative consumption rate
    with pytest.raises(ValueError, match="Consumption rate"):
        MaterialCalculator.calculate(2000, 0, "KG_PER_SQFT", "KG", decimal.Decimal("45"))

    # Negative price
    with pytest.raises(ValueError, match="Price"):
        MaterialCalculator.calculate(2000, 0.08, "KG_PER_SQFT", "KG", decimal.Decimal("-10"))
