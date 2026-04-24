"""
Budget Tracker REST API
Flask + SQLite — 4 endpoints: list, add, update, delete
Run: python app.py
"""

from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)
DB_PATH = os.getenv("DB_PATH", "budget.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT,
                type TEXT CHECK(type IN ('income', 'expense')) NOT NULL,
                date TEXT DEFAULT (date('now'))
            )
        """)


@app.route("/transactions", methods=["GET"])
def list_transactions():
    category = request.args.get("category")
    tx_type = request.args.get("type")
    query = "SELECT * FROM transactions WHERE 1=1"
    params = []
    if category:
        query += " AND category = ?"
        params.append(category)
    if tx_type:
        query += " AND type = ?"
        params.append(tx_type)
    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/transactions", methods=["POST"])
def add_transaction():
    data = request.get_json()
    required = ("description", "amount", "type")
    if not all(k in data for k in required):
        return jsonify({"error": f"Required fields: {required}"}), 400
    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO transactions (description, amount, category, type, date) VALUES (?,?,?,?,?)",
            (data["description"], data["amount"], data.get("category"), data["type"], data.get("date"))
        )
    return jsonify({"id": cur.lastrowid}), 201


@app.route("/transactions/<int:tx_id>", methods=["PUT"])
def update_transaction(tx_id):
    data = request.get_json()
    fields = {k: v for k, v in data.items() if k in ("description", "amount", "category", "type", "date")}
    if not fields:
        return jsonify({"error": "No valid fields to update"}), 400
    set_clause = ", ".join(f"{k} = ?" for k in fields)
    with get_db() as conn:
        conn.execute(f"UPDATE transactions SET {set_clause} WHERE id = ?", [*fields.values(), tx_id])
    return jsonify({"updated": tx_id})


@app.route("/transactions/<int:tx_id>", methods=["DELETE"])
def delete_transaction(tx_id):
    with get_db() as conn:
        conn.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
    return jsonify({"deleted": tx_id})


@app.route("/summary", methods=["GET"])
def summary():
    with get_db() as conn:
        rows = conn.execute("""
            SELECT type, SUM(amount) as total FROM transactions GROUP BY type
        """).fetchall()
    totals = {r["type"]: r["total"] for r in rows}
    balance = totals.get("income", 0) - totals.get("expense", 0)
    return jsonify({**totals, "balance": balance})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
