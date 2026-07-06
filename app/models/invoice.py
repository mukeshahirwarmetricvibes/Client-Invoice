"""Invoice model - Submitted invoices from clients."""

from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, Text,
    ForeignKey, Date, Numeric, Enum, UniqueConstraint
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    reference_id = Column(String(20), unique=True, nullable=False, index=True)
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="RESTRICT"), nullable=False)

    # Company Information (from submission)
    company_name = Column(String(200), nullable=False, index=True)
    contact_person = Column(String(100))
    email = Column(String(100), nullable=False)
    phone = Column(String(20))
    gst_number = Column(String(20))
    pan_number = Column(String(15))

    # Invoice Information
    invoice_number = Column(String(50), nullable=False)
    invoice_date = Column(Date, nullable=False)
    due_date = Column(Date)
    purchase_order_number = Column(String(50))
    currency = Column(String(10), default="INR")

    # Amount Information
    subtotal = Column(Numeric(15, 2), nullable=False)
    gst_amount = Column(Numeric(15, 2), default=0)
    discount = Column(Numeric(15, 2), default=0)
    shipping_charges = Column(Numeric(15, 2), default=0)
    total_amount = Column(Numeric(15, 2), nullable=False)

    # Meta
    remarks = Column(Text)
    status = Column(
        Enum("pending", "approved", "rejected", name="invoice_status"),
        default="pending",
        index=True,
    )
    internal_notes = Column(Text)
    reviewed_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_at = Column(DateTime)
    submitted_at = Column(DateTime, server_default=func.now(), index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Unique constraint: no duplicate invoice numbers per client
    __table_args__ = (
        UniqueConstraint("invoice_number", "client_id", name="unique_invoice_per_client"),
    )

    # Relationships
    client = relationship("Client", back_populates="invoices")
    reviewer = relationship("User", foreign_keys=[reviewed_by])
    files = relationship("InvoiceFile", back_populates="invoice", cascade="all, delete-orphan")
    status_history = relationship(
        "InvoiceStatusHistory", back_populates="invoice", cascade="all, delete-orphan",
        order_by="InvoiceStatusHistory.changed_at.desc()"
    )
