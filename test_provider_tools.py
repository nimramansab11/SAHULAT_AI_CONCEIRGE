
from tools.provider_tools import (
    search_providers,
    get_provider_availability
)

print("\n--- PROVIDER SEARCH ---")

providers = search_providers(
    service_name="AC Repair",
    area="Gulshan-e-Iqbal",
    min_rating=3.5,
    verified_only=False
)

if providers:
    for provider in providers:
        print(provider)

    print("\n--- PROVIDER AVAILABILITY ---")

    provider_id = providers[0]["provider_id"]
    slots = get_provider_availability(provider_id)

    for slot in slots[:5]:
        print(slot)
else:
    print("No matching providers found.")
