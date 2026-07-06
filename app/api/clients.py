"""Client API routes - CRUD, link generation, email sending."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.core.database import get_db
from app.core.config import settings
from app.services.auth_service import get_current_user
from app.services.client_service import (
    create_client, update_client, delete_client, get_clients,
    get_client_by_id, generate_link, deactivate_link, get_client_invoice_count,
)
from app.services.email_service import send_submission_link_email
from app.models.user import User
from app.schemas.client import (
    ClientCreate, ClientUpdate, ClientResponse,
    GenerateLinkRequest, ClientLinkResponse,
)

router = APIRouter(prefix="/api/clients", tags=["Clients"])


@router.get("", response_model=List[ClientResponse])
def list_clients(search: Optional[str] = None, db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_user)):
    """List all clients."""
    clients = get_clients(db, search)
    result = []
    for c in clients:
        cr = ClientResponse.model_validate(c)
        cr.invoice_count = get_client_invoice_count(db, c.id)
        result.append(cr)
    return result


@router.post("", response_model=ClientResponse)
def add_client(data: ClientCreate, db: Session = Depends(get_db),
               current_user: User = Depends(get_current_user)):
    """Create a new client."""
    client = create_client(db, data, current_user.id)
    cr = ClientResponse.model_validate(client)
    cr.invoice_count = 0
    return cr


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(client_id: int, db: Session = Depends(get_db),
               current_user: User = Depends(get_current_user)):
    """Get client details."""
    client = get_client_by_id(db, client_id)
    cr = ClientResponse.model_validate(client)
    cr.invoice_count = get_client_invoice_count(db, client_id)
    return cr


@router.put("/{client_id}", response_model=ClientResponse)
def edit_client(client_id: int, data: ClientUpdate, db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    """Update client information."""
    client = update_client(db, client_id, data)
    return ClientResponse.model_validate(client)


@router.delete("/{client_id}")
def remove_client(client_id: int, db: Session = Depends(get_db),
                  current_user: User = Depends(get_current_user)):
    """Delete a client."""
    delete_client(db, client_id)
    return {"message": "Client deleted successfully"}


@router.post("/{client_id}/generate-link", response_model=ClientLinkResponse)
def gen_link(client_id: int, data: GenerateLinkRequest = None,
             db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Generate or regenerate a secure submission link."""
    expiry_days = data.expiry_days if data else None
    client = generate_link(db, client_id, expiry_days)
    submission_url = f"{settings.FRONTEND_URL}/invoice-submit/{client.unique_token}"
    return ClientLinkResponse(unique_token=client.unique_token,
                              submission_url=submission_url, expires_at=client.token_expires_at)


@router.post("/{client_id}/deactivate-link")
def deact_link(client_id: int, db: Session = Depends(get_db),
               current_user: User = Depends(get_current_user)):
    """Deactivate a client's submission link."""
    deactivate_link(db, client_id)
    return {"message": "Link deactivated successfully"}


@router.post("/{client_id}/send-email")
def send_link_email(client_id: int, db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    """Send submission link via email to client."""
    client = get_client_by_id(db, client_id)
    submission_url = f"{settings.FRONTEND_URL}/invoice-submit/{client.unique_token}"
    success = send_submission_link_email(db, client.email, client.company_name, submission_url)
    if success:
        return {"message": "Email sent successfully"}
    return {"message": "Email sending failed. Check SMTP configuration.", "success": False}
