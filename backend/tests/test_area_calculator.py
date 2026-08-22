import pytest

from app.calculators.area_calculator import (
    calculate_building_area_summary,
    calculate_ceiling_area,
    calculate_paintable_wall_area,
    calculate_room_areas,
    calculate_wall_area,
)
from app.core.exceptions import InvalidDimensionsException


def test_basic_wall_calculation():
    # 20 * 15 * 10 -> 2 * (20 + 15) * 10 = 700 sq.ft
    wall_area = calculate_wall_area(20.0, 15.0, 10.0)
    assert wall_area == 700.0


def test_ceiling_calculation():
    # 20 * 15 = 300 sq.ft
    ceiling_area = calculate_ceiling_area(20.0, 15.0)
    assert ceiling_area == 300.0


def test_deduction_calculation():
    # 700 - 21 - 30 = 649 sq.ft
    paintable_wall = calculate_paintable_wall_area(700.0, 21.0, 30.0)
    assert paintable_wall == 649.0


def test_invalid_deduction_raises_exception():
    # Door (400) + Window (400) = 800 > 700 wall area
    with pytest.raises(InvalidDimensionsException) as exc_info:
        calculate_paintable_wall_area(700.0, 400.0, 400.0)
    assert "exceeds total wall area" in str(exc_info.value)


def test_ceiling_disabled():
    areas_enabled = calculate_room_areas(
        length=20.0, width=15.0, height=10.0, door_area=21.0, window_area=30.0, ceiling_required=True
    )
    assert areas_enabled["wall_area"] == 700.0
    assert areas_enabled["ceiling_area"] == 300.0
    assert areas_enabled["paintable_wall_area"] == 649.0
    assert areas_enabled["total_paintable_area"] == 949.0  # 649 + 300

    areas_disabled = calculate_room_areas(
        length=20.0, width=15.0, height=10.0, door_area=21.0, window_area=30.0, ceiling_required=False
    )
    assert areas_disabled["total_paintable_area"] == 649.0  # ceiling not included


def test_multiple_rooms_building_summary():
    rooms = [
        {
            "length": 20.0,
            "width": 15.0,
            "height": 10.0,
            "door_area": 21.0,
            "window_area": 30.0,
            "ceiling_required": True,
        },
        {
            "length": 10.0,
            "width": 10.0,
            "height": 10.0,
            "door_area": 10.0,
            "window_area": 10.0,
            "ceiling_required": False,
        },
    ]
    # Room 1: wall 700, ceiling 300, paintable_wall 649, total 949
    # Room 2: wall 400, ceiling 100, paintable_wall 380, total 380
    summary = calculate_building_area_summary(rooms)
    assert summary["room_count"] == 2
    assert summary["total_wall_area"] == 1100.0
    assert summary["total_ceiling_area"] == 400.0
    assert summary["total_paintable_wall_area"] == 1029.0
    assert summary["total_paintable_area"] == 1329.0
