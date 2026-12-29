
from uuid import uuid4
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field, EmailStr

from app.database import get_connection

router = APIRouter(prefix="/api")

CONFIDENCE_THRESHOLD = 0.60


class TicketCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=100)
    customer_email: EmailStr
    subject: str = Field(min_length=1, max_length=300)
    description: str = Field(min_length=3, max_length=10000)
    priority: Literal["Low", "Medium", "High"] = "Medium"


def configure_routes(predictor, model_version):

    @router.post("/tickets", status_code=201)
    def create_ticket(ticket: TicketCreate):

        text = f"{ticket.subject} {ticket.description}"
        result = predictor.predict(text)

        confidence = float(result["confidence"])
        predicted_queue = result["queue"]

        needs_review = confidence < CONFIDENCE_THRESHOLD

        assigned_queue = (
            "Manual Review"
            if needs_review
            else predicted_queue
        )

        ticket_number = "TR-" + uuid4().hex[:12].upper()

        conn = get_connection()

        try:
            conn.execute("""
                INSERT INTO tickets (
                    ticket_number,
                    customer_name,
                    customer_email,
                    subject,
                    description,
                    priority,
                    predicted_queue,
                    confidence,
                    assigned_queue,
                    needs_review,
                    model_version
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                ticket_number,
                ticket.customer_name,
                ticket.customer_email,
                ticket.subject,
                ticket.description,
                ticket.priority,
                predicted_queue,
                confidence,
                assigned_queue,
                int(needs_review),
                model_version
            ))

            conn.commit()

        finally:
            conn.close()

        return {
            "ticket_number": ticket_number,
            "predicted_queue": predicted_queue,
            "confidence": confidence,
            "assigned_queue": assigned_queue,
            "needs_review": needs_review,
            "model_version": model_version
        }

    return router
