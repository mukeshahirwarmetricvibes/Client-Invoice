"""Invoice schemas - Submission, listing, and detail views."""

from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal


class InvoiceSubmission(BaseModel):
    """Schema for client invoice submission."""
    # Company Information
    company_name: str
    contact_person: Optional[str] = None
    email: EmailStr
    phone: Optional[str] = None
    gst_number: Optional[str] = None
    pan_number: Optional[str] = None

    # Invoice Information
    invoice_number: str
    invoice_date: date
    due_date: Optional[date] = None
    purchase_order_number: Optional[str] = None
    currency: str = "INR"

    # Amount Information
    subtotal: Decimal
    gst_amount: Decimal = Decimal("0")
    discount: Decimal = Decimal("0")
    shipping_charges: Decimal = Decimal("0")
    total_amount: Decimal

    # Remarks
    remarks: Optional[str] = None

    @field_validator("gst_number")
    @classmethod
    def validate_gst(cls, v):
        if v and len(v) != 15:
            raise ValueError("GST number must be 15 characters")
        return v

    @field_validator("total_amount")
    @classmethod
    def validate_total(cls, v):
        if v <= 0:
            raise ValueError("Total amount must be greater than 0")
        return v


class InvoiceFileResponse(BaseModel):
    id: int
    file_name: str
    original_name: str
    file_type: str
    file_size: int
    is_primary: bool
    uploaded_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class InvoiceStatusHistoryResponse(BaseModel):
    id: int
    old_status: Optional[str] = None
    new_status: str
    changed_by: Optional[int] = None
    changed_by_name: Optional[str] = None
    notes: Optional[str] = None
    changed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class InvoiceListItem(BaseModel):
    """Schema for invoice list view."""
    id: int
    reference_id: str
    company_name: str
    invoice_number: str
    invoice_date: date
    due_date: Optional[date] = None
    total_amount: Decimal
    currency: str
    status: str
    submitted_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class InvoiceDetail(BaseModel):
    """Schema for full invoice detail view."""
    id: int
    reference_id: str
    client_id: int

    # Company Information
    company_name: str
    contact_person: Optional[str] = None
    email: str
    phone: Optional[str] = None
    gst_number: Optional[str] = None
    pan_number: Optional[str] = None

    # Invoice Information
    invoice_number: str
    invoice_date: date
    due_date: Optional[date] = None
    purchase_order_number: Optional[str] = None
    currency: str

    # Amount Information
    subtotal: Decimal
    gst_amount: Decimal
    discount: Decimal
    shipping_charges: Decimal
    total_amount: Decimal

    # Meta
    remarks: Optional[str] = None
    status: str
    internal_notes: Optional[str] = None
    reviewed_by: Optional[int] = None
    reviewed_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    # Related data
    files: List[InvoiceFileResponse] = []
    status_history: List[InvoiceStatusHistoryResponse] = []

    class Config:
        from_attributes = True


class InvoiceActionRequest(BaseModel):
    """Schema for approve/reject actions."""
    notes: Optional[str] = None


class InvoiceNotesUpdate(BaseModel):
    """Schema for updating internal notes."""
    internal_notes: str


class SubmissionSuccessResponse(BaseModel):
    """Response after successful invoice submission."""
    message: str = "Your invoice has been submitted successfully."
    reference_id: str


class InvoiceListResponse(BaseModel):
    """Paginated invoice list response."""
    items: List[InvoiceListItem]
    total: int
    page: int
    page_size: int
    total_pages: int
