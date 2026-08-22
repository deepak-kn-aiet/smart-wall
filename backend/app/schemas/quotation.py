import decimal
from datetime import date, datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.quotation import QuotationStatus
from app.schemas.quotation_item import QuotationItemResponse


class CustomerSnapshotResponse(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None


class QuotationCreate(BaseModel):
    """Schema for creating a quotation from a finalized estimate."""

    estimate_id: UUID = Field(..., description="ID of the finalized estimate")
    valid_until: Optional[date] = Field(None, description="Optional expiry date for quotation")
    notes: Optional[str] = Field(None, max_length=2000, description="Optional notes or terms")


class QuotationRevise(BaseModel):
    """Schema for revising an existing quotation with a new finalized estimate."""

    estimate_id: UUID = Field(..., description="ID of the new finalized estimate")
    valid_until: Optional[date] = Field(None, description="Optional new validity date")
    notes: Optional[str] = Field(None, max_length=2000, description="Optional notes or terms")


class QuotationWorkflowReasonRequest(BaseModel):
    """Optional payload for workflow actions like reject/cancel."""

    reason: Optional[str] = Field(None, max_length=1000, description="Optional reason for workflow action")


class QuotationResponse(BaseModel):
    """Schema for returning quotation details."""

    id: UUID
    quotation_number: str
    estimate_id: UUID
    customer_id: UUID
    parent_quotation_id: Optional[UUID] = None
    revision_number: int = 1
    status: QuotationStatus
    issue_date: date
    valid_until: Optional[date] = None

    issued_at: Optional[datetime] = None
    accepted_at: Optional[datetime] = None
    rejected_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    expired_at: Optional[datetime] = None

    subtotal: decimal.Decimal
    discount_percentage: float
    discount_amount: decimal.Decimal
    tax_percentage: float
    tax_amount: decimal.Decimal
    final_total: decimal.Decimal

    customer: CustomerSnapshotResponse
    building_name: Optional[str] = None
    notes: Optional[str] = None

    items: List[QuotationItemResponse] = Field(default_factory=list)

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QuotationRevisionItem(BaseModel):
    """Schema representing an entry in a quotation's revision history chain."""

    id: UUID
    quotation_number: str
    revision_number: int
    parent_quotation_id: Optional[UUID] = None
    estimate_id: UUID
    status: QuotationStatus
    issue_date: date
    final_total: decimal.Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QuotationRevisionListResponse(BaseModel):
    """Response containing the list of revisions in a quotation chain."""

    items: List[QuotationRevisionItem]
    total: int


class QuotationListResponse(BaseModel):
    """Paginated list response for quotations."""

    items: List[QuotationResponse]
    total: int
    page: int
    limit: int
    pages: int


class QuotationHistoryItemResponse(BaseModel):
    """Schema for listing items in quotation history view."""

    id: UUID
    quotation_number: str
    revision_number: int = 1
    parent_quotation_id: Optional[UUID] = None
    estimate_id: UUID
    customer_id: UUID
    customer_name: Optional[str] = None
    building_name: Optional[str] = None
    status: QuotationStatus
    subtotal: decimal.Decimal
    discount_amount: decimal.Decimal
    tax_amount: decimal.Decimal
    final_total: decimal.Decimal
    issue_date: date
    valid_until: Optional[date] = None
    issued_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QuotationHistoryListResponse(BaseModel):
    """Paginated list response for quotation history."""

    items: List[QuotationHistoryItemResponse]
    page: int
    page_size: int
    total: int
    pages: int


class QuotationHistoryEventResponse(BaseModel):
    """Schema representing an event entry in a quotation's status timeline."""

    id: UUID
    event: str
    from_status: Optional[str] = None
    to_status: str
    changed_at: datetime
    changed_by: Optional[UUID] = None
    reason: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class QuotationHistoryDetailResponse(BaseModel):
    """Schema for detailed history timeline of a specific quotation."""

    quotation_id: UUID
    quotation_number: str
    revision_number: int
    parent_quotation_id: Optional[UUID] = None
    status: QuotationStatus
    customer_name: Optional[str] = None
    building_name: Optional[str] = None
    final_total: decimal.Decimal
    created_at: datetime
    events: List[QuotationHistoryEventResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
