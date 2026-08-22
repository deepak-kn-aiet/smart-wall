import datetime
import decimal
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import (
    DuplicateQuotationException,
    EstimateNotFoundException,
    EstimateValidationException,
    QuotationNotFoundException,
)
from app.models.quotation import QuotationStatus
from app.models.user import User
from app.schemas.quotation import (
    QuotationCreate,
    QuotationHistoryDetailResponse,
    QuotationHistoryListResponse,
    QuotationListResponse,
    QuotationResponse,
    QuotationRevise,
    QuotationRevisionListResponse,
    QuotationWorkflowReasonRequest,
)
from app.services.quotation_history_service import quotation_history_service
from app.services.quotation_service import quotation_service
from app.services.quotation_workflow_service import quotation_workflow_service

router = APIRouter(prefix="/quotations", tags=["Quotations"])


@router.post(
    "",
    response_model=QuotationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create quotation from finalized estimate",
)
async def create_quotation(
    payload: QuotationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a formal quotation snapshot from a finalized estimate."""
    try:
        return await quotation_service.create_quotation(
            db, user_id=current_user.id, payload=payload
        )
    except EstimateNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except DuplicateQuotationException as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )
    except EstimateValidationException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.get(
    "",
    response_model=QuotationListResponse,
    status_code=status.HTTP_200_OK,
    summary="List user quotations",
)
async def list_quotations(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List quotations owned by authenticated user."""
    return await quotation_service.list_quotations(
        db, user_id=current_user.id, page=page, limit=limit
    )


@router.get(
    "/history",
    response_model=QuotationHistoryListResponse,
    status_code=status.HTTP_200_OK,
    summary="List quotation history with search, filters, and pagination",
)
async def list_quotation_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, description="Search quotation number, customer name, or building name"),
    quotation_status: Optional[QuotationStatus] = Query(None, alias="status", description="Filter by quotation status"),
    customer_id: Optional[UUID] = Query(None, description="Filter by customer ID"),
    created_from: Optional[datetime.date] = Query(None, description="Filter created on or after date"),
    created_to: Optional[datetime.date] = Query(None, description="Filter created on or before date"),
    min_amount: Optional[decimal.Decimal] = Query(None, description="Filter minimum final total"),
    max_amount: Optional[decimal.Decimal] = Query(None, description="Filter maximum final total"),
    latest_only: bool = Query(False, description="Return only the latest quotation in each revision chain"),
    sort_by: str = Query("created_at", description="Field to sort by (created_at, updated_at, final_total, quotation_number, status)"),
    sort_order: str = Query("desc", description="Sort direction (asc or desc)"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List paginated read-only quotation history for authenticated user."""
    try:
        return await quotation_history_service.list_quotation_history(
            db,
            user_id=current_user.id,
            page=page,
            page_size=page_size,
            search=search,
            status=quotation_status,
            customer_id=customer_id,
            created_from=created_from,
            created_to=created_to,
            min_amount=min_amount,
            max_amount=max_amount,
            latest_only=latest_only,
            sort_by=sort_by,
            sort_order=sort_order,
        )
    except EstimateValidationException as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )


@router.get(
    "/number/{quotation_number}",
    response_model=QuotationResponse,
    status_code=status.HTTP_200_OK,
    summary="Get quotation by number",
)
async def get_quotation_by_number(
    quotation_number: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details of a specific quotation by quotation_number."""
    try:
        return await quotation_service.get_quotation_by_number(
            db, user_id=current_user.id, quotation_number=quotation_number
        )
    except QuotationNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "/{quotation_id}",
    response_model=QuotationResponse,
    status_code=status.HTTP_200_OK,
    summary="Get quotation by ID",
)
async def get_quotation(
    quotation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details of a specific quotation by ID."""
    try:
        return await quotation_service.get_quotation(
            db, user_id=current_user.id, quotation_id=quotation_id
        )
    except QuotationNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "/{quotation_id}/history",
    response_model=QuotationHistoryDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get detailed status timeline for a specific quotation",
)
async def get_quotation_history_detail(
    quotation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve detailed status timeline of events for a quotation."""
    try:
        return await quotation_history_service.get_quotation_history_detail(
            db, user_id=current_user.id, quotation_id=quotation_id
        )
    except QuotationNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "/{quotation_id}/pdf",
    response_class=Response,
    status_code=status.HTTP_200_OK,
    summary="Generate PDF for a quotation",
    responses={
        200: {
            "content": {"application/pdf": {}},
            "description": "Returns the generated PDF file stream.",
        }
    },
)
async def get_quotation_pdf(
    quotation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate and return a professional A4 PDF for a specific quotation snapshot."""
    try:
        pdf_bytes, filename = await quotation_service.generate_quotation_pdf(
            db, user_id=current_user.id, quotation_id=quotation_id
        )
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"'
            },
        )
    except QuotationNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.post(
    "/{quotation_id}/revise",
    response_model=QuotationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new quotation revision based on a new finalized estimate",
)
async def revise_quotation(
    quotation_id: UUID,
    payload: QuotationRevise,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new quotation revision based on a new finalized estimate."""
    try:
        return await quotation_service.revise_quotation(
            db, user_id=current_user.id, quotation_id=quotation_id, payload=payload
        )
    except (QuotationNotFoundException, EstimateNotFoundException) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except DuplicateQuotationException as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )
    except EstimateValidationException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.get(
    "/{quotation_id}/revisions",
    response_model=QuotationRevisionListResponse,
    status_code=status.HTTP_200_OK,
    summary="List all revisions in the quotation chain",
)
async def get_quotation_revisions(
    quotation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve all revisions in the quotation revision chain."""
    try:
        return await quotation_service.get_quotation_revisions(
            db, user_id=current_user.id, quotation_id=quotation_id
        )
    except QuotationNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.post(
    "/{quotation_id}/issue",
    response_model=QuotationResponse,
    status_code=status.HTTP_200_OK,
    summary="Issue quotation (DRAFT -> ISSUED)",
)
async def issue_quotation(
    quotation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Transition quotation status from DRAFT to ISSUED."""
    try:
        return await quotation_workflow_service.issue_quotation(
            db, user_id=current_user.id, quotation_id=quotation_id
        )
    except QuotationNotFoundException as exc:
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
    "/{quotation_id}/accept",
    response_model=QuotationResponse,
    status_code=status.HTTP_200_OK,
    summary="Accept quotation (ISSUED -> ACCEPTED)",
)
async def accept_quotation(
    quotation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Transition quotation status from ISSUED to ACCEPTED."""
    try:
        return await quotation_workflow_service.accept_quotation(
            db, user_id=current_user.id, quotation_id=quotation_id
        )
    except QuotationNotFoundException as exc:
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
    "/{quotation_id}/reject",
    response_model=QuotationResponse,
    status_code=status.HTTP_200_OK,
    summary="Reject quotation (ISSUED -> REJECTED)",
)
async def reject_quotation(
    quotation_id: UUID,
    payload: Optional[QuotationWorkflowReasonRequest] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Transition quotation status from ISSUED to REJECTED."""
    try:
        reason = payload.reason if payload else None
        return await quotation_workflow_service.reject_quotation(
            db, user_id=current_user.id, quotation_id=quotation_id, reason=reason
        )
    except QuotationNotFoundException as exc:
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
    "/{quotation_id}/cancel",
    response_model=QuotationResponse,
    status_code=status.HTTP_200_OK,
    summary="Cancel quotation (DRAFT or ISSUED -> CANCELLED)",
)
async def cancel_quotation(
    quotation_id: UUID,
    payload: Optional[QuotationWorkflowReasonRequest] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Transition quotation status from DRAFT or ISSUED to CANCELLED."""
    try:
        reason = payload.reason if payload else None
        return await quotation_workflow_service.cancel_quotation(
            db, user_id=current_user.id, quotation_id=quotation_id, reason=reason
        )
    except QuotationNotFoundException as exc:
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
    "/{quotation_id}/expire",
    response_model=QuotationResponse,
    status_code=status.HTTP_200_OK,
    summary="Expire quotation (ISSUED -> EXPIRED)",
)
async def expire_quotation(
    quotation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Transition quotation status from ISSUED to EXPIRED if valid_until has passed."""
    try:
        return await quotation_workflow_service.expire_quotation(
            db, user_id=current_user.id, quotation_id=quotation_id
        )
    except QuotationNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except EstimateValidationException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
