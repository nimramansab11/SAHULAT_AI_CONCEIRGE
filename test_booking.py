
from tools.booking_tools import create_booking

# First test: confirmation required
result = create_booking(
    customer_id="C0001",
    provider_id="P0032",
    service_id="S001",
    area="Gulshan-e-Iqbal",
    booking_date="2026-12-07",
    booking_time="11:00",
    amount=3000,
    confirmed=False
)

print("BOOKING TEST:")
print(result)
