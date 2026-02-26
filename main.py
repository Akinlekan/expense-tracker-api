"""
Expense Tracker API
Full CRUD REST API with SQLite, filtering, pagination, and spending summaries.

Run:  uvicorn main:app --reload
Docs: http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, HTTPException, Query
from models import ExpenseCreate, ExpenseUpdate, ExpenseResponse, SummaryResponse, Category
import database as db

app = FastAPI(
    title="Expense Tracker API",
    description="Track and analyze personal expenses with full CRUD, filtering, and summaries.",
    version="1.0.0",
)


@app.on_event("startup")
def startup():
    db.init_db()


@app.post("/expenses", response_model=ExpenseResponse, status_code=201)
def create_expense(expense: ExpenseCreate):
    row = db.insert_expense(
        amount=expense.amount,
        category=expense.category.value,
        description=expense.description,
        date=str(expense.date),
    )
    return row


@app.get("/expenses", response_model=list[ExpenseResponse])
def list_expenses(
    category: Category | None = None,
    start_date: str | None = Query(None, description="YYYY-MM-DD"),
    end_date: str | None = Query(None, description="YYYY-MM-DD"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    return db.list_expenses(
        category=category.value if category else None,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )


@app.get("/expenses/{expense_id}", response_model=ExpenseResponse)
def get_expense(expense_id: int):
    row = db.get_expense(expense_id)
    if not row:
        raise HTTPException(404, "Expense not found")
    return row


@app.put("/expenses/{expense_id}", response_model=ExpenseResponse)
def update_expense(expense_id: int, update: ExpenseUpdate):
    existing = db.get_expense(expense_id)
    if not existing:
        raise HTTPException(404, "Expense not found")
    fields = update.model_dump(exclude_unset=True)
    if "category" in fields and fields["category"]:
        fields["category"] = fields["category"].value
    if "date" in fields and fields["date"]:
        fields["date"] = str(fields["date"])
    row = db.update_expense(expense_id, **fields)
    return row


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int):
    if not db.delete_expense(expense_id):
        raise HTTPException(404, "Expense not found")


@app.get("/summary", response_model=SummaryResponse)
def get_summary(
    category: Category | None = None,
    start_date: str | None = Query(None, description="YYYY-MM-DD"),
    end_date: str | None = Query(None, description="YYYY-MM-DD"),
):
    return db.get_summary(
        category=category.value if category else None,
        start_date=start_date,
        end_date=end_date,
    )


@app.get("/")
def root():
    return {"app": "Expense Tracker", "docs": "/docs", "endpoints": ["/expenses", "/summary"]}
