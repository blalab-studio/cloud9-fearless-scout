# JetBrains Junie Project Guidelines — Cloud9 Fearless Scout

## Mission & Competition Scope
Cloud9 Fearless Scout is an esports coaching & scouting workbench built for **Cloud9 x JetBrains Hackathon 2026 (Category 2: League of Legends Macro Scouting & Fearless Draft)**.

## Architecture & Module Boundaries
- `fixtures.py`: Deterministic offline Cloud9 vs Team Liquid Bo5 Fearless Draft series fixture + champion taxonomy & tactical metadata. Must always load with zero external network calls so the public hosted demo never fails when `GRID_API_KEY` is unset.
- `grid_client.py`: Official 2-stage GRID GraphQL client:
  1. Stage 1 — Central Data API (`https://api-op.grid.gg/central-data/graphql`): discovers LoL series (`titleId: 3`), teams, and tournament metadata.
  2. Stage 2 — Live Data Feed Series State API (`https://api-op.grid.gg/live-data-feed/series-state/graphql`): retrieves per-game draft actions, team objectives, and player telemetry.
  - Authentication header `x-api-key` MUST be read exclusively from `os.getenv("GRID_API_KEY")`. Never log, commit, or embed credentials.
  - Any network timeout, HTTP error, or missing key MUST degrade gracefully to the offline Bo5 fixture and mark `data_source: "offline_fixture"` in responses.
- `draft_engine.py`: Pure-Python Fearless Draft engine & macro scouting analyzer:
  - **Hard Fearless Invariant**: Every champion picked by EITHER team in prior games (`1 .. current_game - 1`) is globally locked out of subsequent games in the series. Recommendations and draft validation MUST strictly enforce this lockout.
  - Computes **Champion Pool Stress Index (CPSI)** per role, early-game macro metrics (Gold@15, Voidgrub/Dragon/Baron conversion, jungle first-clear tempo), and win-probability deltas for top recommendations.
- `server.py`: Zero-login FastAPI application serving both REST endpoints (`/api/*`) and the single-page war-room dashboard (`app_dashboard.html` at `/`).
- `app_dashboard.html`: Self-contained responsive dashboard with zero external unlicensed Riot art/audio assets.

## Legal & Red-Team Compliance Invariants (NEVER REMOVE)
1. **Riot Games Legal Boilerplate (Verbatim)** MUST appear in both `app_dashboard.html` footer and `README.md`:
   > Cloud9 Fearless Scout isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.
2. **"Powered by GRID"** attribution MUST be displayed visibly in the UI and `README.md`.
3. Zero unlicensed Riot Games splash art, icons, CDN links (`ddragon.leagueoflegends.com`), or music tracks.
4. Zero login gates on the public deployment (`GET /` and `/api/*` work immediately for judges).

## Verification Commands
Run before every commit:
```bash
pytest -v tests/
```
All unit, API, GRID 2-stage mock, Fearless lockout, and legal compliance tests must pass.
