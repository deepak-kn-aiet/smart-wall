import datetime
import decimal
from math import ceil
from typing import List, Optional
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    EstimateValidationException,
    QuotationNotFoundException,
)
from app.models.customer import Customer
from app.models.quotation import Quotation, QuotationStatus
from app.models.quotation_status_history import QuotationStatusHistory
from app.repositories.quotation_repository import (
    QuotationRepository,
    quotation_repository,
)
from app.schemas.quotation import (
    QuotationHistoryDetailResponse,
    QuotationHistoryEventResponse,
    QuotationHistoryItemResponse,
    QuotationHistoryListResponse,
)


class QuotationHistoryService:
    """Service providing read-only quotation history listing, filtering, search, sorting, and status timeline detailing."""

    def __init__(self, quotation_repo: QuotationRepository = quotation_repository):
        self.quotation_repo = quotation_repo

    async def list_quotation_history(
        self,
        db: AsyncSession,
        user_id: UUID,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        status: Optional[QuotationStatus] = None,
        customer_id: Optional[UUID] = None,
        created_from: Optional[datetime.date] = None,
        created_to: Optional[datetime.date] = None,
        min_amount: Optional[decimal.Decimal] = None,
        max_amount: Optional[decimal.Decimal] = None,
        latest_only: bool = False,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> QuotationHistoryListResponse:
        """Retrieve paginated quotation history for authenticated user with search and filtering."""
        if page < 1:
            page = 1

        if page_size < 1:
            page_size = 20
        elif page_size > 100:
            page_size = 100

        if created_from and created_to and created_from > created_to:
            raise EstimateValidationException("created_from cannot be after created_to")

        # Base query joining Customer to enforce ownership
        user_customer_subquery = select(Customer.id).where(Customer.user_id == user_id)

        # Check if customer_id filter belongs to user
        if customer_id:
            cust_check = await db.execute(
                select(Customer).where(Customer.id == customer_id, Customer.user_id == user_id)
            )
            if not cust_check.scalar_one_or_none():
                return QuotationHistoryListResponse(
                    items=[], page=page, page_size=page_size, total=0, pages=0
                )

        stmt = select(Quotation).where(Quotation.customer_id.in_(user_customer_subquery))

        if customer_id:
            stmt = stmt.where(Quotation.customer_id == customer_id)

        if status:
            stmt = stmt.where(Quotation.status == status)

        if search:
            search_term = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    Quotation.quotation_number.ilike(search_term),
                    Quotation.customer_name_snapshot.ilike(search_term),
                    Quotation.building_name_snapshot.ilike(search_term),
                )
            )

        if created_from:
            dt_from = datetime.datetime.combine(created_from, datetime.time.min)
            stmt = stmt.where(Quotation.created_at >= dt_from)

        if created_to:
            dt_to = datetime.datetime.combine(created_to, datetime.time.max)
            stmt = stmt.where(Quotation.created_at <= dt_to)

        if min_amount is not None:
            stmt = stmt.where(Quotation.final_total >= min_amount)

        if max_amount is not None:
            stmt = stmt.where(Quotation.final_total <= max_amount)

        if latest_only:
            # Only return quotations that are not parents to any other quotation
            child_subquery = select(Quotation.parent_quotation_id).where(
                Quotation.parent_quotation_id.is_not(None)
            )
            stmt = stmt.where(Quotation.id.not_in(child_subquery))

        # Sorting whitelist
        sort_attr_map = {
            "created_at": Quotation.created_at,
            "updated_at": Quotation.updated_at,
            "final_total": Quotation.final_total,
            "quotation_number": Quotation.quotation_number,
            "status": Quotation.status,
            "revision_number": Quotation.revision_number,
        }

        sort_col = sort_attr_map.get(sort_by.lower(), Quotation.created_at)
        if sort_order.lower() == "asc":
            stmt = stmt.order_by(sort_col.asc())
        else:
            stmt = stmt.order_by(sort_col.desc())

        # Count total
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_res = await db.execute(count_stmt)
        total = total_res.scalar_one() or 0

        # Offset & Limit pagination
        offset = (page - 1) * page_size
        paginated_stmt = stmt.offset(offset).limit(page_size)
        res = await db.execute(paginated_stmt)
        quotations = res.scalars().all()

        items = [
            QuotationHistoryItemResponse(
                id=q.id,
                quotation_number=q.quotation_number,
                revision_number=q.revision_number,
                parent_quotation_id=q.parent_quotation_id,
                estimate_id=q.estimate_id,
                customer_id=q.customer_id,
                customer_name=q.customer_name_snapshot,
                building_name=q.building_name_snapshot,
                status=q.status,
                subtotal=q.subtotal,
                discount_amount=q.discount_amount,
                tax_amount=q.tax_amount,
                final_total=q.final_total,
                issue_date=q.issue_date,
                valid_until=q.valid_until,
                issued_at=q.issued_at,
                created_at=q.created_at,
                updated_at=q.updated_at,
            )
            for q in quotations
        ]

        pages = ceil(total / page_size) if total > 0 else 0
        return QuotationHistoryListResponse(
            items=items, page=page, page_size=page_size, total=total, pages=pages
        )

    async def get_quotation_history_detail(
        self, db: AsyncSession, user_id: UUID, quotation_id: UUID
    ) -> QuotationHistoryDetailResponse:
        """Retrieve detailed timeline of status history events for a specific quotation."""
        user_customer_subquery = select(Customer.id).where(Customer.user_id == user_id)
        stmt = select(Quotation).where(
            Quotation.id == quotation_id,
            Quotation.customer_id.in_(user_customer_subquery),
        )
        res = await db.execute(stmt)
        quotation = res.scalar_one_or_none()

        if not quotation:
            raise QuotationNotFoundException("Quotation not found or access denied")

        # Query status history events in chronological order
        hist_stmt = (
            select(QuotationStatusHistory)
            .where(QuotationStatusHistory.quotation_id == quotation_id)
            .order_by(QuotationStatusHistory.changed_at.asc())
        )
        hist_res = await db.execute(hist_stmt)
        history_records = hist_res.scalars().all()

        events = []
        if not history_records:
            # Fallback for initial state
            events.append(
                QuotationHistoryEventResponse(
                    id=quotation.id,
                    event="CREATED",
                    from_status=None,
                    to_status=QuotationStatus.DRAFT.value,
                    changed_at=quotation.created_at,
                    changed_by=None,
                    reason=None,
                )
            )
        else:
            for rec in history_records:
                event_type = rec.to_status
                events.append(
                    QuotationHistoryEventResponse(
                        id=rec.id,
                        event=event_type,
                        from_status=rec.from_status,
                        to_status=rec.to_status,
                        changed_at=rec.changed_at,
                        changed_by=rec.changed_by,
                        reason=rec.reason,
                    )
                )

        return QuotationHistoryDetailResponse(
            quotation_id=quotation.id,
            quotation_number=quotation.quotation_number,
            revision_number=quotation.revision_number,
            parent_quotation_id=quotation.parent_quotation_id,
            status=quotation.status,
            customer_name=quotation.customer_name_snapshot,
            building_name=quotation.building_name_snapshot,
            final_total=quotation.final_total,
            created_at=quotation.created_at,
            events=events,
        )


quotation_history_service = QuotationHistoryService()
