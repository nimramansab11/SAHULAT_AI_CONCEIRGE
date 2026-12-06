# 🌿 Sahulat AI Concierge
### AI-Powered Multi-Agent Service Assistance Platform

Sahulat AI Concierge is an intelligent service assistance platform designed to simplify everyday service discovery and support. It uses **LangGraph** to coordinate specialized AI agents that help users discover home services, healthcare providers, and policy information through a unified interface.

## 🚀 Key Features

- **Multi-Agent Architecture:** Specialized agents for Home Services, Healthcare, and Policy & Support.
- **Smart Service Discovery:** Automatically identifies service names and locations from user messages.
- **Provider Search:** Searches providers using the original Sahulat dataset.
- **Availability Checking:** Displays available provider dates and time slots.
- **Booking Management:** Supports booking creation and cancellation with confirmation checks.
- **Smart Wallet:** Simulated payments with session spending limits.
- **Policy Assistance:** Retrieves information from Sahulat policies and FAQs.
- **Conversation History:** Stores chat history using SQLite.
- **Agent Activity:** Supports system activity logging and transparency.

## 🧠 Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| LangGraph | Agent orchestration |
| FastAPI | Backend API |
| Pandas | Dataset processing |
| SQLite | Persistent local storage |
| HTML | Frontend structure |
| CSS | Frontend styling |
| JavaScript | Frontend interactions |

## 🏗️ System Architecture

1. User interacts with the Sahulat frontend.
2. FastAPI receives the request.
3. LangGraph orchestrator identifies the request intent.
4. The appropriate specialist agent is selected.
5. Agents retrieve information using dataset-backed tools.
6. Booking and wallet operations use validation and confirmation checks.
7. Results are returned to the frontend.

## 📁 Project Structure

```text
SAHULAT_AI_CONCIERGE/
│
├── agents/
│   ├── __init__.py
│   ├── orchestrator.py
│   ├── home_service_agents.py
│   ├── health_agent.py
│   └── policy_agent.py
│
├── database/
│   └── database.py
│
├── tools/
│   ├── provider_tools.py
│   ├── booking_tools.py
│   ├── wallet_tools.py
│   └── policy_tools.py
│
├── data/
│   └── Sahulat_Data_Pack/
│       └── clean/
│
├── static/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd SAHULAT_AI_CONCIERGE
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
uvicorn main:app --reload
```

### 6. Open the application

Frontend:

http://127.0.0.1:8000

API Documentation:

http://127.0.0.1:8000/docs

## 🔐 Safety and Validation

- Booking requires explicit user confirmation.
- Only verified providers are eligible for booking.
- Provider availability is checked before booking.
- Duplicate active bookings for the same provider slot are prevented.
- Payment requires explicit confirmation.
- Session spending is limited.
- Sensitive personal information should not be included in activity logs.

**Note:** Wallet transactions are simulated and do not transfer real money.

## 📊 Dataset

The project uses the provided Sahulat dataset, including:

- Customers
- Providers
- Services
- Provider availability
- Bookings
- Payments
- Reviews
- Sahulat policies and FAQs

## 🧪 Testing

The project includes functional testing for:

- Policy information retrieval
- Home service provider discovery
- Healthcare provider discovery
- Automatic service and area extraction
- Booking validation
- Provider verification
- Payment confirmation
- Spending limit enforcement

## 🌐 Deployment

The planned deployment platform is **Vercel**. Persistent application data will require a suitable hosted database rather than relying on a serverless local SQLite file.

## 🎯 Project Objective

To develop a user-friendly, intelligent, and reliable multi-agent service concierge that simplifies access to everyday services through automated request routing, provider discovery, and controlled booking and payment workflows.

## 👩‍💻 Project Information

**Project:** Sahulat AI Concierge  
**Category:** Multi-Agent AI Application  
**Framework:** LangGraph + FastAPI  
**Development Focus:** AI Agents, Automation, Service Discovery, and Workflow Management

---

*Developed as part of the FemHack Project Challenge.*