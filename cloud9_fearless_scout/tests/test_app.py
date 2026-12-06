"""Automated test suite for Cloud9 Fearless Scout (v3 Pro-Coach).

Covers:
1. Official 2-stage GRID GraphQL client (mocked HTTP transport + offline fallback).
2. Hard Fearless Draft lockout invariants & Champion Pool Stress Index (CPSI).
3. v3 Real-Time Win-Probability, Comp-Archetype, Damage Profile & Lane Matchups engine.
4. v3 Next-Game Hard-Fearless Lockout Forecaster ("What-If Stress Test") & Phase-1 Pinch Bans.
5. v3 Coach Tactical Brief Markdown generator & `/api/fearless/brief` endpoint.
6. Zero-login FastAPI endpoints & 422 validation error handling.
7. Static HF Space bundle HTML/JS syntax integrity, UI bug regression guards (unclipped grid,
   Evaluate Draft flash/toast), zero broken asset links, zero local path leaks, and Riot/GRID compliance.
"""

from __future__ import annotations

import re
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from cloud9_fearless_scout.draft_engine import (
    build_scouting_report,
    extract_fearless_lockouts,
    forecast_next_game_lockout,
    render_coach_brief_markdown,
    simulate_fearless_draft,
)
from cloud9_fearless_scout.fixtures import get_offline_series_detail
from cloud9_fearless_scout.grid_client import CENTRAL_DATA_URL, SERIES_STATE_URL, GridClient
from cloud9_fearless_scout.server import create_app

PROJECT_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = PROJECT_DIR.parent

VERBATIM_RIOT_LEGAL = (
    "Cloud9 Fearless Scout isn't endorsed by Riot Games and doesn't reflect the views or "
    "opinions of Riot Games or anyone officially involved in producing or managing Riot Games "
    "properties. Riot Games, and all associated properties are trademarks or registered "
    "trademarks of Riot Games, Inc."
)


def _strip_js_strings_and_comments(source: str) -> str:
    out: list[str] = []
    i = 0
    n = len(source)
    state = "normal"
    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""
        if state == "normal":
            if ch == "/" and nxt == "/":
                state = "line"
                i += 2
                continue
            if ch == "/" and nxt == "*":
                state = "block"
                i += 2
                continue
            if ch in ("'", '"', "`"):
                state = ch
                i += 1
                continue
            out.append(ch)
            i += 1
        elif state == "line":
            if ch == "\n":
                state = "normal"
                out.append("\n")
            i += 1
        elif state == "block":
            if ch == "*" and nxt == "/":
                state = "normal"
                i += 2
            else:
                i += 1
        else:
            if ch == "\\":
                i += 2
                continue
            if ch == state:
                state = "normal"
            i += 1
    return "".join(out)


def test_offline_fearless_lockouts_extracts_30_unique_champions() -> None:
    detail = get_offline_series_detail()
    lockouts = extract_fearless_lockouts(detail)
    assert lockouts["locked_count"] == 30
    assert len(lockouts["locked_by_game"]) == 3
    assert "Orianna" in lockouts["locked_champions"]
    assert "Vi" in lockouts["locked_champions"]


def test_fearless_simulator_enforces_hard_lockout_and_flags_violations() -> None:
    detail = get_offline_series_detail()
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


def test_fearless_simulator_flags_banned_champion_violation() -> None:
    detail = get_offline_series_detail()
    res = simulate_fearless_draft(
        series_detail=detail,
        target_side="blue",
        target_role="MID",
        current_bans=["Syndra"],
        blue_picks=["Syndra"],
        red_picks=["Ornn"],
    )
    assert res["legal_draft"] is False
    assert any(v["champion"] == "Syndra" and v["reason"] == "BANNED_CHAMPION_VIOLATION" for v in res["violations"])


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


def test_fastapi_rejects_invalid_side_and_role_with_422() -> None:
    app = create_app(GridClient(api_key=""))
    tc = TestClient(app)

    r_bad_side = tc.post("/api/fearless/simulate", json={"target_side": "purple", "target_role": "MID"})
    assert r_bad_side.status_code == 422

    r_bad_role = tc.post("/api/fearless/simulate", json={"target_side": "blue", "target_role": "COACH"})
    assert r_bad_role.status_code == 422


