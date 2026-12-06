
import os
import re
from typing import TypedDict, Optional
from pathlib import Path

import pandas as pd
from langgraph.graph import StateGraph, END

from agents.home_service_agents import home_service_agent
from agents.health_agent import health_agent
from agents.policy_agent import policy_agent


# Dataset paths
BASE_DIR = Path(__file__).resolve().parent.parent

if os.getenv("VERCEL"):
    DATA_DIR = BASE_DIR / "deployment_data"
else:
    DATA_DIR = BASE_DIR / "data" / "Sahulat_Data_Pack" / "clean"


# Load datasets
services_df = pd.read_csv(DATA_DIR / "services.csv")
providers_df = pd.read_csv(DATA_DIR / "providers.csv")


# LangGraph state
class SahulatState(TypedDict):
    user_message: str
    intent: str
    service_name: Optional[str]
    area: Optional[str]
    result: dict


# Identify service
def extract_service(message):
    message_lower = message.lower()

    # First check actual service names
    service_names = sorted(
        services_df["service_name"].dropna().unique(),
        key=len,
        reverse=True
    )

    for service in service_names:
        if str(service).lower() in message_lower:
            return service

    # Common alternative phrases
    aliases = {
        "air conditioner": "AC Repair",
        "general physician": "GP Consultation",
        "doctor": "GP Consultation",
        "dentist": "Dental Check-up",
        "cleaning": "Deep Cleaning",
        "electrician": "Electrician",
        "plumber": "Plumber",
        "ac": "AC Repair",
    }

    for phrase, service in aliases.items():
        pattern = r"\b" + re.escape(phrase) + r"\b"

        if re.search(pattern, message_lower):
            return service

    return None


# Identify area
def extract_area(message):
    message_lower = message.lower()

    all_areas = set()

    for areas in providers_df["areas_served"].dropna():
        for area in str(areas).split(";"):
            area = area.strip()

            if area:
                all_areas.add(area)

    for area in sorted(all_areas, key=len, reverse=True):
        if area.lower() in message_lower:
            return area

    return None


# Route user request
def route_request(state: SahulatState):
    message = state["user_message"].lower()

    policy_words = [
        "refund",
        "cancel",
        "cancellation",
        "reschedule",
        "policy",
        "complaint",
        "support",
        "payment"
    ]

    service_name = (
        state.get("service_name")
        or extract_service(message)
    )

    area = (
        state.get("area")
        or extract_area(message)
    )

    health_services = [
        "GP Consultation",
        "Lab Test at Home",
        "Physiotherapy Session",
        "Dental Check-up"
    ]

    if any(word in message for word in policy_words):
        intent = "policy"

    elif service_name in health_services:
        intent = "health"

    else:
        intent = "home_service"

    return {
        "intent": intent,
        "service_name": service_name,
        "area": area
    }


# Home service agent
def run_home_service(state: SahulatState):

    if not state.get("service_name") or not state.get("area"):
        return {
            "result": {
                "success": False,
                "message": (
                    "Please mention a supported service and your area. "
                    "For example: AC Repair in Gulshan-e-Iqbal."
                )
            }
        }

    return {
        "result": home_service_agent(
            service_name=state["service_name"],
            area=state["area"]
        )
    }


# Health agent
def run_health(state: SahulatState):

    if not state.get("service_name") or not state.get("area"):
        return {
            "result": {
                "success": False,
                "message": (
                    "Please mention the health service and your area. "
                    "For example: GP Consultation in Gulshan-e-Iqbal."
                )
            }
        }

    return {
        "result": health_agent(
            service_name=state["service_name"],
            area=state["area"]
        )
    }


# Policy agent
def run_policy(state: SahulatState):

    return {
        "result": policy_agent(state["user_message"])
    }


# Build LangGraph workflow
def build_graph():

    graph = StateGraph(SahulatState)

    graph.add_node("router", route_request)
    graph.add_node("home_service", run_home_service)
    graph.add_node("health", run_health)
    graph.add_node("policy", run_policy)

    graph.set_entry_point("router")

    graph.add_conditional_edges(
        "router",
        lambda state: state["intent"],
        {
            "home_service": "home_service",
            "health": "health",
            "policy": "policy"
        }
    )

    graph.add_edge("home_service", END)
    graph.add_edge("health", END)
    graph.add_edge("policy", END)

    return graph.compile()


# Initialize graph
sahulat_graph = build_graph()


# Main agent function
def run_sahulat_agent(user_message, service_name=None, area=None):

    initial_state = {
        "user_message": user_message,
        "intent": "",
        "service_name": service_name,
        "area": area,
        "result": {}
    }

    return sahulat_graph.invoke(initial_state)
