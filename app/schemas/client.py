"""Client schemas - CRUD and link management."""

from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class ClientCreate(BaseModel):
    company_name: str
    contact_person: Optional[str] = None
    email: EmailStr
    phone: Optional[str] = None
    gst_number: Optional[str] = None
    pan_number: Optional[str] = None
    address: Optional[str] = None


class ClientUpdate(BaseModel):
    company_name: Optional[str] = None
    contact_person: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    gst_number: Optional[str] = None
    pan_number: Optional[str] = None
    address: Optional[str] = None


class ClientResponse(BaseModel):
    id: int
    company_name: str
    contact_person: Optional[str] = None
    email: str
    phone: Optional[str] = None
    gst_number: Optional[str] = None
    pan_number: Optional[str] = None
    address: Optional[str] = None
    unique_token: str
    token_expires_at: Optional[datetime] = None
    is_active: bool
    invoice_count: Optional[int] = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class GenerateLinkRequest(BaseModel):
    expiry_days: Optional[int] = None  # None = never expires, 7, 15, 30


class ClientLinkResponse(BaseModel):
    unique_token: str
    submission_url: str
    expires_at: Optional[datetime] = None