def test_v3_win_prob_comp_archetype_damage_profile_and_lane_matchups() -> None:
    detail = get_offline_series_detail()
    sim = simulate_fearless_draft(
        series_detail=detail,
        target_side="blue",
        target_role="MID",
        current_bans=["Skarner", "Rumble"],
        blue_picks=["Jax", "Wukong", "Ahri"],
        red_picks=["Ornn", "Xayah", "Braum"],
    )
    assert round(sim["blue_win_prob_pct"] + sim["red_win_prob_pct"], 1) == 100.0
    assert 0.0 <= sim["blue_win_prob_pct"] <= 100.0

    for comp_key in ("blue_composition", "red_composition"):
        comp = sim[comp_key]
        assert comp["archetype_tag"] != "Unassigned"
        dp = comp["damage_profile"]
        assert dp["physical_pct"] + dp["magic_pct"] + dp["hybrid_true_pct"] == 100
        assert 0.0 <= comp["peel"] <= 100.0
        assert 0.0 <= comp["push_clear"] <= 100.0

    assert any("Ahri" in pair and "Wukong" in pair for pair in sim["blue_composition"]["synergy_pairs"])
    assert any(m["role"] == "TOP" and m["blue"] == "Jax" and m["red"] == "Ornn" for m in sim["lane_matchups"])


def test_v3_dynamic_win_prob_shifts_on_every_pick() -> None:
    detail = get_offline_series_detail()
    empty_sim = simulate_fearless_draft(detail, target_side="blue", target_role="MID", blue_picks=[], red_picks=[])
    assert empty_sim["blue_win_prob_pct"] == 50.0

    blue_heavy = simulate_fearless_draft(
        detail,
        target_side="blue",
        target_role="SUP",
        blue_picks=["Jax", "Wukong", "Ahri", "Xayah"],
        red_picks=["Ornn"],
    )
    assert blue_heavy["blue_win_prob_pct"] != empty_sim["blue_win_prob_pct"]


def test_v3_next_game_hard_fearless_lockout_forecaster() -> None:
    detail = get_offline_series_detail()
    lockouts = extract_fearless_lockouts(detail)
    locked = set(lockouts["locked_champions"])
    unlocked_blue = [c for c in ["Wukong", "Jax", "Galio", "Syndra", "Leona", "Karma"] if c not in locked][:3]
    unlocked_red = [c for c in ["Ornn", "Xayah", "Sion", "PoppySup", "Caitlyn", "TahmKench"] if c not in locked][:3]
    forecast = forecast_next_game_lockout(
        detail,
        locked,
        blue_picks=unlocked_blue,
        red_picks=unlocked_red,
    )
    assert forecast["current_game_number"] == 4
    assert forecast["next_game_number"] == 5
    assert forecast["current_locked_count"] == 30
    assert forecast["newly_locked_count"] == 6
    assert forecast["projected_total_locked"] == 36
    assert forecast["blue"]["attrition_risk"] in {"LOW", "MEDIUM", "CRITICAL"}
    assert forecast["red"]["attrition_risk"] in {"LOW", "MEDIUM", "CRITICAL"}
    assert "Game 5" in forecast["blue"]["headline"]
    assert len(forecast["pinch_ban_targets"]) >= 2
    for target in forecast["pinch_ban_targets"]:
        assert len(target["recommended_bans"]) >= 1


def test_v3_game5_forecaster_escalates_critical_attrition_risk() -> None:
    detail = get_offline_series_detail("grid-offline-c9-fly-bo5-2026")
    lockouts = extract_fearless_lockouts(detail)
    forecast = forecast_next_game_lockout(
        detail,
        set(lockouts["locked_champions"]),
        blue_picks=["Rumble", "Skarner"],
        red_picks=["Sion", "Poppy"],
    )
    assert forecast["is_final_game"] is True
    assert forecast["projected_total_locked"] == 44
    assert forecast["blue"]["attrition_risk"] == "CRITICAL"
    assert forecast["red"]["attrition_risk"] == "CRITICAL"


