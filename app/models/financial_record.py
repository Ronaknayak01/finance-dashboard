"""Financial Record SQLAlchemy model."""
import enum
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Date,
    Text,
)

from app.database import Base


class RecordType(str, enum.Enum):
    """Type of financial entry."""

    INCOME = "income"
    EXPENSE = "expense"


class FinancialRecord(Base):
    """Represents a single financial transaction entry."""

    __tablename__ = "financial_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    amount = Column(Float, nullable=False)
    type = Column(Enum(RecordType), nullable=False)
    category = Column(String(100), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    description = Column(Text, nullable=True)

    # Ownership & audit
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Soft delete flag
    is_deleted = Column(Boolean, default=False, nullable=False)

    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self) -> str:
        return (
            f"<FinancialRecord id={self.id} type={self.type} "
            f"amount={self.amount} category={self.category}>"
        )
