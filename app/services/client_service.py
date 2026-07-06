"""
Client service - Business logic for client management and link generation.
"""

import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status

from app.models.client import Client
from app.models.invoice import Invoice
from app.schemas.client import ClientCreate, ClientUpdate
from app.utils.helpers import generate_secure_token
from app.core.config import settings


def create_client(db: Session, data: ClientCreate, created_by: int) -> Client:
    """Create a new client with a unique submission token."""
    # Check for duplicate email
    existing = db.query(Client).filter(Client.email == data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Client with email '{data.email}' already exists",
        )

    client = Client(
        company_name=data.company_name,
        contact_person=data.contact_person,
        email=data.email,
        phone=data.phone,
        gst_number=data.gst_number,
        pan_number=data.pan_number,
        address=data.address,
        unique_token=generate_secure_token(),
        is_active=True,
        created_by=created_by,
    )
    db.add(client)
    db.commit()
    db.refresh(client)
    return client


def update_client(db: Session, client_id: int, data: ClientUpdate) -> Client:
    """Update client information."""
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(client, field, value)

    db.commit()
    db.refresh(client)
    return client


def delete_client(db: Session, client_id: int) -> bool:
    """Delete a client (only if no invoices)."""
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    # Check for existing invoices
    invoice_count = db.query(Invoice).filter(Invoice.client_id == client_id).count()
    if invoice_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete client with {invoice_count} existing invoices. Deactivate instead.",
        )

    db.delete(client)
    db.commit()
    return True


def get_clients(db: Session, search: Optional[str] = None) -> List[Client]:
    """Get all clients with optional search."""
    query = db.query(Client)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Client.company_name.ilike(search_term)) |
            (Client.email.ilike(search_term)) |
            (Client.gst_number.ilike(search_term))
        )

    return query.order_by(Client.created_at.desc()).all()


def get_client_by_id(db: Session, client_id: int) -> Client:
    """Get a client by ID."""
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return client


def get_client_by_token(db: Session, token: str) -> Client:
    """Get client by unique token. Validates token expiry and active status."""
    client = db.query(Client).filter(Client.unique_token == token).first()

    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid submission link",
        )

    if not client.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This submission link has been deactivated",
        )

    if client.token_expires_at and client.token_expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="This submission link has expired",
        )

    return client


def generate_link(
    db: Session, client_id: int, expiry_days: Optional[int] = None
) -> Client:
    """Generate or regenerate a secure submission link for a client."""
    client = get_client_by_id(db, client_id)

    client.unique_token = generate_secure_token()
    client.is_active = True

    if expiry_days:
        client.token_expires_at = datetime.now(timezone.utc) + timedelta(days=expiry_days)
    else:
        client.token_expires_at = None  # Never expires

    db.commit()
    db.refresh(client)
    return client


def deactivate_link(db: Session, client_id: int) -> Client:
    """Deactivate a client's submission link."""
    client = get_client_by_id(db, client_id)
    client.is_active = False
    db.commit()
    db.refresh(client)
    return client


def get_client_invoice_count(db: Session, client_id: int) -> int:
    """Get the number of invoices for a client."""
    return db.query(Invoice).filter(Invoice.client_id == client_id).count()
