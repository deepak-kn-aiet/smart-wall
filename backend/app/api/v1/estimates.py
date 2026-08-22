from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import (
    BuildingNotFoundException,
    CustomerNotFoundException,
    EstimateNotFoundException,
    EstimateValidationException,
    LabourRateNotFoundException,
    MaterialNotFoundException,
    PaintProductNotFoundException,
)
from app.models.user import User
from app.schemas.estimate import (
    EstimateCreate,
    EstimateListResponse,
    EstimateResponse,
    EstimateUpdate,
)
from app.schemas.estimate_calculation import (
    EstimateCalculateRequest,
    EstimateCalculationResponse,
)
from app.schemas.labour_calculation import (
    LabourCalculationRequest,
    LabourCalculationResponse,
)
from app.schemas.material_calculation import (
    MaterialCalculationRequest,
    MaterialCalculationResponse,
)
from app.schemas.paint_calculation import (
    PaintCalculationRequest,
    PaintCalculationResponse,
)
from app.services.estimate_calculation_service import estimate_calculation_service
from app.services.estimate_service import estimate_service
from app.services.labour_calculation_service import labour_calculation_service
from app.services.material_calculation_service import material_calculation_service
from app.services.paint_calculation_service import paint_calculation_service

router = APIRouter(prefix="/estimates", tags=["Estimates"])


@router.post(
    "",
    response_model=EstimateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create estimate",
)
async def create_estimate(
    payload: EstimateCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new draft estimate after verifying ownership of customer and building."""
    try:
        return await estimate_service.create_estimate(
            db, user_id=current_user.id, payload=payload
        )
    except (CustomerNotFoundException, BuildingNotFoundException) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "",
    response_model=EstimateListResponse,
    status_code=status.HTTP_200_OK,
    summary="List estimates",
)
async def list_estimates(
    customer_id: Optional[UUID] = Query(None, description="Filter by customer ID"),
    building_id: Optional[UUID] = Query(None, description="Filter by building ID"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status (DRAFT, FINALIZED, CANCELLED)"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List estimates owned by authenticated user."""
    return await estimate_service.list_estimates(
        db,
        user_id=current_user.id,
        customer_id=customer_id,
        building_id=building_id,
        status=status_filter,
        page=page,
        limit=limit,
    )


@router.get(
    "/{estimate_id}",
    response_model=EstimateResponse,
    status_code=status.HTTP_200_OK,
    summary="Get estimate by ID",
)
async def get_estimate(
    estimate_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details of a specific estimate owned by user."""
    try:
        return await estimate_service.get_estimate(
            db, user_id=current_user.id, estimate_id=estimate_id
        )
    except EstimateNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.put(
    "/{estimate_id}",
    response_model=EstimateResponse,
    status_code=status.HTTP_200_OK,
    summary="Update draft estimate",
)
async def update_estimate(
    estimate_id: UUID,
    payload: EstimateUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update title or notes of a draft estimate owned by user."""
    try:
        return await estimate_service.update_estimate(
            db, user_id=current_user.id, estimate_id=estimate_id, payload=payload
        )
    except EstimateNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except EstimateValidationException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.delete(
    "/{estimate_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete draft estimate",
)
async def delete_estimate(
    estimate_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a draft estimate owned by user."""
    try:
        await estimate_service.delete_estimate(
            db, user_id=current_user.id, estimate_id=estimate_id
        )
    except EstimateNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except EstimateValidationException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.post(
    "/{estimate_id}/paint-calculation",
    response_model=PaintCalculationResponse,
    status_code=status.HTTP_200_OK,
    summary="Calculate paint quantity and cost for estimate",
)
async def calculate_paint(
    estimate_id: UUID,
    payload: PaintCalculationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Calculate paint quantity requirement and monetary cost preview for a draft estimate."""
    try:
        return await paint_calculation_service.calculate_paint(
            db, user_id=current_user.id, estimate_id=estimate_id, payload=payload
        )
    except (EstimateNotFoundException, PaintProductNotFoundException) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except EstimateValidationException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.post(
    "/{estimate_id}/material-calculation",
    response_model=MaterialCalculationResponse,
    status_code=status.HTTP_200_OK,
    summary="Calculate material quantity and cost for estimate",
)
async def calculate_material(
    estimate_id: UUID,
    payload: MaterialCalculationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Calculate material quantity requirement and monetary cost preview for a draft estimate."""
    try:
        return await material_calculation_service.calculate_material(
            db, user_id=current_user.id, estimate_id=estimate_id, payload=payload
        )
    except (EstimateNotFoundException, MaterialNotFoundException) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except EstimateValidationException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.post(
    "/{estimate_id}/labour-calculation",
    response_model=LabourCalculationResponse,
    status_code=status.HTTP_200_OK,
    summary="Calculate labour quantity and cost for estimate",
)
async def calculate_labour(
    estimate_id: UUID,
    payload: LabourCalculationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Calculate labour quantity requirement and monetary cost preview for a draft estimate."""
    try:
        return await labour_calculation_service.calculate_labour(
            db, user_id=current_user.id, estimate_id=estimate_id, payload=payload
        )
    except (EstimateNotFoundException, LabourRateNotFoundException) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except EstimateValidationException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.post(
    "/{estimate_id}/calculate",
    response_model=EstimateCalculationResponse,
    status_code=status.HTTP_200_OK,
    summary="Calculate full estimate costs and persist snapshot",
)
async def calculate_full_estimate(
    estimate_id: UUID,
    payload: EstimateCalculateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Calculate complete estimate (paints, materials, labour, discount, tax) and persist snapshot items."""
    try:
        return await estimate_calculation_service.calculate_estimate(
            db, user_id=current_user.id, estimate_id=estimate_id, payload=payload
        )
    except (
        EstimateNotFoundException,
        PaintProductNotFoundException,
        MaterialNotFoundException,
        LabourRateNotFoundException,
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except EstimateValidationException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.get(
    "/{estimate_id}/calculation",
    response_model=EstimateCalculationResponse,
    status_code=status.HTTP_200_OK,
    summary="Get calculated estimate snapshot",
)
async def get_estimate_calculation(
    estimate_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve persisted calculation snapshot for an estimate."""
    try:
        return await estimate_calculation_service.get_calculation(
            db, user_id=current_user.id, estimate_id=estimate_id
        )
    except EstimateNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.post(
    "/{estimate_id}/finalize",
    response_model=EstimateCalculationResponse,
    status_code=status.HTTP_200_OK,
    summary="Finalize draft estimate",
)
async def finalize_estimate(
    estimate_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Finalize a calculated draft estimate (status -> FINALIZED). Make calculation snapshot immutable."""
    try:
        return await estimate_calculation_service.finalize_estimate(
            db, user_id=current_user.id, estimate_id=estimate_id
        )
    except EstimateNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except EstimateValidationException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
