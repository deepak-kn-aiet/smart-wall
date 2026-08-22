from app.repositories.building_repository import (
    BuildingRepository,
    building_repository,
)
from app.repositories.customer_repository import (
    CustomerRepository,
    customer_repository,
)
from app.repositories.estimate_item_repository import (
    EstimateItemRepository,
    estimate_item_repository,
)
from app.repositories.estimate_repository import (
    EstimateRepository,
    estimate_repository,
)
from app.repositories.labour_rate_repository import (
    LabourRateRepository,
    labour_rate_repository,
)
from app.repositories.labour_role_repository import (
    LabourRoleRepository,
    labour_role_repository,
)
from app.repositories.labour_work_type_repository import (
    LabourWorkTypeRepository,
    labour_work_type_repository,
)
from app.repositories.material_repository import (
    MaterialRepository,
    material_repository,
)
from app.repositories.paint_brand_repository import (
    PaintBrandRepository,
    paint_brand_repository,
)
from app.repositories.paint_pack_repository import (
    PaintPackRepository,
    paint_pack_repository,
)
from app.repositories.paint_product_repository import (
    PaintProductRepository,
    paint_product_repository,
)
from app.repositories.quotation_repository import (
    QuotationRepository,
    quotation_repository,
)
from app.repositories.room_repository import RoomRepository, room_repository
from app.repositories.user_repository import UserRepository, user_repository

__all__ = [
    "UserRepository",
    "user_repository",
    "CustomerRepository",
    "customer_repository",
    "BuildingRepository",
    "building_repository",
    "RoomRepository",
    "room_repository",
    "PaintBrandRepository",
    "paint_brand_repository",
    "PaintProductRepository",
    "paint_product_repository",
    "PaintPackRepository",
    "paint_pack_repository",
    "MaterialRepository",
    "material_repository",
    "LabourRoleRepository",
    "labour_role_repository",
    "LabourWorkTypeRepository",
    "labour_work_type_repository",
    "LabourRateRepository",
    "labour_rate_repository",
    "EstimateRepository",
    "estimate_repository",
    "EstimateItemRepository",
    "estimate_item_repository",
    "QuotationRepository",
    "quotation_repository",
]
