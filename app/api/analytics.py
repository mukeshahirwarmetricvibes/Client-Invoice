"""Analytics API routes - Dashboard data and chart endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.auth_service import get_current_user
from app.services.analytics_service import (
    get_dashboard_data, get_monthly_trend, get_status_breakdown, get_top_vendors,
)
from app.models.user import User
from app.schemas.analytics import DashboardResponse, MonthlyTrendItem, StatusBreakdown, TopVendor
from typing import List

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get complete dashboard data."""
    return get_dashboard_data(db)


@router.get("/monthly-trend", response_model=List[MonthlyTrendItem])
def monthly_trend(months: int = 12, db: Session = Depends(get_db),
                  current_user: User = Depends(get_current_user)):
    return get_monthly_trend(db, months)


@router.get("/status-breakdown", response_model=StatusBreakdown)
def status_breakdown(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_status_breakdown(db)


@router.get("/top-vendors", response_model=List[TopVendor])
def top_vendors(limit: int = 10, db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    return get_top_vendors(db, limit)
