"""Pydantic schemas for Financial Record request/response payloads."""
from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel, Field

from app.models.financial_record import RecordType


# ── Create / Update ────────────────────────────────────────────────────


class FinancialRecordCreate(BaseModel):
    """Payload for creating a financial record."""

    amount: float = Field(..., gt=0, description="Must be a positive number")
    type: RecordType
    category: str = Field(..., min_length=1, max_length=100)
    date: date
    description: Optional[str] = Field(None, max_length=500)


class FinancialRecordUpdate(BaseModel):
    """Payload for updating a financial record (partial update)."""

    amount: Optional[float] = Field(None, gt=0)
    type: Optional[RecordType] = None
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    date: Optional[date] = None
    description: Optional[str] = Field(None, max_length=500)


# ── Response ────────────────────────────────────────────────────────────


class FinancialRecordResponse(BaseModel):
    """Safe financial record representation."""

    id: int
    amount: float
    type: RecordType
    category: str
    date: date
    description: Optional[str]
    created_by: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Paginated List ──────────────────────────────────────────────────────


class PaginatedRecords(BaseModel):
    """Wrapper for paginated financial record results."""

    items: List[FinancialRecordResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
