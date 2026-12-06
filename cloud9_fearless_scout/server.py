"""FastAPI application for Cloud9 Fearless Scout (Zero-Login Public Web App)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from . import __version__
from .draft_engine import build_scouting_report, render_coach_brief_markdown, simulate_fearless_draft
from .fixtures import CHAMPION_META
from .grid_client import GridClient

BASE_DIR = Path(__file__).resolve().parent
DASHBOARD_PATH = BASE_DIR / "app_dashboard.html"


class FearlessSimulateRequest(BaseModel):
    series_id: str = Field(default="grid-offline-c9-tl-bo5-2026")
    target_side: str = Field(default="blue", description="'blue' or 'red'")
    target_role: str = Field(default="MID", description="TOP, JGL, MID, BOT, or SUP")
    current_bans: list[str] = Field(default_factory=list)
    blue_picks: list[str] = Field(default_factory=list)
    red_picks: list[str] = Field(default_factory=list)
    extra_prior_picks: list[str] = Field(default_factory=list)
    top_k: int = Field(default=5, ge=1, le=10)


def create_app(grid_client: GridClient | None = None) -> FastAPI:
    app = FastAPI(
        title="Cloud9 Fearless Scout",
        version=__version__,
        description="League of Legends Macro Scouting & Hard Fearless Draft Workbench — Powered by GRID",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    client = grid_client or GridClient()

    @app.get("/", response_class=HTMLResponse)
    async def index() -> HTMLResponse:
        if not DASHBOARD_PATH.exists():
            raise HTTPException(status_code=500, detail="Dashboard template missing")
        return HTMLResponse(content=DASHBOARD_PATH.read_text(encoding="utf-8"))

    @app.get("/api/health")
    async def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "service": "cloud9-fearless-scout",
            "version": __version__,
            "data_mode": "live_grid" if client.is_live_configured else "offline_fixture",
            "login_required": False,
            "attribution": "Powered by GRID",
        }

    @app.get("/api/champions")
    async def champions() -> dict[str, Any]:
        return {
            "count": len(CHAMPION_META),
            "champions": [
                {"name": name, **meta}
                for name, meta in sorted(CHAMPION_META.items(), key=lambda kv: (kv[1]["role"], kv[0]))
            ],
        }

    @app.get("/api/series")
    async def list_series() -> dict[str, Any]:
        items, mode = await client.list_series()
        return {"data_source": mode, "series": items}

    @app.get("/api/series/{series_id}/scouting")
    async def get_scouting(series_id: str) -> dict[str, Any]:
        detail = await client.get_series_detail(series_id)
        return build_scouting_report(detail)

    @app.post("/api/fearless/simulate")
    async def simulate(req: FearlessSimulateRequest) -> dict[str, Any]:
        detail = await client.get_series_detail(req.series_id)
        try:
            return simulate_fearless_draft(
                series_detail=detail,
                target_side=req.target_side,
                target_role=req.target_role,
                current_bans=req.current_bans,
                blue_picks=req.blue_picks,
                red_picks=req.red_picks,
                extra_prior_picks=req.extra_prior_picks,
                top_k=req.top_k,
            )
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.post("/api/fearless/brief")
    async def export_brief(req: FearlessSimulateRequest) -> dict[str, Any]:
        detail = await client.get_series_detail(req.series_id)
        scouting = build_scouting_report(detail)
        try:
            sim = simulate_fearless_draft(
                series_detail=detail,
                target_side=req.target_side,
                target_role=req.target_role,
                current_bans=req.current_bans,
                blue_picks=req.blue_picks,
                red_picks=req.red_picks,
                extra_prior_picks=req.extra_prior_picks,
                top_k=req.top_k,
            )
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        markdown = render_coach_brief_markdown(scouting, sim)
        return {
            "series_id": detail["series_id"],
            "filename": f"cloud9-fearless-brief-{detail['series_id']}-g{sim['game_number']}.md",
            "markdown": markdown,
        }

    return app


app = create_app()
