import datetime
from datetime import date, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    EstimateValidationException,
    QuotationNotFoundException,
)
from app.models.quotation import Quotation, QuotationStatus
from app.models.quotation_status_history import QuotationStatusHistory
from app.repositories.quotation_repository import (
    QuotationRepository,
    quotation_repository,
)
from app.schemas.quotation import QuotationResponse
from app.services.quotation_service import quotation_service


class QuotationWorkflowService:
    """Service managing quotation lifecycle status transitions, timestamps, and status history."""

    def __init__(self, quotation_repo: QuotationRepository = quotation_repository):
        self.quotation_repo = quotation_repo

    async def issue_quotation(
        self, db: AsyncSession, user_id: UUID, quotation_id: UUID
    ) -> QuotationResponse:
        """Transition quotation from DRAFT to ISSUED."""
        quotation = await self.quotation_repo.get_by_id(db, quotation_id, user_id)
        if not quotation:
            raise QuotationNotFoundException("Quotation not found or access denied")

        if quotation.status != QuotationStatus.DRAFT:
            raise EstimateValidationException(
                f"Quotation cannot be issued from status '{quotation.status.value}'"
            )

        now = datetime.datetime.now(timezone.utc)
        from_status = quotation.status.value

        quotation.status = QuotationStatus.ISSUED
        quotation.issued_at = now

        history = QuotationStatusHistory(
            quotation_id=quotation.id,
            from_status=from_status,
            to_status=QuotationStatus.ISSUED.value,
            changed_at=now,
            changed_by=user_id,
        )
        db.add(history)
        await db.commit()

        reloaded = await self.quotation_repo.get_by_id(db, quotation.id, user_id)
        return quotation_service._build_response(reloaded)

    async def accept_quotation(
        self, db: AsyncSession, user_id: UUID, quotation_id: UUID
    ) -> QuotationResponse:
        """Transition quotation from ISSUED to ACCEPTED."""
        quotation = await self.quotation_repo.get_by_id(db, quotation_id, user_id)
        if not quotation:
            raise QuotationNotFoundException("Quotation not found or access denied")

        if quotation.status != QuotationStatus.ISSUED:
            raise EstimateValidationException(
                f"Quotation cannot be accepted from status '{quotation.status.value}'"
            )

        today = date.today()
        if quotation.valid_until and quotation.valid_until < today:
            raise EstimateValidationException(
                "Quotation has expired and cannot be accepted"
            )

        now = datetime.datetime.now(timezone.utc)
        from_status = quotation.status.value

        quotation.status = QuotationStatus.ACCEPTED
        quotation.accepted_at = now

        history = QuotationStatusHistory(
            quotation_id=quotation.id,
            from_status=from_status,
            to_status=QuotationStatus.ACCEPTED.value,
            changed_at=now,
            changed_by=user_id,
        )
        db.add(history)
        await db.commit()

        reloaded = await self.quotation_repo.get_by_id(db, quotation.id, user_id)
        return quotation_service._build_response(reloaded)

    async def reject_quotation(
        self,
        db: AsyncSession,
        user_id: UUID,
        quotation_id: UUID,
        reason: Optional[str] = None,
    ) -> QuotationResponse:
        """Transition quotation from ISSUED to REJECTED."""
        quotation = await self.quotation_repo.get_by_id(db, quotation_id, user_id)
        if not quotation:
            raise QuotationNotFoundException("Quotation not found or access denied")

        if quotation.status != QuotationStatus.ISSUED:
            raise EstimateValidationException(
                f"Quotation cannot be rejected from status '{quotation.status.value}'"
            )

        today = date.today()
        if quotation.valid_until and quotation.valid_until < today:
            raise EstimateValidationException(
                "Quotation has expired and cannot be rejected"
            )

        now = datetime.datetime.now(timezone.utc)
        from_status = quotation.status.value

        quotation.status = QuotationStatus.REJECTED
        quotation.rejected_at = now

        history = QuotationStatusHistory(
            quotation_id=quotation.id,
            from_status=from_status,
            to_status=QuotationStatus.REJECTED.value,
            changed_at=now,
            changed_by=user_id,
            reason=reason,
        )
        db.add(history)
        await db.commit()

        reloaded = await self.quotation_repo.get_by_id(db, quotation.id, user_id)
        return quotation_service._build_response(reloaded)

    async def cancel_quotation(
        self,
        db: AsyncSession,
        user_id: UUID,
        quotation_id: UUID,
        reason: Optional[str] = None,
    ) -> QuotationResponse:
        """Transition quotation from DRAFT or ISSUED to CANCELLED."""
        quotation = await self.quotation_repo.get_by_id(db, quotation_id, user_id)
        if not quotation:
            raise QuotationNotFoundException("Quotation not found or access denied")

        if quotation.status not in (QuotationStatus.DRAFT, QuotationStatus.ISSUED):
            raise EstimateValidationException(
                f"Quotation cannot be cancelled from status '{quotation.status.value}'"
            )

        now = datetime.datetime.now(timezone.utc)
        from_status = quotation.status.value

        quotation.status = QuotationStatus.CANCELLED
        quotation.cancelled_at = now

        history = QuotationStatusHistory(
            quotation_id=quotation.id,
            from_status=from_status,
            to_status=QuotationStatus.CANCELLED.value,
            changed_at=now,
            changed_by=user_id,
            reason=reason,
        )
        db.add(history)
        await db.commit()

        reloaded = await self.quotation_repo.get_by_id(db, quotation.id, user_id)
        return quotation_service._build_response(reloaded)

    async def expire_quotation(
        self, db: AsyncSession, user_id: UUID, quotation_id: UUID
    ) -> QuotationResponse:
        """Transition quotation from ISSUED to EXPIRED if valid_until has passed."""
        quotation = await self.quotation_repo.get_by_id(db, quotation_id, user_id)
        if not quotation:
            raise QuotationNotFoundException("Quotation not found or access denied")

        if quotation.status != QuotationStatus.ISSUED:
            raise EstimateValidationException(
                f"Quotation cannot be expired from status '{quotation.status.value}'"
            )

        today = date.today()
        if not quotation.valid_until or quotation.valid_until >= today:
            raise EstimateValidationException(
                "Quotation valid_until date has not passed yet"
            )

        now = datetime.datetime.now(timezone.utc)
        from_status = quotation.status.value

        quotation.status = QuotationStatus.EXPIRED
        quotation.expired_at = now

        history = QuotationStatusHistory(
            quotation_id=quotation.id,
            from_status=from_status,
            to_status=QuotationStatus.EXPIRED.value,
            changed_at=now,
            changed_by=user_id,
        )
        db.add(history)
        await db.commit()

        reloaded = await self.quotation_repo.get_by_id(db, quotation.id, user_id)
        return quotation_service._build_response(reloaded)


quotation_workflow_service = QuotationWorkflowService()
