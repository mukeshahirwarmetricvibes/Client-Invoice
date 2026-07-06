"""Report API routes - Export invoices in various formats."""
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.services.auth_service import get_current_user
from app.services.report_service import export_excel, export_csv, export_pdf
from app.models.user import User

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/export")
def export_report(
    format: str = Query("excel", enum=["excel", "csv", "pdf"]),
    status_filter: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    company: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export invoices in Excel, CSV, or PDF format."""
    filters = {"status_filter": status_filter, "date_from": date_from,
               "date_to": date_to, "company": company}

    if format == "excel":
        output = export_excel(db, **filters)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=invoices_report.xlsx"},
        )
    elif format == "csv":
        output = export_csv(db, **filters)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=invoices_report.csv"},
        )
    elif format == "pdf":
        output = export_pdf(db, **filters)
        return StreamingResponse(
            output,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=invoices_report.pdf"},
        )
