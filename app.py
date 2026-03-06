from flask import Flask, render_template, request, jsonify, redirect, url_for
from datetime import datetime
import sqlite3
import os
import json

app = Flask(__name__)
DB_PATH = "finance.db"

CATEGORIES = [
    "Food & Dining", "Transport", "Shopping", "Entertainment",
    "Health", "Education", "Utilities", "Rent", "Savings", "Other"
]

CATEGORY_BUDGETS = {
    "Food & Dining": 5000,
    "Transport": 2000,
    "Shopping": 3000,
    "Entertainment": 2000,
    "Health": 1500,
    "Education": 2000,
    "Utilities": 1500,
    "Rent": 10000,
    "Savings": 5000,
    "Other": 2000,
}

# ─────────────────────────────────────────────
# DATABASE SETUP
# ─────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            date      TEXT    NOT NULL,
            desc      TEXT    NOT NULL,
            amount    REAL    NOT NULL,
            type      TEXT    NOT NULL CHECK(type IN ('income','expense')),
            category  TEXT    NOT NULL,
            created_at TEXT   DEFAULT (datetime('now'))
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT    NOT NULL UNIQUE,
            amount   REAL    NOT NULL
        )
    """)
    # Seed default budgets if empty
    for cat, amt in CATEGORY_BUDGETS.items():
        conn.execute(
            "INSERT OR IGNORE INTO budgets (category, amount) VALUES (?, ?)",
            (cat, amt)
        )
    conn.commit()
    conn.close()

# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html", categories=CATEGORIES)


@app.route("/api/transactions", methods=["GET"])
def get_transactions():
    month = request.args.get("month")  # format: YYYY-MM
    conn = get_db()
    if month:
        rows = conn.execute(
            "SELECT * FROM transactions WHERE strftime('%Y-%m', date) = ? ORDER BY date DESC",
            (month,)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM transactions ORDER BY date DESC LIMIT 50"
        ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/transactions", methods=["POST"])
def add_transaction():
    data = request.json
    conn = get_db()
    conn.execute(
        "INSERT INTO transactions (date, desc, amount, type, category) VALUES (?, ?, ?, ?, ?)",
        (data["date"], data["desc"], float(data["amount"]), data["type"], data["category"])
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "ok"})


@app.route("/api/transactions/<int:tid>", methods=["DELETE"])
def delete_transaction(tid):
    conn = get_db()
    conn.execute("DELETE FROM transactions WHERE id = ?", (tid,))
    conn.commit()
    conn.close()
    return jsonify({"status": "ok"})


@app.route("/api/summary", methods=["GET"])
def get_summary():
    month = request.args.get("month", datetime.now().strftime("%Y-%m"))
    conn = get_db()

    # Total income & expense for the month
    totals = conn.execute("""
        SELECT type, SUM(amount) as total
        FROM transactions
        WHERE strftime('%Y-%m', date) = ?
        GROUP BY type
    """, (month,)).fetchall()

    income  = next((r["total"] for r in totals if r["type"] == "income"),  0)
    expense = next((r["total"] for r in totals if r["type"] == "expense"), 0)

    # Spending by category
    by_category = conn.execute("""
        SELECT category, SUM(amount) as total
        FROM transactions
        WHERE strftime('%Y-%m', date) = ? AND type = 'expense'
        GROUP BY category
        ORDER BY total DESC
    """, (month,)).fetchall()

    # Budgets
    budgets = conn.execute("SELECT * FROM budgets").fetchall()
    budget_map = {r["category"]: r["amount"] for r in budgets}

    # Daily spending trend (last 30 days)
    daily = conn.execute("""
        SELECT date, SUM(amount) as total
        FROM transactions
        WHERE strftime('%Y-%m', date) = ? AND type = 'expense'
        GROUP BY date
        ORDER BY date
    """, (month,)).fetchall()

    # Monthly summary (last 6 months)
    monthly = conn.execute("""
        SELECT strftime('%Y-%m', date) as month,
               SUM(CASE WHEN type='income'  THEN amount ELSE 0 END) as income,
               SUM(CASE WHEN type='expense' THEN amount ELSE 0 END) as expense
        FROM transactions
        GROUP BY strftime('%Y-%m', date)
        ORDER BY month DESC
        LIMIT 6
    """).fetchall()

    conn.close()

    return jsonify({
        "month":       month,
        "income":      income,
        "expense":     expense,
        "savings":     income - expense,
        "by_category": [dict(r) for r in by_category],
        "budgets":     budget_map,
        "daily":       [dict(r) for r in daily],
        "monthly":     [dict(r) for r in monthly],
    })


@app.route("/api/budgets", methods=["POST"])
def update_budget():
    data = request.json
    conn = get_db()
    conn.execute(
        "INSERT OR REPLACE INTO budgets (category, amount) VALUES (?, ?)",
        (data["category"], float(data["amount"]))
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    init_db()
    print("✅ Finance Tracker running → http://127.0.0.1:5000")
    app.run(debug=True)