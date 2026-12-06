
import pandas as pd
from pathlib import Path

# Original Sahulat dataset location
DATA_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "Sahulat_Data_Pack"
    / "clean"
)

PROVIDERS_FILE = DATA_DIR / "providers.csv"
SERVICES_FILE = DATA_DIR / "services.csv"
AVAILABILITY_FILE = DATA_DIR / "provider_availability.csv"


def load_data():
    """Load original Sahulat CSV files."""
    providers = pd.read_csv(PROVIDERS_FILE)
    services = pd.read_csv(SERVICES_FILE)
    availability = pd.read_csv(AVAILABILITY_FILE)

    return providers, services, availability


def search_providers(
    service_name,
    area=None,
    min_rating=0,
    verified_only=True
):
    """Search providers by service, area and rating."""

    providers, services, _ = load_data()

    # Connect providers with service information
    data = providers.merge(
        services,
        on="service_id",
        how="left",
        suffixes=("_provider", "_service")
    )

    # Filter by service name
    if service_name:
        data = data[
            data["service_name"].str.contains(
                service_name,
                case=False,
                na=False
            )
        ]

    # Filter by area
    if area:
        data = data[
            data["areas_served"].str.contains(
                area,
                case=False,
                na=False
            )
        ]

    # Filter by minimum rating
    data["rating_avg"] = pd.to_numeric(
        data["rating_avg"],
        errors="coerce"
    )

    data = data[data["rating_avg"] >= min_rating]

    # Filter verified providers
    if verified_only:
        data = data[
            data["verified"].astype(str).str.lower()
            .isin(["true", "1", "yes"])
        ]

    data = data.sort_values(
        by="rating_avg",
        ascending=False
    )

    results = data[
        [
            "provider_id",
            "provider_name",
            "service_name",
            "areas_served",
            "rating_avg",
            "years_experience",
            "verified",
            "min_price_pkr",
            "max_price_pkr"
        ]
    ]

    return results.fillna("").to_dict(orient="records")


def get_provider_availability(provider_id, date=None):
    """Get available dates and time slots for a provider."""

    _, _, availability = load_data()

    results = availability[
        availability["provider_id"].astype(str)
        == str(provider_id)
    ].copy()

    if date:
        results = results[results["date"].astype(str) == str(date)]

    return results.to_dict(orient="records")
