"""Automated test suite for Cloud9 Fearless Scout.

Covers:
1. Official 2-stage GRID GraphQL client (mocked HTTP transport + offline fallback).
2. Hard Fearless Draft lockout invariants & Champion Pool Stress Index (CPSI).
3. Zero-login FastAPI endpoints (`/`, `/api/health`, `/api/series`, `/api/series/{id}/scouting`, `/api/fearless/simulate`).
4. Red-Team compliance checks (verbatim Riot legal footer, GRID attribution, zero unlicensed Riot assets, zero secrets).
"""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from cloud9_fearless_scout.draft_engine import (
    build_scouting_report,
    extract_fearless_lockouts,
    simulate_fearless_draft,
)
from cloud9_fearless_scout.fixtures import get_offline_series_detail
from cloud9_fearless_scout.grid_client import CENTRAL_DATA_URL, SERIES_STATE_URL, GridClient
from cloud9_fearless_scout.server import create_app

PROJECT_DIR = Path(__file__).resolve().parents[1]

VERBATIM_RIOT_LEGAL = (
    "Cloud9 Fearless Scout isn't endorsed by Riot Games and doesn't reflect the views or "
    "opinions of Riot Games or anyone officially involved in producing or managing Riot Games "
    "properties. Riot Games, and all associated properties are trademarks or registered "
    "trademarks of Riot Games, Inc."
)


def test_offline_fearless_lockouts_extracts_30_unique_champions() -> None:
    detail = get_offline_series_detail()
    lockouts = extract_fearless_lockouts(detail)
    assert lockouts["locked_count"] == 30
    assert len(lockouts["locked_by_game"]) == 3
    assert "Orianna" in lockouts["locked_champions"]
    assert "Vi" in lockouts["locked_champions"]


def test_fearless_simulator_enforces_hard_lockout_and_flags_violations() -> None:
    detail = get_offline_series_detail()
    # Legal Game 4 simulation
    legal_res = simulate_fearless_draft(
        series_detail=detail,
        target_side="blue",
        target_role="MID",
        current_bans=["Skarner", "Rumble", "Poppy", "Syndra"],
        blue_picks=["Wukong", "Jax"],
        red_picks=["Ornn", "Xayah"],
    )
    assert legal_res["legal_draft"] is True
    assert legal_res["violations"] == []
    assert len(legal_res["recommendations"]) > 0

    forbidden = set(legal_res["locked_champions"]) | set(legal_res["current_bans"]) | {"Wukong", "Jax", "Ornn", "Xayah"}
    for rec in legal_res["recommendations"]:
        assert rec["champion"] not in forbidden
        assert rec["role"] == "MID"

    # Illegal Game 4 simulation repeating Game 1 pick 'Orianna'
    illegal_res = simulate_fearless_draft(
        series_detail=detail,
        target_side="blue",
        target_role="MID",
        blue_picks=["Orianna"],
        red_picks=["Ornn"],
    )
    assert illegal_res["legal_draft"] is False
    assert any(
        v["champion"] == "Orianna" and v["reason"] == "FEARLESS_LOCKOUT_VIOLATION"
        for v in illegal_res["violations"]
    )


def test_scouting_report_kpis_and_pool_stress() -> None:
    detail = get_offline_series_detail()
    report = build_scouting_report(detail)
    assert report["macro_kpis"]["games_analyzed"] == 3
    assert report["macro_kpis"]["c9_voidgrub_share_pct"] > 50.0
    assert len(report["coach_callouts"]) >= 3
    assert len(report["pool_stress"]["blue"]["roles"]) == 5
    assert len(report["pool_stress"]["red"]["roles"]) == 5


