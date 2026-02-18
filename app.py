"""
AI Business Agent — FastAPI Application
A starter kit for building AI-powered agents for small businesses.
Uses Claude API for natural language understanding and response generation.
"""

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

load_dotenv()

app = FastAPI(title="AI Business Agent")
BASE_DIR = Path(__file__).resolve().parent

# CORS — allow widget requests from any website
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve widget files
if (BASE_DIR / "widget").exists():
    app.mount("/widget", StaticFiles(directory=BASE_DIR / "widget"), name="widget")


# --- Health Check ---

@app.get("/")
async def root():
    return {"service": "AI Business Agent", "status": "running"}


@app.get("/health")
async def health():
    return {"status": "ok"}


# --- Configuration ---

@app.get("/api/config")
async def get_config():
    """Get the business configuration."""
    from services.data_store import read_json
    config = read_json(BASE_DIR / "data" / "config.json")
    if not config:
        return JSONResponse(status_code=404, content={"detail": "No config found"})
    return config


@app.post("/api/config")
async def update_config(request: Request):
    """Update the business configuration."""
    from services.data_store import write_json
    data = await request.json()
    write_json(BASE_DIR / "data" / "config.json", data)
    return {"status": "ok"}


# --- Chat ---

@app.post("/api/chat")
async def chat(request: Request):
    """Chat endpoint with business context.
    Used by the embeddable widget and any client application.
    """
    from services.claude_chat import chat as claude_chat
    from services.data_store import read_json

    body = await request.json()
    message = body.get("message", "")
    history = body.get("history", [])

    if not message:
        return JSONResponse(status_code=400, content={"detail": "Message is required."})

    config = read_json(BASE_DIR / "data" / "config.json")
    if not config:
        return JSONResponse(status_code=400, content={"detail": "Business not configured."})

    try:
        response = claude_chat(message, history, config)
        return {"response": response}
    except ValueError as e:
        return JSONResponse(status_code=400, content={"detail": str(e)})
    except Exception as e:
        return JSONResponse(status_code=500, content={"detail": f"Chat error: {str(e)}"})


# --- Prompt Preview (debug) ---

@app.get("/api/prompt-preview")
async def prompt_preview():
    """Returns the fully assembled system prompt (for debugging)."""
    from services.claude_chat import assemble_system_prompt
    from services.data_store import read_json

    config = read_json(BASE_DIR / "data" / "config.json")
    if not config:
        return JSONResponse(status_code=404, content={"detail": "No config found"})

    prompt = assemble_system_prompt(config)
    return {
        "system_prompt": prompt,
        "char_count": len(prompt),
        "vertical": config.get("vertical", "unknown"),
        "tone": config.get("tone", "friendly"),
    }
