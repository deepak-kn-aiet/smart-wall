import decimal
import pytest
from app.calculators.labour_calculator import LabourCalculator


def test_labour_calculator_per_sqft_section_23():
    res = LabourCalculator.calculate(
        rate=decimal.Decimal("8.00"),
        unit="PER_SQFT",
        area_sqft=2000.0,
    )
    assert res.labour_quantity == 2000.0
    assert res.labour_cost == decimal.Decimal("16000.00")


def test_labour_calculator_per_sqft_per_coat_section_24():
    res = LabourCalculator.calculate(
        rate=decimal.Decimal("5.00"),
        unit="PER_SQFT_PER_COAT",
        area_sqft=2000.0,
        coats=2,
    )
    assert res.labour_quantity == 4000.0
    assert res.labour_cost == decimal.Decimal("20000.00")


def test_labour_calculator_per_room_section_25():
    res = LabourCalculator.calculate(
        rate=decimal.Decimal("500.00"),
        unit="PER_ROOM",
        room_count=5,
    )
    assert res.labour_quantity == 5.0
    assert res.labour_cost == decimal.Decimal("2500.00")


def test_labour_calculator_per_day_section_26():
    res = LabourCalculator.calculate(
        rate=decimal.Decimal("900.00"),
        unit="PER_DAY",
        labour_days=4.0,
    )
    assert res.labour_quantity == 4.0
    assert res.labour_cost == decimal.Decimal("3600.00")


def test_labour_calculator_per_hour_section_27():
    res = LabourCalculator.calculate(
        rate=decimal.Decimal("150.00"),
        unit="PER_HOUR",
        labour_hours=8.0,
    )
    assert res.labour_quantity == 8.0
    assert res.labour_cost == decimal.Decimal("1200.00")


def test_labour_calculator_fixed_section_28():
    res = LabourCalculator.calculate(
        rate=decimal.Decimal("2500.00"),
        unit="FIXED",
    )
    assert res.labour_quantity == 1.0
    assert res.labour_cost == decimal.Decimal("2500.00")


def test_labour_calculator_validations():
    # Negative rate
    with pytest.raises(ValueError, match="Rate"):
        LabourCalculator.calculate(rate=decimal.Decimal("-10.00"), unit="FIXED")

    # Missing / invalid area for PER_SQFT
    with pytest.raises(ValueError, match="Area"):
        LabourCalculator.calculate(rate=decimal.Decimal("10.00"), unit="PER_SQFT", area_sqft=0)

    # Missing coats for PER_SQFT_PER_COAT
    with pytest.raises(ValueError, match="Coats"):
        LabourCalculator.calculate(
            rate=decimal.Decimal("10.00"), unit="PER_SQFT_PER_COAT", area_sqft=100.0, coats=0
        )

    # Missing days for PER_DAY
    with pytest.raises(ValueError, match="Labour days"):
        LabourCalculator.calculate(rate=decimal.Decimal("100.00"), unit="PER_DAY", labour_days=None)

    # Missing hours for PER_HOUR
    with pytest.raises(ValueError, match="Labour hours"):
        LabourCalculator.calculate(rate=decimal.Decimal("100.00"), unit="PER_HOUR", labour_hours=0)

    # Unsupported unit
    with pytest.raises(ValueError, match="Unsupported"):
        LabourCalculator.calculate(rate=decimal.Decimal("100.00"), unit="UNKNOWN_UNIT")
