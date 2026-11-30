import sqlite3
from datetime import date
from decimal import Decimal
from pathlib import Path

from claims.amounts import validate_amount

SCHEMA = Path(__file__).resolve().parents[2] / "schema.sql"


def connect(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA.read_text())
    return conn


def add_claim(conn: sqlite3.Connection, claim_id: str, opened: date, status: str, amount: Decimal) -> None:
    validate_amount(amount)
    conn.execute(
        "INSERT INTO claims (id, opened, status, amount) VALUES (?, ?, ?, ?)",
        (claim_id, opened.isoformat(), status, str(amount)),
    )


def list_claims(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute("SELECT id, opened, status, amount FROM claims ORDER BY id").fetchall()
    return [
        {"id": r["id"], "opened": date.fromisoformat(r["opened"]), "status": r["status"], "amount": Decimal(r["amount"])}
        for r in rows
    ]