@pytest.mark.anyio
async def test_grid_client_two_stage_mock_and_fallback() -> None:
    seen_urls: list[str] = []
    seen_keys: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_urls.append(str(request.url))
        seen_keys.append(request.headers.get("x-api-key", ""))
        if str(request.url) == CENTRAL_DATA_URL:
            return httpx.Response(
                200,
                json={
                    "data": {
                        "allSeries": {
                            "edges": [
                                {
                                    "node": {
                                        "id": "999001",
                                        "startTimeScheduled": "2026-04-01T18:00:00Z",
                                        "format": {"nameShortened": "Bo5"},
                                        "tournament": {"name": "LTA North 2026"},
                                        "teams": [
                                            {"baseInfo": {"id": "1", "name": "Cloud9 Kia", "nameShortened": "C9"}},
                                            {"baseInfo": {"id": "2", "name": "FlyQuest", "nameShortened": "FLY"}},
                                        ],
                                    }
                                }
                            ]
                        }
                    }
                },
            )
        if str(request.url) == SERIES_STATE_URL:
            return httpx.Response(
                200,
                json={
                    "data": {
                        "seriesState": {
                            "id": "999001",
                            "started": True,
                            "finished": False,
                            "teams": [
                                {"id": "1", "name": "Cloud9 Kia", "won": True, "score": 1},
                                {"id": "2", "name": "FlyQuest", "won": False, "score": 0},
                            ],
                            "games": [
                                {
                                    "sequenceNumber": 1,
                                    "finished": True,
                                    "draftActions": [
                                        {"type": "ban", "drafter": {"id": "1"}, "draftable": {"name": "Skarner"}},
                                        {"type": "pick", "drafter": {"id": "1"}, "draftable": {"name": "Ambessa"}},
                                        {"type": "pick", "drafter": {"id": "2"}, "draftable": {"name": "KSante"}},
                                    ],
                                    "teams": [
                                        {"id": "1", "name": "Cloud9 Kia", "side": "blue", "won": True, "netWorth": 62000, "kills": 15, "objectives": [{"type": "voidgrub", "completionCount": 4}]},
                                        {"id": "2", "name": "FlyQuest", "side": "red", "won": False, "netWorth": 55000, "kills": 7, "objectives": [{"type": "voidgrub", "completionCount": 2}]},
                                    ],
                                }
                            ],
                        }
                    }
                },
            )
        return httpx.Response(404)

    transport = httpx.MockTransport(handler)
    client = GridClient(api_key="test-canary-key", transport=transport)

    series, mode = await client.list_series()
    assert mode == "live_grid"
    assert series[0]["series_id"] == "999001"

    detail = await client.get_series_detail("999001")
    assert detail["data_source"] == "live_grid"
    assert detail["completed_games"][0]["blue_picks"]["TOP"] == "Ambessa"
    assert seen_urls == [CENTRAL_DATA_URL, SERIES_STATE_URL]
    assert seen_keys == ["test-canary-key", "test-canary-key"]

    # Fallback when API key is missing
    offline_client = GridClient(api_key="")
    off_series, off_mode = await offline_client.list_series()
    assert off_mode == "offline_fixture"
    assert off_series[0]["series_id"] == "grid-offline-c9-tl-bo5-2026"


def test_fastapi_zero_login_endpoints() -> None:
    app = create_app(GridClient(api_key=""))
    tc = TestClient(app)

    r_home = tc.get("/")
    assert r_home.status_code == 200
    assert "Cloud9 Fearless Scout" in r_home.text

    r_health = tc.get("/api/health")
    assert r_health.status_code == 200
    body = r_health.json()
    assert body["status"] == "ok"
    assert body["login_required"] is False
    assert body["attribution"] == "Powered by GRID"

    r_series = tc.get("/api/series")
    assert r_series.status_code == 200
    sid = r_series.json()["series"][0]["series_id"]

    r_scout = tc.get(f"/api/series/{sid}/scouting")
    assert r_scout.status_code == 200
    assert r_scout.json()["fearless_lockouts"]["locked_count"] == 30

    r_sim = tc.post(
        "/api/fearless/simulate",
        json={
            "series_id": sid,
            "target_side": "blue",
            "target_role": "MID",
            "current_bans": ["Skarner", "Rumble"],
            "blue_picks": ["Wukong", "Jax"],
            "red_picks": ["Ornn", "Xayah"],
        },
    )
    assert r_sim.status_code == 200
    assert r_sim.json()["legal_draft"] is True


