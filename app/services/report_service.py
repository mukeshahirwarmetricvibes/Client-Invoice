"""Report service - Export invoices to Excel, CSV, and PDF."""
import io
import csv
from datetime import date
from typing import Optional, List
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from app.models.invoice import Invoice


def get_filtered_invoices(db: Session, status_filter: Optional[str] = None,
                          date_from: Optional[str] = None, date_to: Optional[str] = None,
                          company: Optional[str] = None) -> List[Invoice]:
    query = db.query(Invoice)
    if status_filter:
        query = query.filter(Invoice.status == status_filter)
    if date_from:
        query = query.filter(Invoice.invoice_date >= date_from)
    if date_to:
        query = query.filter(Invoice.invoice_date <= date_to)
    if company:
        query = query.filter(Invoice.company_name.ilike(f"%{company}%"))
    return query.order_by(Invoice.submitted_at.desc()).all()


def export_excel(db: Session, **filters) -> io.BytesIO:
    invoices = get_filtered_invoices(db, **filters)
    wb = Workbook()
    ws = wb.active
    ws.title = "Invoices"

    # Header styling
    header_fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    headers = ["Reference ID", "Company", "Invoice #", "Invoice Date", "Due Date",
               "Currency", "Subtotal", "GST", "Discount", "Total", "Status", "Submitted"]

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for row, inv in enumerate(invoices, 2):
        ws.cell(row=row, column=1, value=inv.reference_id)
        ws.cell(row=row, column=2, value=inv.company_name)
        ws.cell(row=row, column=3, value=inv.invoice_number)
        ws.cell(row=row, column=4, value=str(inv.invoice_date) if inv.invoice_date else "")
        ws.cell(row=row, column=5, value=str(inv.due_date) if inv.due_date else "")
        ws.cell(row=row, column=6, value=inv.currency)
        ws.cell(row=row, column=7, value=float(inv.subtotal))
        ws.cell(row=row, column=8, value=float(inv.gst_amount))
        ws.cell(row=row, column=9, value=float(inv.discount))
        ws.cell(row=row, column=10, value=float(inv.total_amount))
        ws.cell(row=row, column=11, value=inv.status)
        ws.cell(row=row, column=12, value=str(inv.submitted_at) if inv.submitted_at else "")

    # Auto-width
    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 30)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def export_csv(db: Session, **filters) -> io.StringIO:
    invoices = get_filtered_invoices(db, **filters)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Reference ID", "Company", "Invoice #", "Invoice Date", "Due Date",
                     "Currency", "Subtotal", "GST", "Discount", "Total", "Status", "Submitted"])
    for inv in invoices:
        writer.writerow([inv.reference_id, inv.company_name, inv.invoice_number,
                         str(inv.invoice_date), str(inv.due_date or ""), inv.currency,
                         float(inv.subtotal), float(inv.gst_amount), float(inv.discount),
                         float(inv.total_amount), inv.status, str(inv.submitted_at or "")])
    output.seek(0)
    return output


def export_pdf(db: Session, **filters) -> io.BytesIO:
    invoices = get_filtered_invoices(db, **filters)
    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("Invoice Report", styles["Title"]))
    elements.append(Spacer(1, 20))

    data = [["Ref ID", "Company", "Invoice #", "Date", "Total", "Status"]]
    for inv in invoices:
        data.append([inv.reference_id, inv.company_name[:25], inv.invoice_number,
                     str(inv.invoice_date), f"{inv.currency} {float(inv.total_amount):,.2f}", inv.status])

    if len(data) > 1:
        table = Table(data, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4F46E5")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 10),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ]))
        elements.append(table)
    else:
        elements.append(Paragraph("No invoices found.", styles["Normal"]))

    doc.build(elements)
    output.seek(0)
    return output
