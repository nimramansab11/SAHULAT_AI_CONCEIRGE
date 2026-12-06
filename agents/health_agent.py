
from tools.provider_tools import search_providers, get_provider_availability


HEALTH_SERVICES = [
    "GP Consultation",
    "Lab Test at Home",
    "Physiotherapy Session",
    "Dental Check-up"
]


def health_agent(service_name, area, min_rating=3.5):
    """Search healthcare providers and available slots."""

    if service_name not in HEALTH_SERVICES:
        return {
            "success": False,
            "message": "This is not a supported health service.",
            "providers": []
        }

    providers = search_providers(
        service_name=service_name,
        area=area,
        min_rating=min_rating,
        verified_only=False
    )

    if not providers:
        return {
            "success": False,
            "message": "No matching healthcare providers found.",
            "providers": []
        }

    results = []

    for provider in providers[:5]:
        slots = get_provider_availability(
            provider["provider_id"]
        )

        results.append({
            "provider": provider,
            "available_slots": slots[:5]
        })

    return {
        "success": True,
        "message": f"Found {len(results)} healthcare providers.",
        "providers": results
    }
