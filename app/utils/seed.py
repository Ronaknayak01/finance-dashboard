"""Seed the database with demo data for development and testing."""
from datetime import date, timedelta
import random

from sqlalchemy.orm import Session

from app.models.user import User, RoleEnum
from app.models.financial_record import FinancialRecord, RecordType
from app.middleware.auth import hash_password


CATEGORIES_INCOME = ["Salary", "Freelance", "Investment Returns", "Dividends", "Rental Income"]
CATEGORIES_EXPENSE = [
    "Office Rent",
    "Utilities",
    "Software Subscriptions",
    "Marketing",
    "Travel",
    "Supplies",
    "Insurance",
    "Meals & Entertainment",
    "Professional Services",
    "Miscellaneous",
]


def seed_database(db: Session) -> None:
    """Populate the database with sample users and financial records.

    This is idempotent — it only runs if the users table is empty.
    """
    if db.query(User).count() > 0:
        return  # Already seeded

    # ── Users ───────────────────────────────────────────────────────
    admin = User(
        email="admin@finance.com",
        full_name="Alice Admin",
        hashed_password=hash_password("admin123"),
        role=RoleEnum.ADMIN,
    )
    analyst = User(
        email="analyst@finance.com",
        full_name="Bob Analyst",
        hashed_password=hash_password("analyst123"),
        role=RoleEnum.ANALYST,
    )
    viewer = User(
        email="viewer@finance.com",
        full_name="Carol Viewer",
        hashed_password=hash_password("viewer123"),
        role=RoleEnum.VIEWER,
    )

    db.add_all([admin, analyst, viewer])
    db.flush()  # Get IDs assigned

    # ── Financial Records ───────────────────────────────────────────
    random.seed(42)  # Deterministic for reproducibility
    records = []
    today = date.today()

    for i in range(60):
        record_date = today - timedelta(days=random.randint(0, 180))

        if random.random() < 0.4:
            # Income
            records.append(
                FinancialRecord(
                    amount=round(random.uniform(500, 15000), 2),
                    type=RecordType.INCOME,
                    category=random.choice(CATEGORIES_INCOME),
                    date=record_date,
                    description=f"Income entry #{i + 1}",
                    created_by=admin.id,
                )
            )
        else:
            # Expense
            records.append(
                FinancialRecord(
                    amount=round(random.uniform(20, 5000), 2),
                    type=RecordType.EXPENSE,
                    category=random.choice(CATEGORIES_EXPENSE),
                    date=record_date,
                    description=f"Expense entry #{i + 1}",
                    created_by=admin.id,
                )
            )

    db.add_all(records)
    db.commit()
    print(f"[OK] Seeded {len(records)} financial records and 3 users.")
