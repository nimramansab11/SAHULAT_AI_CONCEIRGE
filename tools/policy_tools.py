
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

if os.getenv("VERCEL"):
    POLICY_FILE = (
        BASE_DIR / "deployment_data" / "sahulat_policies_faq.md"
    )
else:
    POLICY_FILE = (
        BASE_DIR
        / "data"
        / "Sahulat_Data_Pack"
        / "clean"
        / "sahulat_policies_faq.md"
    )


def get_policy_information(query):
    """Search Sahulat policy and FAQ information."""

    if not query or not query.strip():
        return "Please provide a policy-related question."

    if not POLICY_FILE.exists():
        return "Policy file not found."

    with open(POLICY_FILE, "r", encoding="utf-8") as file:
        content = file.read()

    sections = content.split("\n## ")

    query_words = set(query.lower().split())
    matches = []

    for section in sections:
        section_words = set(section.lower().split())
        score = len(query_words.intersection(section_words))

        if score > 0:
            matches.append((score, section))

    if not matches:
        return "No matching policy information found in Sahulat FAQ."

    matches.sort(key=lambda item: item[0], reverse=True)

    return "\n\n".join(
        section for score, section in matches[:3]
    )
