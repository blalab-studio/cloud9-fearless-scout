# Cloud9 Fearless Scout

**League of Legends Macro Scouting & Hard Fearless Draft Coach Workbench**  
Built for the **Cloud9 x JetBrains Hackathon 2026** (Category 2: LoL Macro Scouting & Fearless Draft + Best AI-Powered Workflow Story).

**Powered by GRID** • MIT Licensed • Zero-Login Public Web App

---

## Live Hosted Demo (Zero Login)
- **Public Direct URL:** https://blablastudio-cloud9-fearless-scout.static.hf.space/index.html
- **Hugging Face Space:** https://huggingface.co/spaces/blablastudio/cloud9-fearless-scout *(zero-sleep Static Space, active through Feb 3, 2027)*
- **Demo Video (< 3:00):** https://youtu.be/TDqwwXmeomA *(2:38 Public YouTube Demo — see [DEMO_SCRIPT.md](DEMO_SCRIPT.md))*
- **AI Workflow Story ($1,000 Bonus):** See [AI_SHOWCASE.md](AI_SHOWCASE.md)

---

## Key Capabilities
1. **Official 2-Stage GRID GraphQL Pipeline (`grid_client.py`)**
   - **Stage 1 — Central Data API** (`https://api-op.grid.gg/central-data/graphql`): discovers League of Legends (`titleId: 3`) pro series, teams, and tournaments.
   - **Stage 2 — Live Data Feed Series State API** (`https://api-op.grid.gg/live-data-feed/series-state/graphql`): retrieves per-game draft actions (picks/bans), gold differentials, and objective control telemetry.
   - **Zero-Failure Offline Resilience:** Reads `GRID_API_KEY` solely from environment variables (`os.getenv("GRID_API_KEY")`). When unset or unreachable, automatically falls back to a deterministic **Cloud9 Kia vs Team Liquid Honda Bo5 Fearless Draft** fixture (`Games 1–3` completed, entering `Game 4` with 30 globally locked champions).
2. **Hard Fearless Draft Engine (`draft_engine.py`)**
   - Strictly enforces global champion lockouts across Games 1–5 (zero previously picked champions can be drafted or recommended).
   - Computes per-player **Champion Pool Stress Index (CPSI)** to pinpoint opponent comfort-pool pinches in Phase 1 bans.
   - Evaluates damage-profile balance (AD/AP/Hybrid), teamfight synergy, direct lane/skirmish counters, and projected win-probability deltas.
3. **Zero-Login War-Room Dashboard (`app_dashboard.html` + `server.py`)**
   - Instant single-page coaching UI served at `/` with REST APIs (`/api/health`, `/api/series`, `/api/series/{id}/scouting`, `/api/fearless/simulate`).
   - Built with pure HTML/CSS/JS and zero unlicensed third-party art or audio assets.

---

## Quickstart (Local)

```bash
cd cloud9_fearless_scout
uv venv .venv && .venv\Scripts\activate   # or: source .venv/bin/activate
uv pip install -r requirements.txt

# Optional: enable live GRID 2-stage GraphQL mode (otherwise runs offline Bo5 fixture)
# export GRID_API_KEY="your-key-here"

uvicorn cloud9_fearless_scout.server:app --host 0.0.0.0 --port 8000 --reload
```

Open `http://localhost:8000/` in your browser.

## Running Tests

```bash
pytest -v cloud9_fearless_scout/tests/
```

---

## Attribution & Legal Disclaimer

**Powered by GRID** — Esports data integration designed for the official GRID Central Data and Live Data Feed Series State GraphQL APIs.

Cloud9 Fearless Scout isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.

