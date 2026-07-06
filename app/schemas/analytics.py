"""Analytics and report schemas."""

from pydantic import BaseModel
from typing import Optional, List
from decimal import Decimal
from datetime import date


class DashboardStats(BaseModel):
    total_invoices: int
    pending_count: int
    approved_count: int
    rejected_count: int
    today_submissions: int
    monthly_submissions: int
    total_revenue: Decimal
    pending_amount: Decimal


class MonthlyTrendItem(BaseModel):
    month: str
    count: int
    amount: Decimal


class StatusBreakdown(BaseModel):
    pending: int
    approved: int
    rejected: int


class TopVendor(BaseModel):
    company_name: str
    invoice_count: int
    total_amount: Decimal


class RecentActivity(BaseModel):
    id: int
    reference_id: str
    company_name: str
    invoice_number: str
    total_amount: Decimal
    status: str
    submitted_at: str
    action: Optional[str] = None


class DashboardResponse(BaseModel):
    stats: DashboardStats
    recent_activity: List[RecentActivity]
    monthly_trend: List[MonthlyTrendItem]
    status_breakdown: StatusBreakdown
    top_vendors: List[TopVendor]
