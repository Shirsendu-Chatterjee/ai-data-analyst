from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from jinja2 import Environment, FileSystemLoader, select_autoescape

from agent.graph import DataAnalystAgent


def create_app() -> FastAPI:
    app = FastAPI()
    templates_dir = Path(__file__).parent / "templates"
    env = Environment(
        loader=FileSystemLoader(str(templates_dir)),
        autoescape=select_autoescape(["html", "xml"]),
        cache_size=0,
    )
    templates = Jinja2Templates(env=env)
    agent = DataAnalystAgent()

    app.mount("/static", StaticFiles(directory=str(Path(__file__).parent / "static")), name="static")

    @app.get("/", response_class=HTMLResponse)
    async def home(request: Request):
        return templates.TemplateResponse(
            request,
            "dashboard.html",
            {
                "state": agent.agent_state,
                "phase": agent.agent_state.current_phase,
                "charts": agent.agent_state.charts,
            },
        )

    @app.post("/phase1", response_class=HTMLResponse)
    async def phase1(request: Request, dataset_path: str = Form(...)):
        agent.process_dataset(dataset_path)
        return templates.TemplateResponse(
            request,
            "dashboard.html",
            {
                "state": agent.agent_state,
                "phase": agent.agent_state.current_phase,
                "charts": agent.agent_state.charts,
            },
        )

    @app.get("/phase2", response_class=HTMLResponse)
    async def phase2(request: Request):
        agent.transition_to_chat()
        return templates.TemplateResponse(
            request,
            "chat.html",
            {"state": agent.agent_state},
        )

    @app.post("/chat", response_class=HTMLResponse)
    async def chat(request: Request, question: str = Form(...)):
        answer = agent.answer_question(question)
        return templates.TemplateResponse(
            request,
            "chat.html",
            {"state": agent.agent_state, "answer": answer},
        )

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok", "phase": agent.agent_state.current_phase}

    return app
