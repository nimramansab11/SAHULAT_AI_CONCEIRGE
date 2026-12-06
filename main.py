
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pathlib import Path
import uuid

from agents.orchestrator import run_sahulat_agent
from database.database import init_db, save_message, get_history, log_event

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Sahulat AI Concierge",
    description="LangGraph-powered multi-agent Sahulat assistant",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = BASE_DIR / "static"

app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None
    service_name: str | None = None
    area: str | None = None


@app.on_event("startup")
def startup():
    if not os.getenv("VERCEL"):
        init_db()


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/chat")
def chat(request: ChatRequest):
    session_id = request.session_id or str(uuid.uuid4())

    save_message(session_id, "user", request.message)

    try:
        result = run_sahulat_agent(
            user_message=request.message,
            service_name=request.service_name,
            area=request.area
        )

        response = result.get("result", {})

        save_message(
            session_id,
            "assistant",
            str(response)
        )

        log_event(
            session_id,
            "agent_request",
            result.get("intent", "unknown"),
            "success",
            "Request processed"
        )

        return {
            "success": True,
            "session_id": session_id,
            "intent": result.get("intent"),
            "response": response
        }

    except Exception:
        log_event(
            session_id,
            "agent_request",
            "orchestrator",
            "error",
            "Request processing failed"
        )

        return {
            "success": False,
            "session_id": session_id,
            "response": {
                "message": "Sorry, something went wrong. Please try again."
            }
        }


@app.get("/history/{session_id}")
def conversation_history(session_id: str):
    return {
        "session_id": session_id,
        "history": get_history(session_id)
    }
