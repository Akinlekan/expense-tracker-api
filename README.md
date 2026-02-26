# Expense Tracker API

Full-featured REST API for tracking personal expenses, built with FastAPI and SQLite. Supports CRUD operations, category filtering, date range queries, pagination, and spending summaries.

## Architecture

```
main.py       - FastAPI app, endpoints, request handling
models.py     - Pydantic schemas for validation (9 expense categories)
database.py   - SQLite operations, queries, indexing
```

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/expenses` | Create a new expense |
| GET | `/expenses` | List expenses (filter by category, date range, paginate) |
| GET | `/expenses/{id}` | Get a single expense |
| PUT | `/expenses/{id}` | Update an expense |
| DELETE | `/expenses/{id}` | Delete an expense |
| GET | `/summary` | Spending summary (total, average, by category) |

## Features

- Input validation via Pydantic (amount > 0, category enum, date format)
- SQLite with indexed columns for fast queries
- Filter by category, start/end date
- Pagination with `limit` and `offset`
- Spending summary grouped by category
- Auto-generated interactive docs at `/docs`

## Run

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs to try all endpoints interactively.

## Example

```bash
# Create an expense
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{"amount": 25.50, "category": "food", "description": "Lunch"}'

# Get summary
curl http://127.0.0.1:8000/summary

# Filter by category and date range
curl "http://127.0.0.1:8000/expenses?category=food&start_date=2026-01-01"
```

## Tech

- Python 3, FastAPI, Pydantic, SQLite, Uvicorn
