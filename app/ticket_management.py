
from fastapi import APIRouter, Query
from app.database import get_connection

from fastapi import Depends
from app.auth import require_manager

router = APIRouter(
    prefix="/api",
    dependencies=[Depends(require_manager)]
)


@router.get("/tickets")
def all_tickets(
    status: str | None = None,
    department: str | None = None,
    limit: int = Query(100, ge=1, le=500)
):

    query = "SELECT * FROM tickets WHERE 1=1"
    params = []

    if status:
        query += " AND status = ?"
        params.append(status)

    if department:
        query += " AND assigned_queue = ?"
        params.append(department)

    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    conn = get_connection()

    try:
        rows = conn.execute(query, params).fetchall()

        return {
            "count": len(rows),
            "tickets": [dict(row) for row in rows]
        }

    finally:
        conn.close()


from fastapi import HTTPException
from pydantic import BaseModel, Field
from typing import Literal


class TicketUpdate(BaseModel):
    assigned_queue: Literal[
        "Billing and Payments",
        "Customer Service",
        "IT Support",
        "Product Support",
        "Returns and Exchanges",
        "Technical Support",
        "Manual Review"
    ]
    status: Literal["Open", "In Progress", "Resolved"] = "Open"


@router.patch("/tickets/{ticket_number}")
def update_ticket(ticket_number: str, ticket: TicketUpdate):

    conn = get_connection()

    try:
        result = conn.execute("""
            UPDATE tickets
            SET assigned_queue = ?,
                status = ?,
                needs_review = ?
            WHERE ticket_number = ?
        """, (
            ticket.assigned_queue,
            ticket.status,
            int(ticket.assigned_queue == "Manual Review"),
            ticket_number
        ))

        if result.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Ticket not found"
            )

        conn.commit()

        return {
            "message": "Ticket updated successfully",
            "ticket_number": ticket_number,
            "assigned_queue": ticket.assigned_queue,
            "status": ticket.status
        }

    finally:
        conn.close()
