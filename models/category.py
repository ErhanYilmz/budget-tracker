"""Category data class."""
from dataclasses import dataclass


@dataclass
class Category:
    """Represents a transaction category (income or expense)."""

    id: int | None
    name: str
    type: str  # 'income' or 'expense'
    color: str = "#888888"

    @classmethod
    def from_row(cls, row: dict) -> "Category":
        return cls(
            id=row["id"],
            name=row["name"],
            type=row["type"],
            color=row.get("color", "#888888"),
        )