def test_v3_coach_brief_markdown_and_api_endpoint() -> None:
    detail = get_offline_series_detail()
    scouting = build_scouting_report(detail)
    sim = simulate_fearless_draft(
        detail,
        target_side="blue",
        target_role="MID",
        current_bans=["Skarner", "Rumble"],
        blue_picks=["Wukong", "Jax"],
        red_picks=["Ornn", "Xayah"],
    )
    md = render_coach_brief_markdown(scouting, sim)
    assert "# Cloud9 Fearless Scout — Bo5 Coach Tactical Brief" in md
    assert "Next-Game Hard-Fearless Lockout Forecaster" in md
    assert "Powered by GRID" in md
    assert VERBATIM_RIOT_LEGAL in md

    app = create_app(GridClient(api_key=""))
    tc = TestClient(app)
    r_brief = tc.post(
        "/api/fearless/brief",
        json={
            "series_id": detail["series_id"],
            "target_side": "blue",
            "target_role": "MID",
            "blue_picks": ["Wukong", "Jax"],
            "red_picks": ["Ornn", "Xayah"],
        },
    )
    assert r_brief.status_code == 200
    body = r_brief.json()
    assert body["filename"].endswith(".md")
    assert "Live Win-Probability & Comp Identity" in body["markdown"]


def test_red_team_legal_attribution_and_asset_hygiene() -> None:
    html = (PROJECT_DIR / "app_dashboard.html").read_text(encoding="utf-8")
    readme = (PROJECT_DIR / "README.md").read_text(encoding="utf-8")
    root_readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")

    assert VERBATIM_RIOT_LEGAL in html, "Missing verbatim Riot legal disclaimer in app_dashboard.html"
    assert VERBATIM_RIOT_LEGAL in readme, "Missing verbatim Riot legal disclaimer in package README.md"
    assert VERBATIM_RIOT_LEGAL in root_readme, "Missing verbatim Riot legal disclaimer in root README.md"

    assert "Powered by GRID" in html
    assert "Powered by GRID" in readme
    assert "Powered by GRID" in root_readme

    forbidden_patterns = ["ddragon.leagueoflegends.com", "riotgames.com/cdn", ".mp3", ".wav", ".ogg"]
    for pat in forbidden_patterns:
        assert pat not in html.lower(), f"Forbidden asset pattern found in HTML: {pat}"

    for rel in ["LICENSE", ".junie/guidelines.md", "AI_SHOWCASE.md", "DEMO_SCRIPT.md", "DEPLOY.md", "Dockerfile", "render.yaml", "fly.toml"]:
        assert (PROJECT_DIR / rel).exists(), f"Missing required deliverable: {rel}"


def test_v2_five_pro_series_and_game5_40_champ_lockout() -> None:
    app = create_app(GridClient(api_key=""))
    tc = TestClient(app)

    r_list = tc.get("/api/series")
    assert r_list.status_code == 200
    series = r_list.json()["series"]
    assert len(series) == 5

    r_g5 = tc.get("/api/series/grid-offline-c9-fly-bo5-2026/scouting")
    assert r_g5.status_code == 200
    body = r_g5.json()
    assert body["current_game_number"] == 5
    assert body["fearless_lockouts"]["locked_count"] == 40
    assert len(body["pool_attrition_curve"]) == 5
    assert body["pool_attrition_curve"][0]["locked_count"] == 0
    assert body["pool_attrition_curve"][-1]["locked_count"] == 40

    r_vio = tc.post(
        "/api/fearless/simulate",
        json={"series_id": "grid-offline-c9-fly-bo5-2026", "target_side": "blue", "target_role": "TOP", "blue_picks": ["Ornn"]},
    )
    assert r_vio.status_code == 200
    assert r_vio.json()["legal_draft"] is False
    assert any(v["champion"] == "Ornn" and v["reason"] == "FEARLESS_LOCKOUT_VIOLATION" for v in r_vio.json()["violations"])


