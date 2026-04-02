"""Pydantic schemas for Dashboard summary responses."""
from typing import List, Optional

from pydantic import BaseModel


class CategoryTotal(BaseModel):
    """Income/expense total for a single category."""

    category: str
    total: float


class MonthlyTrend(BaseModel):
    """Income and expense totals for a given month."""

    month: str  # e.g. "2025-03"
    income: float
    expense: float
    net: float


class RecentActivity(BaseModel):
    """Lightweight representation of a recent financial entry."""

    id: int
    amount: float
    type: str
    category: str
    date: str
    description: Optional[str]


class DashboardSummary(BaseModel):
    """Aggregated dashboard data returned by the summary endpoint."""

    total_income: float
    total_expenses: float
    net_balance: float
    record_count: int
    category_totals: List[CategoryTotal]
    monthly_trends: List[MonthlyTrend]
    recent_activity: List[RecentActivity]
