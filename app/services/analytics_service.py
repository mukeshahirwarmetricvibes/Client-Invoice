"""
Analytics service - Dashboard statistics and chart data.
"""
from datetime import date, timedelta
from decimal import Decimal
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.models.invoice import Invoice
from app.schemas.analytics import (
    DashboardStats, MonthlyTrendItem, StatusBreakdown,
    TopVendor, RecentActivity, DashboardResponse,
)


def get_dashboard_stats(db: Session) -> DashboardStats:
    today = date.today()
    month_start = today.replace(day=1)
    total = db.query(func.count(Invoice.id)).scalar() or 0
    pending = db.query(func.count(Invoice.id)).filter(Invoice.status == "pending").scalar() or 0
    approved = db.query(func.count(Invoice.id)).filter(Invoice.status == "approved").scalar() or 0
    rejected = db.query(func.count(Invoice.id)).filter(Invoice.status == "rejected").scalar() or 0
    today_count = db.query(func.count(Invoice.id)).filter(func.date(Invoice.submitted_at) == today).scalar() or 0
    monthly_count = db.query(func.count(Invoice.id)).filter(func.date(Invoice.submitted_at) >= month_start).scalar() or 0
    total_revenue = db.query(func.sum(Invoice.total_amount)).filter(Invoice.status == "approved").scalar() or Decimal("0")
    pending_amount = db.query(func.sum(Invoice.total_amount)).filter(Invoice.status == "pending").scalar() or Decimal("0")
    return DashboardStats(
        total_invoices=total, pending_count=pending, approved_count=approved,
        rejected_count=rejected, today_submissions=today_count,
        monthly_submissions=monthly_count, total_revenue=total_revenue, pending_amount=pending_amount,
    )


def get_monthly_trend(db: Session, months: int = 12) -> List[MonthlyTrendItem]:
    results = []
    today = date.today()
    for i in range(months - 1, -1, -1):
        month_date = today.replace(day=1) - timedelta(days=i * 30)
        year, month = month_date.year, month_date.month
        count = db.query(func.count(Invoice.id)).filter(
            extract("year", Invoice.submitted_at) == year, extract("month", Invoice.submitted_at) == month,
        ).scalar() or 0
        amount = db.query(func.sum(Invoice.total_amount)).filter(
            extract("year", Invoice.submitted_at) == year, extract("month", Invoice.submitted_at) == month,
        ).scalar() or Decimal("0")
        results.append(MonthlyTrendItem(month=month_date.strftime("%b %Y"), count=count, amount=amount))
    return results


def get_status_breakdown(db: Session) -> StatusBreakdown:
    pending = db.query(func.count(Invoice.id)).filter(Invoice.status == "pending").scalar() or 0
    approved = db.query(func.count(Invoice.id)).filter(Invoice.status == "approved").scalar() or 0
    rejected = db.query(func.count(Invoice.id)).filter(Invoice.status == "rejected").scalar() or 0
    return StatusBreakdown(pending=pending, approved=approved, rejected=rejected)


def get_top_vendors(db: Session, limit: int = 10) -> List[TopVendor]:
    results = db.query(
        Invoice.company_name, func.count(Invoice.id).label("invoice_count"),
        func.sum(Invoice.total_amount).label("total_amount"),
    ).group_by(Invoice.company_name).order_by(func.count(Invoice.id).desc()).limit(limit).all()
    return [TopVendor(company_name=r.company_name, invoice_count=r.invoice_count, total_amount=r.total_amount or Decimal("0")) for r in results]


def get_recent_activity(db: Session, limit: int = 10) -> List[RecentActivity]:
    invoices = db.query(Invoice).order_by(Invoice.submitted_at.desc()).limit(limit).all()
    return [RecentActivity(
        id=inv.id, reference_id=inv.reference_id, company_name=inv.company_name,
        invoice_number=inv.invoice_number, total_amount=inv.total_amount, status=inv.status,
        submitted_at=inv.submitted_at.isoformat() if inv.submitted_at else "", action="Submitted",
    ) for inv in invoices]


def get_dashboard_data(db: Session) -> DashboardResponse:
    return DashboardResponse(
        stats=get_dashboard_stats(db), recent_activity=get_recent_activity(db),
        monthly_trend=get_monthly_trend(db), status_breakdown=get_status_breakdown(db),
        top_vendors=get_top_vendors(db),
    )
