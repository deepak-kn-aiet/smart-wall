import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.quotation import Quotation


class QuotationNumberService:
    """Utility service for generating unique human-readable quotation numbers (e.g. QT-2026-000001)."""

    async def generate_quotation_number(self, db: AsyncSession) -> str:
        """Generate a sequential, unique quotation number for the current year."""
        year = datetime.datetime.now(datetime.timezone.utc).year
        prefix = f"QT-{year}-"

        # Query highest sequence number for current year prefix
        stmt = (
            select(Quotation.quotation_number)
            .where(Quotation.quotation_number.like(f"{prefix}%"))
            .order_by(Quotation.quotation_number.desc())
            .limit(1)
        )
        result = await db.execute(stmt)
        latest_number = result.scalar_one_or_none()

        if latest_number:
            try:
                seq_str = latest_number.split("-")[-1]
                seq = int(seq_str) + 1
            except (ValueError, IndexError):
                seq = 1
        else:
            seq = 1

        while True:
            candidate = f"{prefix}{seq:06d}"
            # Double-check uniqueness
            chk_stmt = select(Quotation.id).where(Quotation.quotation_number == candidate)
            chk_res = await db.execute(chk_stmt)
            if not chk_res.scalar_one_or_none():
                return candidate
            seq += 1


quotation_number_service = QuotationNumberService()
