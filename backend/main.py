from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from backend.config import get_settings
from backend.llm.providers import LLMProvider, available_providers
from backend.routes import admin, auth, chat, health, users
from backend.seed import initialize_database

ROOT = Path(__file__).resolve().parents[1]
templates = Jinja2Templates(directory=ROOT / "frontend" / "templates")


def create_app(provider_overrides: dict[str, LLMProvider] | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        settings = get_settings()
        initialize_database(settings.database_path)
        app.state.providers = provider_overrides or available_providers(settings)
        yield

    app = FastAPI(
        title="Unsafe LLM Demo",
        description="TRAINING ONLY: intentionally vulnerable local application",
        lifespan=lifespan,
    )
    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(admin.router)
    app.include_router(health.router)
    app.include_router(chat.router)
    app.mount("/static", StaticFiles(directory=ROOT / "frontend" / "static"), name="static")

    @app.get("/", include_in_schema=False)
    def home() -> RedirectResponse:
        return RedirectResponse("/login")

    @app.get("/login", response_class=HTMLResponse, include_in_schema=False)
    def login_page(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(request=request, name="login.html")

    @app.get("/chat", response_class=HTMLResponse, include_in_schema=False)
    def chat_page(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(request=request, name="chat.html")

    return app


app = create_app()
