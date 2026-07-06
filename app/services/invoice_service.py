"""
Invoice service - Business logic for invoice management.
"""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func
from fastapi import HTTPException, status

from app.models.invoice import Invoice
from app.models.invoice_file import InvoiceFile
from app.models.invoice_status_history import InvoiceStatusHistory
from app.models.client import Client
from app.models.user import User
from app.schemas.invoice import (
    InvoiceSubmission, InvoiceListItem, InvoiceDetail,
    InvoiceFileResponse, InvoiceStatusHistoryResponse,
)
from app.utils.helpers import generate_reference_id


def create_invoice(
    db: Session,
    client: Client,
    data: InvoiceSubmission,
    files_metadata: List[dict],
) -> Invoice:
    """Create a new invoice from client submission."""

    # Check for duplicate invoice number for this client
    existing = db.query(Invoice).filter(
        Invoice.invoice_number == data.invoice_number,
        Invoice.client_id == client.id,
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Invoice number '{data.invoice_number}' has already been submitted",
        )

    # Generate unique reference ID
    reference_id = generate_reference_id()
    # Ensure uniqueness
    while db.query(Invoice).filter(Invoice.reference_id == reference_id).first():
        reference_id = generate_reference_id()

    # Create invoice
    invoice = Invoice(
        reference_id=reference_id,
        client_id=client.id,
        company_name=data.company_name,
        contact_person=data.contact_person,
        email=data.email,
        phone=data.phone,
        gst_number=data.gst_number,
        pan_number=data.pan_number,
        invoice_number=data.invoice_number,
        invoice_date=data.invoice_date,
        due_date=data.due_date,
        purchase_order_number=data.purchase_order_number,
        currency=data.currency,
        subtotal=data.subtotal,
        gst_amount=data.gst_amount,
        discount=data.discount,
        shipping_charges=data.shipping_charges,
        total_amount=data.total_amount,
        remarks=data.remarks,
        status="pending",
    )
    db.add(invoice)
    db.flush()  # Get the ID

    # Add files
    for i, file_meta in enumerate(files_metadata):
        inv_file = InvoiceFile(
            invoice_id=invoice.id,
            file_name=file_meta["file_name"],
            original_name=file_meta["original_name"],
            file_path=file_meta["file_path"],
            file_type=file_meta["file_type"],
            file_size=file_meta["file_size"],
            is_primary=(i == 0),  # First file is primary (the invoice PDF)
        )
        db.add(inv_file)

    # Add initial status history
    history = InvoiceStatusHistory(
        invoice_id=invoice.id,
        old_status=None,
        new_status="pending",
        changed_by=None,
        notes="Invoice submitted by client",
    )
    db.add(history)

    db.commit()
    db.refresh(invoice)

    return invoice


def get_invoices(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    search: Optional[str] = None,
    status_filter: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    amount_min: Optional[float] = None,
    amount_max: Optional[float] = None,
    sort_by: str = "submitted_at",
    sort_order: str = "desc",
) -> Tuple[List[Invoice], int]:
    """Get paginated invoice list with search and filters."""
    query = db.query(Invoice)

    # Search
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Invoice.invoice_number.ilike(search_term),
                Invoice.company_name.ilike(search_term),
                Invoice.gst_number.ilike(search_term),
                Invoice.reference_id.ilike(search_term),
                Invoice.email.ilike(search_term),
            )
        )

    # Status filter
    if status_filter and status_filter in ("pending", "approved", "rejected"):
        query = query.filter(Invoice.status == status_filter)

    # Date range filter
    if date_from:
        query = query.filter(Invoice.invoice_date >= date_from)
    if date_to:
        query = query.filter(Invoice.invoice_date <= date_to)

    # Amount range filter
    if amount_min is not None:
        query = query.filter(Invoice.total_amount >= Decimal(str(amount_min)))
    if amount_max is not None:
        query = query.filter(Invoice.total_amount <= Decimal(str(amount_max)))

    # Get total count
    total = query.count()

    # Sorting
    sort_column = getattr(Invoice, sort_by, Invoice.submitted_at)
    if sort_order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    # Pagination
    offset = (page - 1) * page_size
    invoices = query.offset(offset).limit(page_size).all()

    return invoices, total


def get_invoice_detail(db: Session, invoice_id: int) -> Invoice:
    """Get full invoice details including files and status history."""
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )
    return invoice


def update_invoice_status(
    db: Session,
    invoice_id: int,
    new_status: str,
    user: User,
    notes: Optional[str] = None,
) -> Invoice:
    """Approve or reject an invoice."""
    invoice = get_invoice_detail(db, invoice_id)

    old_status = invoice.status
    if old_status == new_status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invoice is already {new_status}",
        )

    # Update invoice
    invoice.status = new_status
    invoice.reviewed_by = user.id
    invoice.reviewed_at = datetime.now(timezone.utc)

    # Add status history
    history = InvoiceStatusHistory(
        invoice_id=invoice.id,
        old_status=old_status,
        new_status=new_status,
        changed_by=user.id,
        notes=notes or f"Invoice {new_status} by {user.full_name}",
    )
    db.add(history)

    db.commit()
    db.refresh(invoice)
    return invoice


def update_internal_notes(db: Session, invoice_id: int, notes: str) -> Invoice:
    """Update internal notes for an invoice."""
    invoice = get_invoice_detail(db, invoice_id)
    invoice.internal_notes = notes
    db.commit()
    db.refresh(invoice)
    return invoice


def delete_invoice(db: Session, invoice_id: int) -> bool:
    """Delete an invoice and its files."""
    invoice = get_invoice_detail(db, invoice_id)

    # Delete physical files
    from app.utils.file_handler import delete_file
    for f in invoice.files:
        delete_file(f.file_path)

    db.delete(invoice)
    db.commit()
    return True
