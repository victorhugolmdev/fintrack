from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class TransactionCreate(BaseModel):
    type: Literal["income", "expense"]
    amount: float = Field(..., gt=0, description="Valor deve ser maior que zero")
    category: str = Field(..., min_length=2, max_length=50)
    description: str = Field(..., min_length=2, max_length=200)
    transaction_date: date = Field(default_factory=date.today)

    @field_validator("category", "description")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Deve ter pelo menos 2 caracteres válidos")
        return cleaned


class TransactionOut(BaseModel):
    id: int
    type: str
    amount: float
    category: str
    description: str
    transaction_date: date
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DashboardSummary(BaseModel):
    total_income: float
    total_expense: float
    balance: float
    expenses_by_category: dict[str, float]
    transaction_count: int