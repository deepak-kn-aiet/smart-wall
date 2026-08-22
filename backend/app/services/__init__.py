from app.services.auth_service import AuthService, auth_service
from app.services.building_service import BuildingService, building_service
from app.services.customer_service import CustomerService, customer_service
from app.services.estimate_calculation_service import (
    EstimateCalculationService,
    estimate_calculation_service,
)
from app.services.estimate_service import EstimateService, estimate_service
from app.services.labour_calculation_service import (
    LabourCalculationService,
    labour_calculation_service,
)
from app.services.labour_rate_service import LabourRateService, labour_rate_service
from app.services.labour_role_service import LabourRoleService, labour_role_service
from app.services.labour_work_type_service import (
    LabourWorkTypeService,
    labour_work_type_service,
)
from app.services.material_calculation_service import (
    MaterialCalculationService,
    material_calculation_service,
)
from app.services.material_service import MaterialService, material_service
from app.services.paint_brand_service import PaintBrandService, paint_brand_service
from app.services.paint_calculation_service import (
    PaintCalculationService,
    paint_calculation_service,
)
from app.services.paint_product_service import (
    PaintProductService,
    paint_product_service,
)
from app.services.quotation_history_service import (
    QuotationHistoryService,
    quotation_history_service,
)
from app.services.quotation_number_service import (
    QuotationNumberService,
    quotation_number_service,
)
from app.services.quotation_pdf_service import (
    QuotationPDFService,
    quotation_pdf_service,
)
from app.services.quotation_service import QuotationService, quotation_service
from app.services.quotation_workflow_service import (
    QuotationWorkflowService,
    quotation_workflow_service,
)
from app.services.room_service import RoomService, room_service

__all__ = [
    "AuthService",
    "auth_service",
    "CustomerService",
    "customer_service",
    "BuildingService",
    "building_service",
    "RoomService",
    "room_service",
    "PaintBrandService",
    "paint_brand_service",
    "PaintProductService",
    "paint_product_service",
    "MaterialService",
    "material_service",
    "LabourRoleService",
    "labour_role_service",
    "LabourWorkTypeService",
    "labour_work_type_service",
    "LabourRateService",
    "labour_rate_service",
    "EstimateService",
    "estimate_service",
    "PaintCalculationService",
    "paint_calculation_service",
    "MaterialCalculationService",
    "material_calculation_service",
    "LabourCalculationService",
    "labour_calculation_service",
    "EstimateCalculationService",
    "estimate_calculation_service",
    "QuotationNumberService",
    "quotation_number_service",
    "QuotationService",
    "quotation_service",
    "QuotationWorkflowService",
    "quotation_workflow_service",
    "QuotationPDFService",
    "quotation_pdf_service",
    "QuotationHistoryService",
    "quotation_history_service",
]
