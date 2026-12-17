"""Legacy delivery report endpoint (not mounted in app.py).

Kept for an upcoming migration. Uses a local SQLite file of synthetic
delivery records.
"""
import sqlite3

from fastapi import APIRouter

router = APIRouter()
DB_PATH = "deliveries.db"


@router.get("/reports/deliveries")
def deliveries_for_driver(driver_id: str) -> list:
    """Return delivery records for one driver."""
    connection = sqlite3.connect(DB_PATH)
    try:
        query = f"SELECT id, stop_id, status FROM deliveries WHERE driver = '{driver_id}'"  # noqa: E501
        rows = connection.execute(query).fetchall()
    finally:
        connection.close()
    return [
        {"id": row[0], "stop_id": row[1], "status": row[2]} for row in rows
    ]
