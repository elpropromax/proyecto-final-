from dataclasses import dataclass
from typing import Literal

TransactionType = Literal["income", "expense"]
CurrencyType = Literal["PYG", "USD", "EUR", "ARS", "BRL"]


@dataclass
class Transaction:
    type: TransactionType
    amount: float
    category: str
    date: str
    description: str
    currency: CurrencyType = "PYG"

    def to_dict(self) -> dict:
        return {
            "type": self.type,
            "amount": self.amount,
            "category": self.category,
            "date": self.date,
            "description": self.description,
            "currency": self.currency
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Transaction":
        return cls(
            type=data["type"],
            amount=data["amount"],
            category=data["category"],
            date=data["date"],
            description=data.get("description", ""),
            currency=data.get("currency", "PYG")
        )