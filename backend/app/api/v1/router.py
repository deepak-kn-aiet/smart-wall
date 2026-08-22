from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.buildings import router as buildings_router
from app.api.v1.construction_stages import router as construction_stages_router
from app.api.v1.customers import router as customers_router
from app.api.v1.estimates import router as estimates_router
from app.api.v1.labour_rates import router as labour_rates_router
from app.api.v1.labour_roles import router as labour_roles_router
from app.api.v1.labour_work_types import router as labour_work_types_router
from app.api.v1.materials import router as materials_router
from app.api.v1.paint_brands import router as paint_brands_router
from app.api.v1.paint_products import router as paint_products_router
from app.api.v1.project_expenses import router as project_expenses_router
from app.api.v1.project_labour import router as project_labour_router
from app.api.v1.project_materials import router as project_materials_router
from app.api.v1.project_workers import router as project_workers_router
from app.api.v1.projects import router as projects_router
from app.api.v1.quotations import router as quotations_router
from app.api.v1.rooms import router as rooms_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(customers_router)
api_router.include_router(buildings_router)
api_router.include_router(rooms_router)
api_router.include_router(paint_brands_router)
api_router.include_router(paint_products_router)
api_router.include_router(materials_router)
api_router.include_router(labour_roles_router)
api_router.include_router(labour_work_types_router)
api_router.include_router(labour_rates_router)
api_router.include_router(estimates_router)
api_router.include_router(quotations_router)
api_router.include_router(projects_router)
api_router.include_router(construction_stages_router)
api_router.include_router(project_materials_router)
api_router.include_router(project_labour_router)
api_router.include_router(project_expenses_router)
api_router.include_router(project_workers_router)