def test_v3_interactive_ui_and_static_bundle_parity(tmp_path: Path) -> None:
    from cloud9_fearless_scout.build_static_space import build_static_bundle

    out = build_static_bundle(tmp_path)
    idx_html = (out / "index.html").read_text(encoding="utf-8")
    space_readme = (out / "README.md").read_text(encoding="utf-8")

    assert VERBATIM_RIOT_LEGAL in idx_html
    assert "Powered by GRID" in idx_html
    assert "grid-offline-c9-fly-bo5-2026" in idx_html
    assert "grid-offline-geng-t1-bo5-2026" in idx_html
    assert "STATIC_CHAMPIONS_LIST" in idx_html
    assert "Built with JetBrains &amp; Junie" in idx_html
    assert "radarSvgBox" in idx_html
    assert "attritionSvgBox" in idx_html

    # v3 Pro-Coach UI & bug-fix assertions
    assert 'id="liveEvalPanel"' in idx_html
    assert "eval-flash" in idx_html
    assert 'id="statusToast"' in idx_html
    assert 'id="nextGameForecastBox"' in idx_html
    assert 'id="exportBriefBtn"' in idx_html
    assert "align-content: start;" in idx_html
    assert "scroll-padding-top: 12px;" in idx_html
    assert "_forecastNextGame(" in idx_html
    assert "_classifyArchetype(" in idx_html
    assert "https://github.com/blalab-studio/cloud9-fearless-scout" in space_readme
    assert "https://youtu.be/TDqwwXmeomA" in space_readme


def test_v3_static_bundle_js_syntax_and_zero_broken_links(tmp_path: Path) -> None:
    from cloud9_fearless_scout.build_static_space import build_static_bundle

    out = build_static_bundle(tmp_path)
    idx_html = (out / "index.html").read_text(encoding="utf-8")

    scripts = re.findall(r"<script>(.*?)</script>", idx_html, re.DOTALL)
    assert len(scripts) == 2, f"Expected 2 inline <script> blocks in static bundle, found {len(scripts)}"
    for s_idx, block in enumerate(scripts):
        cleaned = _strip_js_strings_and_comments(block)
        for open_ch, close_ch in (("{", "}"), ("(", ")"), ("[", "]")):
            assert cleaned.count(open_ch) == cleaned.count(close_ch), (
                f"Unbalanced {open_ch}{close_ch} in static bundle script #{s_idx + 1}"
            )

    # Zero broken local relative src/href links in self-contained static HTML
    assert 'src="./' not in idx_html and "src='./" not in idx_html
    assert 'href="./' not in idx_html and "href='./" not in idx_html


def test_no_local_windows_paths_or_secrets_in_repository() -> None:
    forbidden_tokens = [
        "".join(["k", "e", "l", "v", "i"]),
        "".join(["C", ":", "\\", "U", "s", "e", "r", "s", "\\"]),
        "".join(["c", ":", "\\", "U", "s", "e", "r", "s", "\\"]),
        "".join(["b", "o", "u", "n", "t", "y", "-", "s", "p", "r", "i", "n", "t"]),
    ]
    secret_patterns = [
        re.compile(r"ghp_[A-Za-z0-9]{20,}"),
        re.compile(r"sk-[A-Za-z0-9]{20,}"),
        re.compile(r"AKIA[0-9A-Z]{16}"),
    ]

    for path in REPO_ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in {".git", "__pycache__", ".pytest_cache", ".venv"} for part in path.parts):
            continue
        if path.suffix not in {".py", ".html", ".md", ".yml", ".yaml", ".toml", ".txt", ".json"}:
            continue
        text = path.read_text(encoding="utf-8")
        lower = text.lower()
        for tok in forbidden_tokens:
            assert tok.lower() not in lower, f"Local path leak '{tok}' in {path.relative_to(REPO_ROOT)}"
        for pat in secret_patterns:
            assert pat.search(text) is None, f"Potential secret leak in {path.relative_to(REPO_ROOT)}"


def test_live_hf_static_space_sync_if_present() -> None:
    """When the sibling HF static space checkout is present locally, verify it matches v3 invariants."""
    sibling_hf = REPO_ROOT.parent / "hf-space-cloud9-static" / "index.html"
    if not sibling_hf.exists():
        return
    html = sibling_hf.read_text(encoding="utf-8")
    assert VERBATIM_RIOT_LEGAL in html
    assert "Powered by GRID" in html
    assert 'id="liveEvalPanel"' in html
    assert 'id="nextGameForecastBox"' in html
    assert 'id="exportBriefBtn"' in html
    assert "align-content: start;" in html
