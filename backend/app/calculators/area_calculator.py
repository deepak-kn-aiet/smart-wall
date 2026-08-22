from typing import Any, Dict, List

from app.core.exceptions import InvalidDimensionsException


def calculate_wall_area(length: float, width: float, height: float) -> float:
    """Calculate gross wall surface area in square units: 2 * (length + width) * height."""
    if length <= 0 or width <= 0 or height <= 0:
        raise InvalidDimensionsException("Room dimensions (length, width, height) must be positive numbers")
    return round(2 * (length + width) * height, 2)


def calculate_ceiling_area(length: float, width: float) -> float:
    """Calculate ceiling surface area in square units: length * width."""
    if length <= 0 or width <= 0:
        raise InvalidDimensionsException("Room length and width must be positive numbers")
    return round(length * width, 2)


def calculate_paintable_wall_area(
    wall_area: float, door_area: float, window_area: float
) -> float:
    """Calculate net paintable wall surface area subtracting door and window deductions."""
    if door_area < 0 or window_area < 0:
        raise InvalidDimensionsException("Door and window deduction areas cannot be negative")

    total_deductions = door_area + window_area
    if total_deductions > wall_area:
        raise InvalidDimensionsException(
            f"Total opening deduction area ({total_deductions:.2f}) exceeds total wall area ({wall_area:.2f})"
        )

    return round(wall_area - total_deductions, 2)


def calculate_room_areas(
    length: float,
    width: float,
    height: float,
    door_area: float = 0.0,
    window_area: float = 0.0,
    ceiling_required: bool = True,
) -> Dict[str, float]:
    """Calculate all surface area metrics for a single room."""
    wall_area = calculate_wall_area(length, width, height)
    ceiling_area = calculate_ceiling_area(length, width)
    paintable_wall_area = calculate_paintable_wall_area(wall_area, door_area, window_area)

    total_paintable_area = paintable_wall_area
    if ceiling_required:
        total_paintable_area += ceiling_area

    return {
        "wall_area": wall_area,
        "ceiling_area": ceiling_area,
        "paintable_wall_area": paintable_wall_area,
        "total_paintable_area": round(total_paintable_area, 2),
    }


def calculate_building_area_summary(rooms_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate surface area totals for all rooms in a building."""
    total_wall_area = 0.0
    total_ceiling_area = 0.0
    total_paintable_wall_area = 0.0
    total_paintable_area = 0.0

    for room in rooms_data:
        areas = calculate_room_areas(
            length=room["length"],
            width=room["width"],
            height=room["height"],
            door_area=room.get("door_area", 0.0),
            window_area=room.get("window_area", 0.0),
            ceiling_required=room.get("ceiling_required", True),
        )
        total_wall_area += areas["wall_area"]
        total_ceiling_area += areas["ceiling_area"]
        total_paintable_wall_area += areas["paintable_wall_area"]
        total_paintable_area += areas["total_paintable_area"]

    return {
        "total_wall_area": round(total_wall_area, 2),
        "total_ceiling_area": round(total_ceiling_area, 2),
        "total_paintable_wall_area": round(total_paintable_wall_area, 2),
        "total_paintable_area": round(total_paintable_area, 2),
        "room_count": len(rooms_data),
    }
