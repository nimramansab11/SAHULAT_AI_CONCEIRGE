
from agents.orchestrator import run_sahulat_agent

print("\n--- HOME SERVICE TEST ---")

home_result = run_sahulat_agent(
    user_message="I need AC repair service",
    service_name="AC Repair",
    area="Gulshan-e-Iqbal"
)

print(home_result)


print("\n--- HEALTH SERVICE TEST ---")

health_result = run_sahulat_agent(
    user_message="I need a GP Consultation",
    service_name="GP Consultation",
    area="Gulshan-e-Iqbal"
)

print(health_result)


print("\n--- POLICY TEST ---")

policy_result = run_sahulat_agent(
    user_message="What is your cancellation policy?"
)

print(policy_result)
