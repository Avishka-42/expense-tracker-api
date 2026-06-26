# 💰 Smart Expense Tracker API

**Author:** Avishka V | B.Tech AI & ML, Amity University Bengaluru

## Overview
A backend REST API built with **Python, Flask, and SQLite** to manage personal income and expense records with full CRUD operations.

## Tech Stack
- Python 3.x
- Flask
- SQLite3
- REST API principles

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API info and endpoint list |
| GET | `/transactions` | Get all transactions |
| GET | `/transactions/<id>` | Get single transaction |
| POST | `/transactions` | Add new transaction |
| PUT | `/transactions/<id>` | Update transaction |
| DELETE | `/transactions/<id>` | Delete transaction |
| GET | `/summary?month=YYYY-MM` | Monthly income/expense summary |
| GET | `/categories` | Spending breakdown by category |

## How to Run

```bash
# Install dependencies
pip install flask

# Start the server
python app.py

# In a new terminal, run tests
python test_api.py
```

## Sample Request

```bash
# Add an expense
curl -X POST http://127.0.0.1:5000/transactions \
  -H "Content-Type: application/json" \
  -d '{"type": "expense", "amount": 500, "category": "Food", "description": "Lunch"}'

# Get monthly summary
curl http://127.0.0.1:5000/summary?month=2026-06
```

## Key Concepts Demonstrated
- RESTful API design
- HTTP methods (GET, POST, PUT, DELETE)
- SQLite database with CRUD operations
- Input validation and error handling
- Data modelling with relational tables
