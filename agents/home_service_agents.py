
from tools.provider_tools import search_providers, get_provider_availability


def home_service_agent(
    service_name,
    area,
    min_rating=3.5,
    verified_only=False
):
    """
    Find home service providers and their available slots.
    """

    providers = search_providers(
        service_name=service_name,
        area=area,
        min_rating=min_rating,
        verified_only=verified_only
    )

    if not providers:
        return {
            "success": False,
            "message": (
                f"No providers found for {service_name} "
                f"in {area}."
            ),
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
        "message": f"Found {len(providers)} matching providers.",
        "providers": results
    }
