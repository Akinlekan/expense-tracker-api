"""Pydantic models for request/response validation."""

from datetime import date, datetime
from pydantic import BaseModel, Field
from enum import Enum


class Category(str, Enum):
    food = "food"
    transport = "transport"
    housing = "housing"
    utilities = "utilities"
    entertainment = "entertainment"
    health = "health"
    education = "education"
    shopping = "shopping"
    other = "other"


class ExpenseCreate(BaseModel):
    amount: float = Field(..., gt=0, description="Amount spent")
    category: Category
    description: str = Field(..., min_length=1, max_length=200)
    date: date = Field(default_factory=date.today)


class ExpenseUpdate(BaseModel):
    amount: float | None = Field(None, gt=0)
    category: Category | None = None
    description: str | None = Field(None, min_length=1, max_length=200)
    date: date | None = None


class ExpenseResponse(BaseModel):
    id: int
    amount: float
    category: str
    description: str
    date: str
    created_at: str


class SummaryResponse(BaseModel):
    total_expenses: float
    count: int
    average: float
    by_category: dict[str, float]
    date_range: dict[str, str | None]
