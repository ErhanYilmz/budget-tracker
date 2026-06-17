"""Transaction data class."""
from dataclasses import dataclass


@dataclass
class Transaction:
    """Represents a single income/expense transaction."""

    id: int | None
    category_id: int
    amount: float
    description: str
    transaction_date: str  # ISO format YYYY-MM-DD

    @classmethod
    def from_row(cls, row: dict) -> "Transaction":
        return cls(
            id=row["id"],
            category_id=row["category_id"],
            amount=row["amount"],
            description=row.get("description") or "",
            transaction_date=row["transaction_date"],
        )
