
import os
from database.database import get_db

SESSION_SPENDING_LIMIT = 15000


def process_payment(
    customer_id,
    booking_id,
    session_id,
    confirmed=False
):
    # Disable online payments on Vercel
    if os.getenv("VERCEL"):
        return {
            "success": False,
            "message": "Online payments are temporarily unavailable."
        }

    if not confirmed:
        return {
            "success": False,
            "message": "Payment confirmation required."
        }

    if not session_id:
        return {
            "success": False,
            "message": "Session ID is required."
        }

    with get_db() as conn:

        conn.execute("BEGIN IMMEDIATE")

        # Verify booking belongs to customer
        booking = conn.execute(
            """
            SELECT booking_id, amount, status
            FROM bookings
            WHERE booking_id = ? AND customer_id = ?
            """,
            (booking_id, customer_id)
        ).fetchone()

        if not booking:
            return {
                "success": False,
                "message": "Booking not found."
            }

        if booking["status"] != "Confirmed":
            return {
                "success": False,
                "message": "Booking is not active."
            }

        amount = float(booking["amount"])

        if amount <= 0:
            return {
                "success": False,
                "message": "Invalid payment amount."
            }

        # Prevent duplicate payment
        previous_payment = conn.execute(
            """
            SELECT transaction_id
            FROM wallet_transactions
            WHERE booking_id = ? AND status = 'Success'
            """,
            (booking_id,)
        ).fetchone()

        if previous_payment:
            return {
                "success": False,
                "message": "This booking is already paid."
            }

        # Check session spending
        spending = conn.execute(
            """
            SELECT total_spent
            FROM session_spending
            WHERE session_id = ?
            """,
            (session_id,)
        ).fetchone()

        total_spent = (
            float(spending["total_spent"])
            if spending else 0
        )

        if total_spent + amount > SESSION_SPENDING_LIMIT:
            return {
                "success": False,
                "message": "Session spending limit exceeded."
            }

        # Simulated wallet transaction
        conn.execute(
            """
            INSERT INTO wallet_transactions
            (customer_id, booking_id, amount, status)
            VALUES (?, ?, ?, ?)
            """,
            (customer_id, booking_id, amount, "Success")
        )

        conn.execute(
            """
            INSERT INTO session_spending
            (session_id, total_spent)
            VALUES (?, ?)
            ON CONFLICT(session_id)
            DO UPDATE SET total_spent = total_spent + excluded.total_spent
            """,
            (session_id, amount)
        )

    return {
        "success": True,
        "amount_pkr": amount,
        "message": "Simulated payment successful."
    }
