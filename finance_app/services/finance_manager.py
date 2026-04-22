from collections import defaultdict
from typing import Dict, List
from models.transaction import Transaction


class FinanceManager:
    def __init__(self, file_handler):
        self.file_handler = file_handler
        self.transactions: List[Transaction] = []
        self.exchange_rates = {
            "USD": 1.0,
            "EUR": 1.0,
            "ARS": 1.0,
            "BRL": 1.0,
            "PYG": 1.0
        }
        self.load_transactions()

    def load_transactions(self):
        data = self.file_handler.load_data()
        self.transactions = [Transaction.from_dict(t) for t in data]

    def save_transactions(self):
        data = [t.to_dict() for t in self.transactions]
        self.file_handler.save_data(data)

    def add_transaction(self, transaction: Transaction):
        self.transactions.append(transaction)
        self.save_transactions()

    def remove_transaction(self, index: int):
        if 0 <= index < len(self.transactions):
            self.transactions.pop(index)
            self.save_transactions()

    def set_exchange_rate(self, currency: str, rate: float):
        if currency in self.exchange_rates and rate > 0:
            self.exchange_rates[currency] = rate

    def convert_to_pyg(self, amount: float, currency: str) -> float:
        if currency == "PYG":
            return amount
        return amount * self.exchange_rates.get(currency, 1.0)

    def get_total_income(self, in_pyg: bool = True) -> float:
        total = 0.0
        for t in self.transactions:
            if t.type == "income":
                if in_pyg:
                    total += self.convert_to_pyg(t.amount, t.currency)
                else:
                    total += t.amount
        return total

    def get_total_expenses(self, in_pyg: bool = True) -> float:
        total = 0.0
        for t in self.transactions:
            if t.type == "expense":
                if in_pyg:
                    total += self.convert_to_pyg(t.amount, t.currency)
                else:
                    total += t.amount
        return total

    def get_balance(self, in_pyg: bool = True) -> float:
        return self.get_total_income(in_pyg) - self.get_total_expenses(in_pyg)

    def get_expenses_by_category(self, in_pyg: bool = True) -> Dict[str, float]:
        expenses = {}
        for t in self.transactions:
            if t.type == "expense":
                amount = t.amount if not in_pyg else self.convert_to_pyg(t.amount, t.currency)
                expenses[t.category] = expenses.get(t.category, 0) + amount
        return expenses

    def get_income_by_category(self, in_pyg: bool = True) -> Dict[str, float]:
        income = {}
        for t in self.transactions:
            if t.type == "income":
                amount = t.amount if not in_pyg else self.convert_to_pyg(t.amount, t.currency)
                income[t.category] = income.get(t.category, 0) + amount
        return income

    def get_monthly_overview(self, in_pyg: bool = True) -> List[Dict[str, float]]:
        monthly_data = defaultdict(lambda: {"income": 0.0, "expense": 0.0})

        for transaction in self.transactions:
            month_key = transaction.date[:7]
            amount = transaction.amount if not in_pyg else self.convert_to_pyg(transaction.amount, transaction.currency)
            monthly_data[month_key][transaction.type] += amount

        running_balance = 0.0
        overview = []
        for month in sorted(monthly_data.keys()):
            income = monthly_data[month]["income"]
            expense = monthly_data[month]["expense"]
            net = income - expense
            running_balance += net
            overview.append(
                {
                    "month": month,
                    "income": income,
                    "expense": expense,
                    "net": net,
                    "running_balance": running_balance,
                }
            )

        return overview
