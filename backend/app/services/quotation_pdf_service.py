import io
import os
from typing import List, Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    HRFlowable,
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.core.config import settings
from app.models.quotation import Quotation


class NumberedCanvas(canvas.Canvas):
    """Custom canvas that calculates total pages dynamically and renders running headers/footers."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            super().showPage()
        super().save()

    def draw_page_number(self, page_count: int):
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#666666"))

        # Footer divider line
        self.setStrokeColor(colors.HexColor("#E0E0E0"))
        self.setLineWidth(0.5)
        self.line(36, 40, A4[0] - 36, 40)

        # Footer text
        footer_text = f"{settings.APP_NAME} | Page {self._pageNumber} of {page_count}"
        self.drawString(36, 25, footer_text)

        # Right aligned company tagline/website
        self.drawRightString(A4[0] - 36, 25, settings.COMPANY_WEBSITE)
        self.restoreState()


class QuotationPDFService:
    """Service rendering formal quotation snapshots into professional A4 PDFs."""

    def generate_quotation_pdf(self, quotation: Quotation) -> bytes:
        """Generate PDF bytes for a given quotation snapshot without side effects."""
        buffer = io.BytesIO()

        # Set up document with 0.5 inch (36pt) margins
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=36,
            rightMargin=36,
            topMargin=36,
            bottomMargin=54,
        )

        styles = getSampleStyleSheet()

        # Custom typography styles
        title_style = ParagraphStyle(
            "DocTitle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=20,
            leading=24,
            textColor=colors.HexColor("#1E293B"),
        )

        subtitle_style = ParagraphStyle(
            "DocSubtitle",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#64748B"),
        )

        section_heading_style = ParagraphStyle(
            "SectionHeading",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=15,
            textColor=colors.HexColor("#0F172A"),
        )

        body_style = ParagraphStyle(
            "BodyTextCustom",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#334155"),
        )

        body_bold = ParagraphStyle(
            "BodyBoldCustom",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#0F172A"),
        )

        table_header_style = ParagraphStyle(
            "TableHeader",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=12,
            textColor=colors.white,
        )

        table_body_style = ParagraphStyle(
            "TableBody",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=12,
            textColor=colors.HexColor("#1E293B"),
        )

        story = []

        # ---------------------------------------------------------
        # 1. HEADER & COMPANY INFORMATION
        # ---------------------------------------------------------
        company_info_p = Paragraph(
            f"<b>{settings.COMPANY_NAME}</b><br/>"
            f"{settings.COMPANY_ADDRESS}<br/>"
            f"Phone: {settings.COMPANY_PHONE} | Email: {settings.COMPANY_EMAIL}<br/>"
            f"Web: {settings.COMPANY_WEBSITE}",
            body_style,
        )

        # Optional logo rendering
        header_logo_cell = Paragraph("<b>SMART PAINTER</b>", title_style)
        if settings.COMPANY_LOGO_PATH and os.path.exists(settings.COMPANY_LOGO_PATH):
            try:
                header_logo_cell = Image(settings.COMPANY_LOGO_PATH, width=1.5 * inch, height=0.6 * inch)
            except Exception:
                pass

        header_table = Table(
            [[header_logo_cell, company_info_p]],
            colWidths=[200, A4[0] - 36 * 2 - 200],
        )
        header_table.setStyle(
            TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ])
        )
        story.append(header_table)
        story.append(Spacer(1, 10))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceBefore=2, spaceAfter=10))

        # ---------------------------------------------------------
        # 2. QUOTATION TITLE & METADATA
        # ---------------------------------------------------------
        valid_until_str = quotation.valid_until.strftime("%d-%b-%Y") if quotation.valid_until else "N/A"
        issue_date_str = quotation.issue_date.strftime("%d-%b-%Y")

        meta_p1 = Paragraph(
            f"<b>Quotation No:</b> {quotation.quotation_number}<br/>"
            f"<b>Revision:</b> {quotation.revision_number}<br/>"
            f"<b>Status:</b> {quotation.status.value}",
            body_style,
        )
        meta_p2 = Paragraph(
            f"<b>Issue Date:</b> {issue_date_str}<br/>"
            f"<b>Valid Until:</b> {valid_until_str}",
            body_style,
        )

        doc_title_p = Paragraph("PAINTING ESTIMATE QUOTATION", title_style)

        meta_table = Table(
            [[doc_title_p, meta_p1, meta_p2]],
            colWidths=[240, 140, 142],
        )
        meta_table.setStyle(
            TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ])
        )
        story.append(meta_table)
        story.append(Spacer(1, 12))

        # ---------------------------------------------------------
        # 3. CUSTOMER & BUILDING DETAILS
        # ---------------------------------------------------------
        cust_name = quotation.customer_name_snapshot or "N/A"
        cust_email = quotation.customer_email_snapshot or "N/A"
        cust_phone = quotation.customer_phone_snapshot or "N/A"
        cust_addr = quotation.customer_address_snapshot or "N/A"
        bld_name = quotation.building_name_snapshot or "N/A"

        cust_p = Paragraph(
            f"<b>CUSTOMER DETAILS</b><br/>"
            f"<b>Name:</b> {cust_name}<br/>"
            f"<b>Phone:</b> {cust_phone}<br/>"
            f"<b>Email:</b> {cust_email}<br/>"
            f"<b>Address:</b> {cust_addr}",
            body_style,
        )

        bld_p = Paragraph(
            f"<b>PROJECT / BUILDING DETAILS</b><br/>"
            f"<b>Building:</b> {bld_name}<br/>",
            body_style,
        )

        cust_bld_table = Table(
            [[cust_p, bld_p]],
            colWidths=[260, 262],
        )
        cust_bld_table.setStyle(
            TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F1F5F9")),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ])
        )
        story.append(cust_bld_table)
        story.append(Spacer(1, 14))

        # ---------------------------------------------------------
        # 4. ITEM SUMMARY BY CATEGORY (PAINT, MATERIAL, LABOUR)
        # ---------------------------------------------------------
        items_by_type = {"PAINT": [], "MATERIAL": [], "LABOUR": []}
        for item in quotation.items:
            t = item.item_type.value if hasattr(item.item_type, "value") else str(item.item_type)
            if t not in items_by_type:
                items_by_type[t] = []
            items_by_type[t].append(item)

        col_widths = [70, 212, 60, 50, 65, 65]  # Total = 522

        for category_name in ["PAINT", "MATERIAL", "LABOUR"]:
            cat_items = items_by_type.get(category_name, [])
            if not cat_items:
                continue

            story.append(Paragraph(f"{category_name} SPECIFICATION & SCOPE", section_heading_style))
            story.append(Spacer(1, 4))

            table_data = [
                [
                    Paragraph("Type", table_header_style),
                    Paragraph("Description", table_header_style),
                    Paragraph("Qty", table_header_style),
                    Paragraph("Unit", table_header_style),
                    Paragraph("Rate (Rs.)", table_header_style),
                    Paragraph("Amount (Rs.)", table_header_style),
                ]
            ]

            for itm in cat_items:
                itype = itm.item_type.value if hasattr(itm.item_type, "value") else str(itm.item_type)
                table_data.append([
                    Paragraph(itype, table_body_style),
                    Paragraph(itm.description, table_body_style),
                    Paragraph(f"{itm.quantity:,.2f}", table_body_style),
                    Paragraph(itm.unit, table_body_style),
                    Paragraph(f"{itm.unit_price:,.2f}", table_body_style),
                    Paragraph(f"{itm.total_price:,.2f}", table_body_style),
                ])

            item_table = Table(table_data, colWidths=col_widths, repeatRows=1)
            item_table.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                    ("PADDING", (0, 0), (-1, -1), 5),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ])
            )
            story.append(item_table)
            story.append(Spacer(1, 10))

        # ---------------------------------------------------------
        # 5. FINANCIAL SUMMARY
        # ---------------------------------------------------------
        subtotal_val = quotation.subtotal
        disc_amount_val = quotation.discount_amount
        disc_pct_val = quotation.discount_percentage
        taxable_val = subtotal_val - disc_amount_val
        tax_amount_val = quotation.tax_amount
        tax_pct_val = quotation.tax_percentage
        grand_total_val = quotation.final_total

        fin_rows = [
            [Paragraph("<b>Subtotal:</b>", body_style), Paragraph(f"Rs. {subtotal_val:,.2f}", body_style)]
        ]

        if disc_amount_val > 0:
            fin_rows.append([
                Paragraph(f"<b>Discount ({disc_pct_val:.2f}%):</b>", body_style),
                Paragraph(f"- Rs. {disc_amount_val:,.2f}", body_style),
            ])
            fin_rows.append([
                Paragraph("<b>Taxable Amount:</b>", body_style),
                Paragraph(f"Rs. {taxable_val:,.2f}", body_style),
            ])

        fin_rows.append([
            Paragraph(f"<b>GST / Tax ({tax_pct_val:.2f}%):</b>", body_style),
            Paragraph(f"Rs. {tax_amount_val:,.2f}", body_style),
        ])

        fin_rows.append([
            Paragraph("<b>GRAND TOTAL:</b>", body_bold),
            Paragraph(f"<b>Rs. {grand_total_val:,.2f}</b>", body_bold),
        ])

        summary_table = Table(fin_rows, colWidths=[140, 110])
        summary_table.setStyle(
            TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 4),
                ("LINEABOVE", (0, -1), (1, -1), 1, colors.HexColor("#0F172A")),
                ("BACKGROUND", (0, -1), (1, -1), colors.HexColor("#F1F5F9")),
            ])
        )

        fin_container = Table(
            [[Paragraph("", body_style), summary_table]],
            colWidths=[272, 250],
        )
        fin_container.setStyle(
            TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ])
        )
        story.append(KeepTogether([fin_container]))
        story.append(Spacer(1, 12))

        # ---------------------------------------------------------
        # 6. TERMS & CONDITIONS AND NOTES
        # ---------------------------------------------------------
        terms_text = (
            "<b>TERMS & CONDITIONS:</b><br/>"
            "1. This quotation is valid until the specified 'Valid Until' date.<br/>"
            "2. Quantities and pricing are derived from the approved estimate snapshot.<br/>"
            "3. Any extra work or structural modifications beyond scope will be billed additionally.<br/>"
            "4. Work execution will commence upon quotation approval."
        )

        terms_p = Paragraph(terms_text, body_style)
        terms_box = Table([[terms_p]], colWidths=[522])
        terms_box.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ])
        )
        story.append(KeepTogether([terms_box]))

        if quotation.notes:
            story.append(Spacer(1, 8))
            notes_p = Paragraph(f"<b>NOTES:</b><br/>{quotation.notes}", body_style)
            notes_box = Table([[notes_p]], colWidths=[522])
            notes_box.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FEF3C7")),
                    ("PADDING", (0, 0), (-1, -1), 8),
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#F59E0B")),
                ])
            )
            story.append(KeepTogether([notes_box]))

        # Build PDF using custom NumberedCanvas
        doc.build(story, canvasmaker=NumberedCanvas)
        buffer.seek(0)
        return buffer.getvalue()


quotation_pdf_service = QuotationPDFService()
