
import os
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent

if os.getenv("VERCEL"):
    DATA_DIR = BASE_DIR / "deployment_data"
else:
    DATA_DIR = (
        BASE_DIR / "data" / "Sahulat_Data_Pack" / "clean"
    )

PROVIDERS_FILE = DATA_DIR / "providers.csv"
AVAILABILITY_FILE = DATA_DIR / "provider_availability.csv"
SERVICES_FILE = DATA_DIR / "services.csv"


def load_data():
    """Load provider, service and availability datasets."""

    providers = pd.read_csv(PROVIDERS_FILE)
    services = pd.read_csv(SERVICES_FILE)
    availability = pd.read_csv(AVAILABILITY_FILE)

    return providers, services, availability


def search_providers(
    service_name=None,
    area=None,
    verified_only=False
):
    """Search providers by service and area."""

    try:
        providers, services, availability = load_data()

        if service_name:
            service_match = services[
                services["service_name"].str.lower()
                == service_name.lower()
            ]

            if service_match.empty:
                return {
                    "success": False,
                    "message": "Service not found."
                }

            service_id = service_match.iloc[0]["service_id"]

            providers = providers[
                providers["service_id"].astype(str) == str(service_id)
            ] if "service_id" in providers.columns else providers

        if area:
            providers = providers[
                providers["areas_served"].fillna("").str.contains(
                    area,
                    case=False,
                    regex=False
                )
            ]

        if verified_only and "verified" in providers.columns:
            providers = providers[
                providers["verified"].astype(str).str.lower()
                .isin(["true", "1", "yes"])
            ]

        if providers.empty:
            return {
                "success": True,
                "providers": [],
                "message": "No matching providers found."
            }

        return {
            "success": True,
            "providers": providers.head(20).to_dict(
                orient="records"
            )
        }

    except Exception:
        return {
            "success": False,
            "message": "Provider search is temporarily unavailable."
        }


def get_provider_availability(
    provider_id,
    booking_date=None
):
    """Get available slots for a provider."""

    try:
        providers, services, availability = load_data()

        result = availability[
            availability["provider_id"].astype(str)
            == str(provider_id)
        ]

        if booking_date and "date" in result.columns:
            result = result[
                result["date"].astype(str) == str(booking_date)
            ]

        if "status" in result.columns:
            result = result[
                result["status"].astype(str).str.lower()
                .isin(["available", "open"])
            ]

        if result.empty:
            return {
                "success": True,
                "slots": [],
                "message": "No available slots found."
            }

        return {
            "success": True,
            "slots": result.to_dict(orient="records")
        }

    except Exception:
        return {
            "success": False,
            "message": "Availability is temporarily unavailable."
        }
