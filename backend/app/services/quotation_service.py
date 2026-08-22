import decimal
from datetime import date
from math import ceil
from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    DuplicateQuotationException,
    EstimateNotFoundException,
    EstimateValidationException,
    QuotationNotFoundException,
)
from app.models.building import Building
from app.models.customer import Customer
from app.models.estimate import EstimateStatus
from app.models.quotation import Quotation, QuotationStatus
from app.models.quotation_item import QuotationItem
from app.repositories.estimate_repository import (
    EstimateRepository,
    estimate_repository,
)
from app.repositories.quotation_repository import (
    QuotationRepository,
    quotation_repository,
)
from app.schemas.quotation import (
    CustomerSnapshotResponse,
    QuotationCreate,
    QuotationListResponse,
    QuotationResponse,
    QuotationRevise,
    QuotationRevisionItem,
    QuotationRevisionListResponse,
)
from app.schemas.quotation_item import QuotationItemResponse
from app.services.quotation_number_service import (
    QuotationNumberService,
    quotation_number_service,
)
from app.services.quotation_pdf_service import (
    QuotationPDFService,
    quotation_pdf_service,
)


class QuotationService:
    """Service orchestrating quotation creation, revisions from finalized estimate snapshots, quotation retrieval, and PDF generation."""

    def __init__(
        self,
        quotation_repo: QuotationRepository = quotation_repository,
        estimate_repo: EstimateRepository = estimate_repository,
        number_service: QuotationNumberService = quotation_number_service,
        pdf_service: QuotationPDFService = quotation_pdf_service,
    ):
        self.quotation_repo = quotation_repo
        self.estimate_repo = estimate_repo
        self.number_service = number_service
        self.pdf_service = pdf_service

    async def create_quotation(
        self, db: AsyncSession, user_id: UUID, payload: QuotationCreate
    ) -> QuotationResponse:
        """Create a formal quotation snapshot from a finalized estimate."""
        estimate = await self.estimate_repo.get_by_id(db, payload.estimate_id, user_id)
        if not estimate:
            raise EstimateNotFoundException("Estimate not found or access denied")

        if estimate.status != EstimateStatus.FINALIZED:
            raise EstimateValidationException(
                "Quotation can only be created from a FINALIZED estimate"
            )

        if not estimate.items or estimate.total <= decimal.Decimal("0.00"):
            raise EstimateValidationException(
                "Finalized estimate must have valid calculation items"
            )

        existing = await self.quotation_repo.get_by_estimate_id(db, payload.estimate_id)
        if existing:
            raise DuplicateQuotationException(
                "Quotation already exists for this estimate"
            )

        today = date.today()
        if payload.valid_until and payload.valid_until < today:
            raise EstimateValidationException(
                "valid_until date must be on or after issue date"
            )

        quotation_num = await self.number_service.generate_quotation_number(db)

        # Explicitly query customer and building for async greenlet safety
        cust_res = await db.execute(
            select(Customer).where(Customer.id == estimate.customer_id)
        )
        customer = cust_res.scalar_one_or_none()

        bld_res = await db.execute(
            select(Building).where(Building.id == estimate.building_id)
        )
        building = bld_res.scalar_one_or_none()

        cust_name = customer.name if customer else None
        cust_email = customer.email if customer else None
        cust_phone = customer.phone if customer else None
        cust_address = customer.address if customer else None

        bld_name = building.name if building else None

        discount_pct = 0.0
        if estimate.subtotal > 0 and estimate.discount > 0:
            discount_pct = float(round((estimate.discount / estimate.subtotal) * 100, 2))

        taxable = estimate.subtotal - estimate.discount
        tax_pct = 0.0
        if taxable > 0 and estimate.tax > 0:
            tax_pct = float(round((estimate.tax / taxable) * 100, 2))

        quotation = Quotation(
            quotation_number=quotation_num,
            estimate_id=estimate.id,
            customer_id=estimate.customer_id,
            parent_quotation_id=None,
            revision_number=1,
            status=QuotationStatus.DRAFT,
            issue_date=today,
            valid_until=payload.valid_until,
            subtotal=estimate.subtotal,
            discount_percentage=discount_pct,
            discount_amount=estimate.discount,
            tax_percentage=tax_pct,
            tax_amount=estimate.tax,
            final_total=estimate.total,
            customer_name_snapshot=cust_name,
            customer_email_snapshot=cust_email,
            customer_phone_snapshot=cust_phone,
            customer_address_snapshot=cust_address,
            building_name_snapshot=bld_name,
            notes=payload.notes,
        )

        for est_item in estimate.items:
            q_item = QuotationItem(
                item_type=est_item.item_type,
                source_id=est_item.source_id,
                description=est_item.description,
                quantity=est_item.quantity,
                unit=est_item.unit,
                unit_price=est_item.unit_price,
                total_price=est_item.total_price,
            )
            quotation.items.append(q_item)

        await self.quotation_repo.create(db, quotation)
        reloaded = await self.quotation_repo.get_by_id(db, quotation.id, user_id)
        return self._build_response(reloaded)

    async def revise_quotation(
        self,
        db: AsyncSession,
        user_id: UUID,
        quotation_id: UUID,
        payload: QuotationRevise,
    ) -> QuotationResponse:
        """Create a new quotation revision based on a new finalized estimate."""
        parent_q = await self.quotation_repo.get_by_id(db, quotation_id, user_id)
        if not parent_q:
            raise QuotationNotFoundException("Parent quotation not found or access denied")

        if payload.estimate_id == parent_q.estimate_id:
            raise EstimateValidationException(
                "Revision must be based on a different finalized estimate"
            )

        new_est = await self.estimate_repo.get_by_id(db, payload.estimate_id, user_id)
        if not new_est:
            raise EstimateNotFoundException("New estimate not found or access denied")

        if new_est.status != EstimateStatus.FINALIZED:
            raise EstimateValidationException(
                "Quotation revision can only be created from a FINALIZED estimate"
            )

        if not new_est.items or new_est.total <= decimal.Decimal("0.00"):
            raise EstimateValidationException(
                "Finalized estimate must have valid calculation items"
            )

        existing = await self.quotation_repo.get_by_estimate_id(db, payload.estimate_id)
        if existing:
            raise DuplicateQuotationException(
                "Quotation already exists for this estimate"
            )

        today = date.today()
        valid_until = payload.valid_until or parent_q.valid_until
        if valid_until and valid_until < today:
            raise EstimateValidationException(
                "valid_until date must be on or after issue date"
            )

        quotation_num = await self.number_service.generate_quotation_number(db)
        next_revision = parent_q.revision_number + 1

        cust_res = await db.execute(
            select(Customer).where(Customer.id == new_est.customer_id)
        )
        customer = cust_res.scalar_one_or_none()

        bld_res = await db.execute(
            select(Building).where(Building.id == new_est.building_id)
        )
        building = bld_res.scalar_one_or_none()

        cust_name = customer.name if customer else None
        cust_email = customer.email if customer else None
        cust_phone = customer.phone if customer else None
        cust_address = customer.address if customer else None
        bld_name = building.name if building else None

        discount_pct = 0.0
        if new_est.subtotal > 0 and new_est.discount > 0:
            discount_pct = float(round((new_est.discount / new_est.subtotal) * 100, 2))

        taxable = new_est.subtotal - new_est.discount
        tax_pct = 0.0
        if taxable > 0 and new_est.tax > 0:
            tax_pct = float(round((new_est.tax / taxable) * 100, 2))

        notes = payload.notes if payload.notes is not None else parent_q.notes

        revised_q = Quotation(
            quotation_number=quotation_num,
            estimate_id=new_est.id,
            customer_id=new_est.customer_id,
            parent_quotation_id=parent_q.id,
            revision_number=next_revision,
            status=QuotationStatus.DRAFT,
            issue_date=today,
            valid_until=valid_until,
            subtotal=new_est.subtotal,
            discount_percentage=discount_pct,
            discount_amount=new_est.discount,
            tax_percentage=tax_pct,
            tax_amount=new_est.tax,
            final_total=new_est.total,
            customer_name_snapshot=cust_name,
            customer_email_snapshot=cust_email,
            customer_phone_snapshot=cust_phone,
            customer_address_snapshot=cust_address,
            building_name_snapshot=bld_name,
            notes=notes,
        )

        for est_item in new_est.items:
            q_item = QuotationItem(
                item_type=est_item.item_type,
                source_id=est_item.source_id,
                description=est_item.description,
                quantity=est_item.quantity,
                unit=est_item.unit,
                unit_price=est_item.unit_price,
                total_price=est_item.total_price,
            )
            revised_q.items.append(q_item)

        await self.quotation_repo.create(db, revised_q)
        reloaded = await self.quotation_repo.get_by_id(db, revised_q.id, user_id)
        return self._build_response(reloaded)

    async def get_quotation_revisions(
        self, db: AsyncSession, user_id: UUID, quotation_id: UUID
    ) -> QuotationRevisionListResponse:
        """Retrieve revision history chain for a quotation."""
        target_q = await self.quotation_repo.get_by_id(db, quotation_id, user_id)
        if not target_q:
            raise QuotationNotFoundException("Quotation not found or access denied")

        curr = target_q
        while curr.parent_quotation_id:
            parent = await self.quotation_repo.get_by_id(db, curr.parent_quotation_id, user_id)
            if not parent:
                break
            curr = parent

        chain_quotations = [curr]
        visited_ids = {curr.id}

        queue = [curr.id]
        while queue:
            parent_id = queue.pop(0)
            stmt = select(Quotation).where(
                Quotation.parent_quotation_id == parent_id,
                Quotation.customer_id.in_(
                    select(Customer.id).where(Customer.user_id == user_id)
                ),
            ).order_by(Quotation.revision_number.asc())
            res = await db.execute(stmt)
            children = res.scalars().all()
            for child in children:
                if child.id not in visited_ids:
                    visited_ids.add(child.id)
                    chain_quotations.append(child)
                    queue.append(child.id)

        chain_quotations.sort(key=lambda q: q.revision_number)
        revision_items = [
            QuotationRevisionItem.model_validate(q) for q in chain_quotations
        ]
        return QuotationRevisionListResponse(items=revision_items, total=len(revision_items))

    async def get_quotation(
        self, db: AsyncSession, user_id: UUID, quotation_id: UUID
    ) -> QuotationResponse:
        """Retrieve details of a specific quotation by ID."""
        quotation = await self.quotation_repo.get_by_id(db, quotation_id, user_id)
        if not quotation:
            raise QuotationNotFoundException("Quotation not found or access denied")
        return self._build_response(quotation)

    async def get_quotation_by_number(
        self, db: AsyncSession, user_id: UUID, quotation_number: str
    ) -> QuotationResponse:
        """Retrieve details of a specific quotation by quotation_number."""
        quotation = await self.quotation_repo.get_by_number(db, quotation_number, user_id)
        if not quotation:
            raise QuotationNotFoundException("Quotation not found or access denied")
        return self._build_response(quotation)

    async def list_quotations(
        self, db: AsyncSession, user_id: UUID, page: int = 1, limit: int = 20
    ) -> QuotationListResponse:
        """List quotations owned by user with pagination."""
        quotations, total = await self.quotation_repo.list_by_user_id(db, user_id, page, limit)
        items = [self._build_response(q) for q in quotations]
        pages = ceil(total / limit) if total > 0 else 0
        return QuotationListResponse(items=items, total=total, page=page, limit=limit, pages=pages)

    async def generate_quotation_pdf(
        self, db: AsyncSession, user_id: UUID, quotation_id: UUID
    ) -> Tuple[bytes, str]:
        """Generate PDF bytes for a quotation owned by user. Returns (pdf_bytes, filename)."""
        quotation = await self.quotation_repo.get_by_id(db, quotation_id, user_id)
        if not quotation:
            raise QuotationNotFoundException("Quotation not found or access denied")

        pdf_bytes = self.pdf_service.generate_quotation_pdf(quotation)
        filename = f"quotation_{quotation.quotation_number}.pdf"
        return pdf_bytes, filename

    @staticmethod
    def _build_response(quotation: Quotation) -> QuotationResponse:
        cust_snapshot = CustomerSnapshotResponse(
            name=quotation.customer_name_snapshot,
            email=quotation.customer_email_snapshot,
            phone=quotation.customer_phone_snapshot,
            address=quotation.customer_address_snapshot,
        )

        return QuotationResponse(
            id=quotation.id,
            quotation_number=quotation.quotation_number,
            estimate_id=quotation.estimate_id,
            customer_id=quotation.customer_id,
            parent_quotation_id=quotation.parent_quotation_id,
            revision_number=quotation.revision_number,
            status=quotation.status,
            issue_date=quotation.issue_date,
            valid_until=quotation.valid_until,
            issued_at=quotation.issued_at,
            accepted_at=quotation.accepted_at,
            rejected_at=quotation.rejected_at,
            cancelled_at=quotation.cancelled_at,
            expired_at=quotation.expired_at,
            subtotal=quotation.subtotal,
            discount_percentage=quotation.discount_percentage,
            discount_amount=quotation.discount_amount,
            tax_percentage=quotation.tax_percentage,
            tax_amount=quotation.tax_amount,
            final_total=quotation.final_total,
            customer=cust_snapshot,
            building_name=quotation.building_name_snapshot,
            notes=quotation.notes,
            items=[QuotationItemResponse.model_validate(i) for i in quotation.items],
            created_at=quotation.created_at,
            updated_at=quotation.updated_at,
        )


quotation_service = QuotationService()
