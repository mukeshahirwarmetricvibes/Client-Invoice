"""Public submission API - Client invoice submission (no auth required)."""
import json
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.services.client_service import get_client_by_token
from app.services.invoice_service import create_invoice
from app.services.email_service import send_submission_confirmation_email
from app.utils.file_handler import save_upload
from app.schemas.invoice import InvoiceSubmission, SubmissionSuccessResponse

router = APIRouter(prefix="/api/submit", tags=["Invoice Submission"])


@router.get("/{token}")
def validate_token(token: str, db: Session = Depends(get_db)):
    """Validate submission token and return client info."""
    client = get_client_by_token(db, token)
    return {
        "valid": True,
        "company_name": client.company_name,
        "contact_person": client.contact_person,
        "email": client.email,
        "phone": client.phone,
        "gst_number": client.gst_number,
        "pan_number": client.pan_number,
    }


@router.post("/{token}", response_model=SubmissionSuccessResponse)
async def submit_invoice(
    token: str,
    invoice_data: str = Form(...),
    invoice_pdf: UploadFile = File(...),
    supporting_docs: Optional[List[UploadFile]] = File(None),
    db: Session = Depends(get_db),
):
    """Submit an invoice with files. Invoice data is sent as JSON string in form field."""
    # Validate token
    client = get_client_by_token(db, token)

    # Parse invoice data
    try:
        data_dict = json.loads(invoice_data)
        data = InvoiceSubmission(**data_dict)
    except (json.JSONDecodeError, Exception) as e:
        raise HTTPException(status_code=400, detail=f"Invalid invoice data: {str(e)}")

    # Save uploaded files
    files_metadata = []

    # Primary invoice PDF
    pdf_meta = await save_upload(invoice_pdf)
    files_metadata.append(pdf_meta)

    # Supporting documents
    if supporting_docs:
        for doc in supporting_docs:
            if doc.filename:  # Skip empty file inputs
                doc_meta = await save_upload(doc)
                files_metadata.append(doc_meta)

    # Create invoice
    invoice = create_invoice(db, client, data, files_metadata)

    # Send confirmation emails (non-blocking, don't fail submission if email fails)
    try:
        send_submission_confirmation_email(db, data.email, data.company_name, invoice.reference_id)
    except Exception:
        pass  # Log but don't fail

    return SubmissionSuccessResponse(reference_id=invoice.reference_id)
