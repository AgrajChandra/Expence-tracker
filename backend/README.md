Backend (FastAPI + PostgreSQL)

Setup (No Docker)
- Install PostgreSQL locally (v14+). Ensure a server is running on localhost:5432
- Create a database and user (example below uses defaults):
  - Create DB: expense_tracker
  - User: postgres, Password: postgres
- Copy .env.example to .env and adjust DATABASE_URL if needed
- Create venv and install deps:
  - python -m venv .venv
  - .venv/Scripts/activate (Windows) or source .venv/bin/activate (macOS/Linux)
  - pip install -r requirements.txt

Run
- uvicorn app.main:app --reload --port 8000

API
- GET /health
- Categories
  - GET /api/categories
  - POST /api/categories { name }
  - PUT /api/categories/{id} { name }
  - DELETE /api/categories/{id}
- Expenses
  - GET /api/expenses?type=EXPENSE&category_id=1&page=1&page_size=20
  - POST /api/expenses { amount, type(INCOME|EXPENSE), occurred_at, note?, category_id? }
  - PUT /api/expenses/{id} partial fields
  - DELETE /api/expenses/{id}
  - GET /api/expenses/summary


