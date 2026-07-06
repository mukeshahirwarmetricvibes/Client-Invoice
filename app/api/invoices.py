"""Invoice API routes - List, detail, approve, reject, notes, delete."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.services.auth_service import get_current_user
from app.services.invoice_service import (
    get_invoices, get_invoice_detail, update_invoice_status,
    update_internal_notes, delete_invoice,
)
from app.models.user import User
from app.models.invoice_status_history import InvoiceStatusHistory
from app.schemas.invoice import (
    InvoiceListResponse, InvoiceListItem, InvoiceDetail,
    InvoiceActionRequest, InvoiceNotesUpdate, InvoiceStatusHistoryResponse,
)

router = APIRouter(prefix="/api/invoices", tags=["Invoices"])


@router.get("", response_model=InvoiceListResponse)
def list_invoices(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    status: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    amount_min: Optional[float] = None,
    amount_max: Optional[float] = None,
    sort_by: str = "submitted_at",
    sort_order: str = "desc",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List invoices with search, filter, and pagination."""
    invoices, total = get_invoices(
        db, page, page_size, search, status,
        date_from, date_to, amount_min, amount_max, sort_by, sort_order,
    )
    total_pages = (total + page_size - 1) // page_size
    return InvoiceListResponse(
        items=[InvoiceListItem.model_validate(inv) for inv in invoices],
        total=total, page=page, page_size=page_size, total_pages=total_pages,
    )


@router.get("/{invoice_id}", response_model=InvoiceDetail)
def get_invoice(invoice_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get full invoice details."""
    invoice = get_invoice_detail(db, invoice_id)
    detail = InvoiceDetail.model_validate(invoice)
    # Populate status history with user names
    detail.status_history = []
    for sh in invoice.status_history:
        item = InvoiceStatusHistoryResponse.model_validate(sh)
        if sh.user:
            item.changed_by_name = sh.user.full_name
        detail.status_history.append(item)
    return detail


@router.patch("/{invoice_id}/approve", response_model=InvoiceDetail)
def approve_invoice(invoice_id: int, data: InvoiceActionRequest = None,
                    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Approve an invoice."""
    notes = data.notes if data else None
    invoice = update_invoice_status(db, invoice_id, "approved", current_user, notes)
    return InvoiceDetail.model_validate(invoice)


@router.patch("/{invoice_id}/reject", response_model=InvoiceDetail)
def reject_invoice(invoice_id: int, data: InvoiceActionRequest = None,
                   db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Reject an invoice."""
    notes = data.notes if data else None
    invoice = update_invoice_status(db, invoice_id, "rejected", current_user, notes)
    return InvoiceDetail.model_validate(invoice)


@router.patch("/{invoice_id}/notes", response_model=InvoiceDetail)
def update_notes(invoice_id: int, data: InvoiceNotesUpdate,
                 db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Update internal notes."""
    invoice = update_internal_notes(db, invoice_id, data.internal_notes)
    return InvoiceDetail.model_validate(invoice)


@router.delete("/{invoice_id}")
def remove_invoice(invoice_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Delete an invoice."""
    delete_invoice(db, invoice_id)
    return {"message": "Invoice deleted successfully"}
