"""
Smart Expense Tracker API
Author: Avishka V
Description: A REST API built with Flask and SQLite for managing income/expense records.
Run: python app.py
Test: Use curl or Postman, or run test_api.py
"""

from flask import Flask, request, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
DB_PATH = 'expenses.db'


# ─────────────────────────────────────────────
# DATABASE SETUP
# ─────────────────────────────────────────────
def get_db():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dicts
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            date TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
    print("✅ Database initialized.")


# ─────────────────────────────────────────────
# HELPER
# ─────────────────────────────────────────────
def row_to_dict(row):
    return dict(row)


# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "message": "💰 Smart Expense Tracker API",
        "author": "Avishka V",
        "endpoints": {
            "GET  /transactions": "List all transactions",
            "POST /transactions": "Add new transaction",
            "PUT  /transactions/<id>": "Update a transaction",
            "DELETE /transactions/<id>": "Delete a transaction",
            "GET  /summary": "Monthly summary",
            "GET  /categories": "Spending by category"
        }
    })


@app.route('/transactions', methods=['GET'])
def get_all_transactions():
    """READ – Get all transactions."""
    conn = get_db()
    rows = conn.execute('SELECT * FROM transactions ORDER BY date DESC').fetchall()
    conn.close()
    return jsonify([row_to_dict(r) for r in rows])


@app.route('/transactions/<int:tid>', methods=['GET'])
def get_transaction(tid):
    """READ – Get a single transaction by ID."""
    conn = get_db()
    row = conn.execute('SELECT * FROM transactions WHERE id = ?', (tid,)).fetchone()
    conn.close()
    if row is None:
        return jsonify({"error": "Transaction not found"}), 404
    return jsonify(row_to_dict(row))


@app.route('/transactions', methods=['POST'])
def add_transaction():
    """CREATE – Add a new income/expense transaction."""
    data = request.get_json()

    # Validate required fields
    required = ['type', 'amount', 'category']
    for field in required:
        if field not in data:
            return jsonify({"error": f"Missing field: {field}"}), 400

    if data['type'] not in ('income', 'expense'):
        return jsonify({"error": "type must be 'income' or 'expense'"}), 400

    try:
        amount = float(data['amount'])
        if amount <= 0:
            return jsonify({"error": "amount must be positive"}), 400
    except ValueError:
        return jsonify({"error": "amount must be a number"}), 400

    date = data.get('date', datetime.now().strftime('%Y-%m-%d'))
    description = data.get('description', '')

    conn = get_db()
    cursor = conn.execute(
        'INSERT INTO transactions (type, amount, category, description, date) VALUES (?, ?, ?, ?, ?)',
        (data['type'], amount, data['category'], description, date)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return jsonify({"message": "Transaction added", "id": new_id}), 201


@app.route('/transactions/<int:tid>', methods=['PUT'])
def update_transaction(tid):
    """UPDATE – Modify an existing transaction."""
    conn = get_db()
    row = conn.execute('SELECT * FROM transactions WHERE id = ?', (tid,)).fetchone()
    if row is None:
        conn.close()
        return jsonify({"error": "Transaction not found"}), 404

    data = request.get_json()
    current = row_to_dict(row)

    # Update only fields provided
    updated = {
        'type': data.get('type', current['type']),
        'amount': float(data.get('amount', current['amount'])),
        'category': data.get('category', current['category']),
        'description': data.get('description', current['description']),
        'date': data.get('date', current['date']),
    }

    conn.execute(
        'UPDATE transactions SET type=?, amount=?, category=?, description=?, date=? WHERE id=?',
        (updated['type'], updated['amount'], updated['category'],
         updated['description'], updated['date'], tid)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Transaction updated", "id": tid})


@app.route('/transactions/<int:tid>', methods=['DELETE'])
def delete_transaction(tid):
    """DELETE – Remove a transaction."""
    conn = get_db()
    row = conn.execute('SELECT id FROM transactions WHERE id = ?', (tid,)).fetchone()
    if row is None:
        conn.close()
        return jsonify({"error": "Transaction not found"}), 404

    conn.execute('DELETE FROM transactions WHERE id = ?', (tid,))
    conn.commit()
    conn.close()

    return jsonify({"message": f"Transaction {tid} deleted"})


@app.route('/summary', methods=['GET'])
def monthly_summary():
    """GET monthly income vs expense summary."""
    month = request.args.get('month', datetime.now().strftime('%Y-%m'))

    conn = get_db()
    rows = conn.execute(
        "SELECT type, SUM(amount) as total FROM transactions WHERE date LIKE ? GROUP BY type",
        (f'{month}%',)
    ).fetchall()
    conn.close()

    summary = {"month": month, "income": 0.0, "expense": 0.0}
    for row in rows:
        summary[row['type']] = round(row['total'], 2)

    summary['balance'] = round(summary['income'] - summary['expense'], 2)
    summary['savings_rate'] = (
        f"{(summary['balance'] / summary['income'] * 100):.1f}%"
        if summary['income'] > 0 else "N/A"
    )

    return jsonify(summary)


@app.route('/categories', methods=['GET'])
def spending_by_category():
    """GET total spending grouped by category (expenses only)."""
    conn = get_db()
    rows = conn.execute(
        "SELECT category, SUM(amount) as total, COUNT(*) as count "
        "FROM transactions WHERE type='expense' GROUP BY category ORDER BY total DESC"
    ).fetchall()
    conn.close()

    return jsonify([row_to_dict(r) for r in rows])


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == '__main__':
    init_db()
    print("\n" + "=" * 50)
    print("  💰 Smart Expense Tracker API – Avishka V")
    print("  Running at: http://127.0.0.1:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)