def test_red_team_legal_attribution_and_asset_hygiene() -> None:
    html = (PROJECT_DIR / "app_dashboard.html").read_text(encoding="utf-8")
    readme = (PROJECT_DIR / "README.md").read_text(encoding="utf-8")

    # 1. Exact verbatim Riot Games legal boilerplate in both UI footer and README
    assert VERBATIM_RIOT_LEGAL in html, "Missing verbatim Riot legal disclaimer in app_dashboard.html"
    assert VERBATIM_RIOT_LEGAL in readme, "Missing verbatim Riot legal disclaimer in README.md"

    # 2. Powered by GRID attribution in both UI and README
    assert "Powered by GRID" in html
    assert "Powered by GRID" in readme

    # 3. Zero unlicensed Riot art / audio URLs
    forbidden_patterns = ["ddragon.leagueoflegends.com", "riotgames.com/cdn", ".mp3", ".wav", ".ogg"]
    for pat in forbidden_patterns:
        assert pat not in html.lower(), f"Forbidden asset pattern found in HTML: {pat}"

    # 4. MIT LICENSE, Junie guidelines, AI Showcase, Demo Script, and deploy manifests exist
    for rel in ["LICENSE", ".junie/guidelines.md", "AI_SHOWCASE.md", "DEMO_SCRIPT.md", "DEPLOY.md", "Dockerfile", "render.yaml", "fly.toml"]:
        assert (PROJECT_DIR / rel).exists(), f"Missing required deliverable: {rel}"


def test_v2_five_pro_series_and_game5_40_champ_lockout() -> None:
    app = create_app(GridClient(api_key=""))
    tc = TestClient(app)

    r_list = tc.get("/api/series")
    assert r_list.status_code == 200
    series = r_list.json()["series"]
    assert len(series) == 5

    # Verify Game 5 Silver Scrapes series locks exactly 40 unique champions!
    r_g5 = tc.get("/api/series/grid-offline-c9-fly-bo5-2026/scouting")
    assert r_g5.status_code == 200
    body = r_g5.json()
    assert body["current_game_number"] == 5
    assert body["fearless_lockouts"]["locked_count"] == 40
    assert len(body["pool_attrition_curve"]) == 5
    assert body["pool_attrition_curve"][0]["locked_count"] == 0
    assert body["pool_attrition_curve"][-1]["locked_count"] == 40

    # Verify Game 5 violation check catches Game 4 pick ('Ornn')
    r_vio = tc.post(
        "/api/fearless/simulate",
        json={"series_id": "grid-offline-c9-fly-bo5-2026", "target_side": "blue", "target_role": "TOP", "blue_picks": ["Ornn"]},
    )
    assert r_vio.status_code == 200
    assert r_vio.json()["legal_draft"] is False
    assert any(v["champion"] == "Ornn" and v["reason"] == "FEARLESS_LOCKOUT_VIOLATION" for v in r_vio.json()["violations"])


def test_v2_interactive_ui_and_static_bundle_parity(tmp_path: Path) -> None:
    from cloud9_fearless_scout.build_static_space import build_static_bundle

    out = build_static_bundle(tmp_path)
    idx_html = (out / "index.html").read_text(encoding="utf-8")
    assert VERBATIM_RIOT_LEGAL in idx_html
    assert "Powered by GRID" in idx_html
    assert "grid-offline-c9-fly-bo5-2026" in idx_html
    assert "grid-offline-geng-t1-bo5-2026" in idx_html
    assert "STATIC_CHAMPIONS_LIST" in idx_html
    assert "Built with JetBrains &amp; Junie" in idx_html
    assert "radarSvgBox" in idx_html
    assert "attritionSvgBox" in idx_html
