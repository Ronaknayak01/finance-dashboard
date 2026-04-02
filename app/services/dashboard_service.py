"""Business logic for dashboard analytics and summaries."""
from collections import defaultdict
from typing import List

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.financial_record import FinancialRecord, RecordType
from app.schemas.dashboard import (
    DashboardSummary,
    CategoryTotal,
    MonthlyTrend,
    RecentActivity,
)


def _active_records(db: Session):
    """Return a base query excluding soft-deleted records."""
    return db.query(FinancialRecord).filter(FinancialRecord.is_deleted == False)  # noqa: E712


def get_dashboard_summary(db: Session) -> DashboardSummary:
    """Build the full dashboard summary from the database."""

    # ── Aggregate totals ────────────────────────────────────────────
    income_total = (
        db.query(func.coalesce(func.sum(FinancialRecord.amount), 0))
        .filter(
            FinancialRecord.is_deleted == False,  # noqa
            FinancialRecord.type == RecordType.INCOME,
        )
        .scalar()
    )

    expense_total = (
        db.query(func.coalesce(func.sum(FinancialRecord.amount), 0))
        .filter(
            FinancialRecord.is_deleted == False,  # noqa
            FinancialRecord.type == RecordType.EXPENSE,
        )
        .scalar()
    )

    record_count = _active_records(db).count()

    # ── Category-wise totals ────────────────────────────────────────
    cat_rows = (
        db.query(
            FinancialRecord.category,
            FinancialRecord.type,
            func.sum(FinancialRecord.amount).label("total"),
        )
        .filter(FinancialRecord.is_deleted == False)  # noqa
        .group_by(FinancialRecord.category, FinancialRecord.type)
        .all()
    )

    # Merge into a single list showing net per category
    cat_map: dict[str, float] = defaultdict(float)
    for cat, rtype, total in cat_rows:
        sign = 1 if rtype == RecordType.INCOME else -1
        cat_map[cat] += sign * total

    category_totals = [
        CategoryTotal(category=cat, total=round(val, 2))
        for cat, val in sorted(cat_map.items())
    ]

    # ── Monthly trends ──────────────────────────────────────────────
    month_rows = (
        db.query(
            func.strftime("%Y-%m", FinancialRecord.date).label("month"),
            FinancialRecord.type,
            func.sum(FinancialRecord.amount).label("total"),
        )
        .filter(FinancialRecord.is_deleted == False)  # noqa
        .group_by("month", FinancialRecord.type)
        .order_by("month")
        .all()
    )

    month_map: dict[str, dict[str, float]] = defaultdict(lambda: {"income": 0, "expense": 0})
    for month, rtype, total in month_rows:
        month_map[month][rtype.value] = total

    monthly_trends = [
        MonthlyTrend(
            month=m,
            income=round(vals["income"], 2),
            expense=round(vals["expense"], 2),
            net=round(vals["income"] - vals["expense"], 2),
        )
        for m, vals in sorted(month_map.items())
    ]

    # ── Recent activity (last 10) ───────────────────────────────────
    recent = (
        _active_records(db)
        .order_by(FinancialRecord.date.desc(), FinancialRecord.id.desc())
        .limit(10)
        .all()
    )

    recent_activity = [
        RecentActivity(
            id=r.id,
            amount=r.amount,
            type=r.type.value,
            category=r.category,
            date=str(r.date),
            description=r.description,
        )
        for r in recent
    ]

    return DashboardSummary(
        total_income=round(income_total, 2),
        total_expenses=round(expense_total, 2),
        net_balance=round(income_total - expense_total, 2),
        record_count=record_count,
        category_totals=category_totals,
        monthly_trends=monthly_trends,
        recent_activity=recent_activity,
    )
