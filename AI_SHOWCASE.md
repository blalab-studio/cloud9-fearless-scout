# AI Showcase — Best AI-Powered Workflow Story ($1,000 Bonus)

**Project:** Cloud9 Fearless Scout  
**Team / Author:** `blalab-studio`  
**Track:** Category 2 (LoL Macro Scouting & Fearless Draft) + **Best AI-Powered Workflow Story**

---

## 1. How We Engineered With JetBrains IDE + Junie

Building a tournament-ready esports draft workbench under hackathon time pressure has three classic failure modes:
1. **Silent rule regressions** (recommending a champion already locked out in Games 1–3 of a Hard Fearless Bo5).
2. **Brittle external API demos** (a live dashboard crashing when judges open it without a private `GRID_API_KEY`).
3. **Compliance misses** (missing verbatim Riot Games legal disclaimers, missing GRID attribution, or accidental leaked keys).

To eliminate all three systematically, we anchored our JetBrains IDE + **Junie** workflow around a single source of truth: **[`.junie/guidelines.md`](.junie/guidelines.md)**.

### Workflow Loop Inside JetBrains IDE
1. **Contract-First Specification (`.junie/guidelines.md`):** Before generating application code, we encoded the exact module boundaries (`fixtures.py`, `grid_client.py`, `draft_engine.py`, `server.py`), the two-stage GRID GraphQL endpoints (`central-data` -> `series-state`), the Hard Fearless lockout invariant, and verbatim Riot legal rules inside `.junie/guidelines.md`.
2. **Test-Driven Generation with Junie:** Using PyCharm / IntelliJ + Junie, we paired every core module with automated `pytest` assertions:
   - Mocked HTTP transport tests (`httpx.MockTransport`) validating both Stage 1 (`allSeries`) and Stage 2 (`seriesState`) GRID GraphQL requests and headers.
   - Property checks ensuring **zero** locked or banned champions ever appear in simulator recommendations and that illegal repeats raise explicit `FEARLESS_LOCKOUT_VIOLATION` flags.
   - Compliance guardrails scanning `app_dashboard.html` and `README.md` for the exact verbatim Riot Games legal boilerplate, `"Powered by GRID"` attribution, and zero unlicensed Riot CDN/audio links.
3. **Rapid Iteration & Refactoring in IDE:** JetBrains' integrated test runner, Git diff review, and Junie task execution let us iterate from initial backend schema to a zero-login responsive dashboard and Docker/Render/Fly.io deployment blueprints with 100% test pass rate.

---

## 2. Concrete Evidence & Diffs

### Automated Verification Output
Run locally in PyCharm terminal (`pytest -v cloud9_fearless_scout/tests/`):
- **GRID 2-Stage Mock & Fallback Tests:** Verified Stage 1 + Stage 2 GraphQL queries, `x-api-key` header injection from env, and graceful degradation to `offline_fixture` on network error or missing key.
- **Hard Fearless Invariant Tests:** Verified 30 locked champions extracted from Games 1–3 (`Cloud9 Kia vs Team Liquid Honda`), violation detection when repeating a Game 1 pick, and zero overlap between `recommendations` and `locked_champions | current_bans`.
- **Red-Team Compliance Tests:** Verified verbatim Riot Games legal notice in `app_dashboard.html` and `README.md`, `"Powered by GRID"` attribution, and zero `ddragon` / `riotgames.com` / `.mp3` asset leaks.

### Key Architectural Diff Highlights
- Added `.junie/guidelines.md` encoding domain invariants and mandatory verification commands.
- Separated `grid_client.py` (pure async 2-stage GraphQL transport + normalization) from `draft_engine.py` (deterministic pure-Python scoring & CPSI engine), making the core coaching math 100% testable offline.
- Added `Dockerfile`, `render.yaml`, and `fly.toml` so judges can test the live web app with zero login through February 3, 2027.

---

## 3. Live Demo & Repository Links

- **Live Zero-Login Static Space:** https://blablastudio-cloud9-fearless-scout.static.hf.space/index.html
- **Public GitHub Repository:** https://github.com/blalab-studio/cloud9-fearless-scout
- **Public 2:38 Demo Video:** https://youtu.be/TDqwwXmeomA
- **Live War-Room Screenshot:** `cloud9_fearless_scout/docs/screenshots/03_live_dashboard_warroom.png`
- **Automated Test Suite:** `8/8 pytest` passing (`pytest -v cloud9_fearless_scout/tests/`)
