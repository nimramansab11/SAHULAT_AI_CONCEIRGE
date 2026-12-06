
import os
import pandas as pd
from pathlib import Path
from datetime import datetime
from database.database import get_db

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = (
    BASE_DIR / "data" / "Sahulat_Data_Pack" / "clean"
)


def create_booking(
    customer_id,
    provider_id,
    service_id,
    area,
    booking_date,
    booking_time,
    amount,
    confirmed=False
):
    # Disable online booking on Vercel
    if os.getenv("VERCEL"):
        return {
            "success": False,
            "message": "Online booking is temporarily unavailable."
        }

    # Require customer confirmation
    if not confirmed:
        return {
            "success": False,
            "message": "Customer confirmation required."
        }

    # Validate date and time
    try:
        selected_datetime = datetime.strptime(
            f"{booking_date} {booking_time}",
            "%Y-%m-%d %H:%M"
        )
    except ValueError:
        return {
            "success": False,
            "message": "Invalid date or time format."
        }

    if selected_datetime <= datetime.now():
        return {
            "success": False,
            "message": "Selected slot must be in the future."
        }

    if amount <= 0:
        return {
            "success": False,
            "message": "Invalid booking amount."
        }

    # Load original Sahulat dataset
    providers = pd.read_csv(DATA_DIR / "providers.csv")
    services = pd.read_csv(DATA_DIR / "services.csv")
    customers = pd.read_csv(DATA_DIR / "customers.csv")
    availability = pd.read_csv(
        DATA_DIR / "provider_availability.csv"
    )

    # Verify customer
    if customer_id not in customers["customer_id"].astype(str).values:
        return {
            "success": False,
            "message": "Customer not found."
        }

    # Verify provider and service
    provider = providers[
        (providers["provider_id"].astype(str) == str(provider_id))
        & (providers["service_id"].astype(str) == str(service_id))
    ]

    if provider.empty:
        return {
            "success": False,
            "message": "Provider does not offer this service."
        }

    provider_row = provider.iloc[0]

    # Verify provider
    if str(provider_row["verified"]).strip().lower() not in [
        "true", "1", "yes"
    ]:
        return {
            "success": False,
            "message": "Provider is not verified."
        }

    # Verify service and price
    service = services[
        services["service_id"].astype(str) == str(service_id)
    ]

    if service.empty:
        return {
            "success": False,
            "message": "Service not found."
        }

    service_row = service.iloc[0]

    if not (
        float(service_row["min_price_pkr"])
        <= float(amount)
        <= float(service_row["max_price_pkr"])
    ):
        return {
            "success": False,
            "message": "Amount is outside the service price range."
        }

    # Verify provider service area
    areas = str(provider_row["areas_served"]).split(";")

    if area.strip().lower() not in [
        item.strip().lower() for item in areas
    ]:
        return {
            "success": False,
            "message": "Provider does not serve this area."
        }

    # Verify availability
    matching_slot = availability[
        (availability["provider_id"].astype(str) == str(provider_id))
        & (availability["date"].astype(str) == booking_date)
        & (availability["slot"].astype(str) == booking_time)
    ]

    if matching_slot.empty:
        return {
            "success": False,
            "message": "Selected slot is not available."
        }

    # Save booking in SQLite
    with get_db() as conn:
        conn.execute("BEGIN IMMEDIATE")

        existing = conn.execute(
            """
            SELECT booking_id FROM bookings
            WHERE provider_id = ?
            AND booking_date = ?
            AND booking_time = ?
            AND status = 'Confirmed'
            """,
            (provider_id, booking_date, booking_time)
        ).fetchone()

        if existing:
            return {
                "success": False,
                "message": "This slot is already booked."
            }

        cursor = conn.execute(
            """
            INSERT INTO bookings (
                customer_id,
                provider_id,
                service_id,
                area,
                booking_date,
                booking_time,
                amount,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                customer_id,
                provider_id,
                service_id,
                area,
                booking_date,
                booking_time,
                amount,
                "Confirmed"
            )
        )

        booking_id = cursor.lastrowid

    return {
        "success": True,
        "booking_id": booking_id,
        "message": "Booking created successfully."
    }


def cancel_booking(booking_id, customer_id, confirmed=False):

    # Disable online cancellation on Vercel
    if os.getenv("VERCEL"):
        return {
            "success": False,
            "message": "Online cancellation is temporarily unavailable."
        }

    if not confirmed:
        return {
            "success": False,
            "message": "Cancellation confirmation required."
        }

    with get_db() as conn:
        booking = conn.execute(
            """
            SELECT booking_id, status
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
                "message": "Booking cannot be cancelled."
            }

        conn.execute(
            """
            UPDATE bookings
            SET status = 'Cancelled'
            WHERE booking_id = ? AND customer_id = ?
            """,
            (booking_id, customer_id)
        )

    return {
        "success": True,
        "message": "Booking cancelled successfully."
    }
