
from fastapi import APIRouter
from app.database import get_connection

from fastapi import Depends
from app.auth import require_manager

router = APIRouter(
    prefix="/api",
    dependencies=[Depends(require_manager)]
)


@router.get("/dashboard")
def dashboard():

    conn = get_connection()

    try:
        summary = conn.execute("""
            SELECT
                COUNT(*) AS total_tickets,
                COUNT(CASE WHEN status = 'Open'
                    THEN 1 END) AS open_tickets,
                COUNT(CASE WHEN status = 'Resolved'
                    THEN 1 END) AS resolved_tickets,
                COUNT(CASE WHEN needs_review = 1
                    THEN 1 END) AS manual_review,
                COALESCE(AVG(confidence), 0)
                    AS average_confidence
            FROM tickets
        """).fetchone()

        departments = conn.execute("""
            SELECT assigned_queue AS department,
                   COUNT(*) AS count
            FROM tickets
            GROUP BY assigned_queue
        """).fetchall()

        return {
            **dict(summary),
            "departments": [
                dict(row) for row in departments
            ]
        }

    finally:
        conn.close()
