"""Financial record CRUD endpoints with role-based access control."""
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, RoleEnum
from app.models.financial_record import RecordType
from app.schemas.financial_record import (
    FinancialRecordCreate,
    FinancialRecordUpdate,
    FinancialRecordResponse,
    PaginatedRecords,
)
from app.middleware.auth import get_current_user
from app.middleware.rbac import require_roles
from app.services import financial_service

router = APIRouter(prefix="/api/records", tags=["Financial Records"])


# ── Read (Analyst + Admin) ──────────────────────────────────────────────


@router.get(
    "/",
    response_model=PaginatedRecords,
    summary="List financial records",
    description="Returns a paginated, filterable list. Accessible to Analyst and Admin roles.",
)
def list_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    type: Optional[RecordType] = Query(None, description="Filter by income or expense"),
    category: Optional[str] = Query(None, description="Filter by category (partial match)"),
    start_date: Optional[date] = Query(None, description="Filter records from this date"),
    end_date: Optional[date] = Query(None, description="Filter records up to this date"),
    search: Optional[str] = Query(None, description="Search in description text"),
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles(RoleEnum.ANALYST, RoleEnum.ADMIN)),
):
    return financial_service.list_records(
        db,
        page=page,
        page_size=page_size,
        record_type=type,
        category=category,
        start_date=start_date,
        end_date=end_date,
        search=search,
    )


@router.get(
    "/{record_id}",
    response_model=FinancialRecordResponse,
    summary="Get a single record",
)
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles(RoleEnum.ANALYST, RoleEnum.ADMIN)),
):
    record = financial_service.get_record_by_id(db, record_id)
    if not record:
        from fastapi import HTTPException, status

        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    return record


# ── Write (Admin only) ──────────────────────────────────────────────────


@router.post(
    "/",
    response_model=FinancialRecordResponse,
    status_code=201,
    summary="Create a financial record (Admin)",
)
def create_record(
    payload: FinancialRecordCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    return financial_service.create_record(db, payload, admin.id)


@router.put(
    "/{record_id}",
    response_model=FinancialRecordResponse,
    summary="Update a financial record (Admin)",
)
def update_record(
    record_id: int,
    payload: FinancialRecordUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    return financial_service.update_record(db, record_id, payload)


@router.delete(
    "/{record_id}",
    status_code=204,
    summary="Soft-delete a financial record (Admin)",
    description="Marks the record as deleted; it will no longer appear in queries.",
)
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(RoleEnum.ADMIN)),
):
    financial_service.soft_delete_record(db, record_id)
