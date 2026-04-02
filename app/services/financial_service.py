"""Business logic for financial record management."""
import math
from datetime import date
from typing import Optional, List, Tuple

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.financial_record import FinancialRecord, RecordType
from app.schemas.financial_record import (
    FinancialRecordCreate,
    FinancialRecordUpdate,
    PaginatedRecords,
    FinancialRecordResponse,
)


def _base_query(db: Session):
    """Return a query that excludes soft-deleted records."""
    return db.query(FinancialRecord).filter(FinancialRecord.is_deleted == False)  # noqa: E712


def get_record_by_id(db: Session, record_id: int) -> Optional[FinancialRecord]:
    """Fetch a single non-deleted record by ID."""
    return _base_query(db).filter(FinancialRecord.id == record_id).first()


def list_records(
    db: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    record_type: Optional[RecordType] = None,
    category: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    search: Optional[str] = None,
) -> PaginatedRecords:
    """Return a paginated, filterable list of financial records."""
    query = _base_query(db)

    # ── Apply filters ───────────────────────────────────────────────
    if record_type:
        query = query.filter(FinancialRecord.type == record_type)
    if category:
        query = query.filter(FinancialRecord.category.ilike(f"%{category}%"))
    if start_date:
        query = query.filter(FinancialRecord.date >= start_date)
    if end_date:
        query = query.filter(FinancialRecord.date <= end_date)
    if search:
        query = query.filter(
            FinancialRecord.description.ilike(f"%{search}%")
        )

    # ── Pagination ──────────────────────────────────────────────────
    total = query.count()
    total_pages = max(1, math.ceil(total / page_size))
    offset = (page - 1) * page_size

    items = (
        query.order_by(FinancialRecord.date.desc(), FinancialRecord.id.desc())
        .offset(offset)
        .limit(page_size)
        .all()
    )

    return PaginatedRecords(
        items=[FinancialRecordResponse.model_validate(r) for r in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


def create_record(db: Session, payload: FinancialRecordCreate, user_id: int) -> FinancialRecord:
    """Create a new financial record owned by the given user."""
    record = FinancialRecord(
        amount=payload.amount,
        type=payload.type,
        category=payload.category,
        date=payload.date,
        description=payload.description,
        created_by=user_id,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_record(
    db: Session, record_id: int, payload: FinancialRecordUpdate
) -> FinancialRecord:
    """Update fields of an existing record.  Raises 404 if not found."""
    record = get_record_by_id(db, record_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(record, field, value)

    db.commit()
    db.refresh(record)
    return record


def soft_delete_record(db: Session, record_id: int) -> None:
    """Mark a record as deleted (soft delete).  Raises 404 if not found."""
    record = get_record_by_id(db, record_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    record.is_deleted = True
    db.commit()
