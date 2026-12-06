
from tools.policy_tools import get_policy_information


def policy_agent(query):
    """Handle Sahulat policies, refunds and support questions."""

    if not query or not query.strip():
        return {
            "success": False,
            "message": "Please enter your policy question."
        }

    result = get_policy_information(query)

    return {
        "success": True,
        "agent": "Policy & Support Agent",
        "message": result
    }
