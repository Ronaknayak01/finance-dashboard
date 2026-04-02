"""Dashboard summary endpoint."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, RoleEnum
from app.schemas.dashboard import DashboardSummary
from app.middleware.auth import get_current_user
from app.middleware.rbac import require_roles
from app.services import dashboard_service

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get(
    "/summary",
    response_model=DashboardSummary,
    summary="Get dashboard summary",
    description=(
        "Returns aggregated financial data: total income, total expenses, "
        "net balance, category-wise totals, monthly trends, and recent activity. "
        "Accessible to all authenticated roles."
    ),
)
def get_summary(
    db: Session = Depends(get_db),
    _user: User = Depends(
        require_roles(RoleEnum.VIEWER, RoleEnum.ANALYST, RoleEnum.ADMIN)
    ),
):
    return dashboard_service.get_dashboard_summary(db)
