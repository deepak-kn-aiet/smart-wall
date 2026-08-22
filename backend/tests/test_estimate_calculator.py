import decimal
import pytest
from app.calculators.estimate_calculator import EstimateCalculator
from app.calculators.labour_calculator import LabourCalculator
from app.calculators.material_calculator import MaterialCalculator
from app.calculators.paint_calculator import PaintCalculator


def test_estimate_calculator_section_28_example():
    """Verify Section 28 exact scenario integration calculations."""
    paint_res = PaintCalculator.calculate(
        paintable_area_sqft=2000.0,
        coverage_sqft_per_litre=100.0,
        coats=2,
        wastage_percentage=10.0,
        price_per_litre=decimal.Decimal("650.00"),
    )
    assert paint_res.paint_cost == decimal.Decimal("28600.00")

    mat_res = MaterialCalculator.calculate(
        area_sqft=2000.0,
        consumption_rate=0.08,
        consumption_unit="KG_PER_SQFT",
        unit="KG",
        price=decimal.Decimal("45.00"),
    )
    assert mat_res.material_cost == decimal.Decimal("7200.00")

    labour_res = LabourCalculator.calculate(
        rate=decimal.Decimal("8.00"),
        unit="PER_SQFT",
        area_sqft=2000.0,
    )
    assert labour_res.labour_cost == decimal.Decimal("16000.00")

    agg_res = EstimateCalculator.calculate(
        paint_results=[paint_res],
        material_results=[mat_res],
        labour_results=[labour_res],
        discount_percentage=5.0,
        tax_percentage=18.0,
    )

    assert agg_res.paint_subtotal == decimal.Decimal("28600.00")
    assert agg_res.material_subtotal == decimal.Decimal("7200.00")
    assert agg_res.labour_subtotal == decimal.Decimal("16000.00")

    assert agg_res.subtotal == decimal.Decimal("51800.00")
    assert agg_res.discount_amount == decimal.Decimal("2590.00")
    assert agg_res.taxable_amount == decimal.Decimal("49210.00")
    assert agg_res.tax_amount == decimal.Decimal("8857.80")
    assert agg_res.final_total == decimal.Decimal("58067.80")


def test_estimate_calculator_zero_discount_and_tax():
    paint_res = PaintCalculator.calculate(
        paintable_area_sqft=1000.0,
        coverage_sqft_per_litre=100.0,
        coats=2,
        wastage_percentage=0.0,
        price_per_litre=decimal.Decimal("500.00"),
    )
    agg_res = EstimateCalculator.calculate(
        paint_results=[paint_res],
        discount_percentage=0.0,
        tax_percentage=0.0,
    )

    assert agg_res.subtotal == decimal.Decimal("10000.00")
    assert agg_res.discount_amount == decimal.Decimal("0.00")
    assert agg_res.tax_amount == decimal.Decimal("0.00")
    assert agg_res.final_total == decimal.Decimal("10000.00")


def test_estimate_calculator_validations():
    # Negative discount
    with pytest.raises(ValueError, match="Discount"):
        EstimateCalculator.calculate(discount_percentage=-5.0)

    # Discount > 100
    with pytest.raises(ValueError, match="Discount"):
        EstimateCalculator.calculate(discount_percentage=105.0)

    # Negative tax
    with pytest.raises(ValueError, match="Tax"):
        EstimateCalculator.calculate(tax_percentage=-1.0)

    # Tax > 100
    with pytest.raises(ValueError, match="Tax"):
        EstimateCalculator.calculate(tax_percentage=110.0)
