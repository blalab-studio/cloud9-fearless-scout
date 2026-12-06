# Cloud9 Fearless Scout (v3 Pro-Coach)

**League of Legends Macro Scouting, Real-Time Win-Prob Engine & Hard Fearless Lockout Forecaster**  
Built for the **Cloud9 x JetBrains Hackathon 2026** (Category 2: LoL Macro Scouting & Fearless Draft + Best AI-Powered Workflow Story).

**Powered by GRID** • MIT Licensed • Zero-Login Public Web App

---

## Live Hosted Demo & Official Links
- **Public Direct URL (Zero Login, Zero Cold Start):** https://blablastudio-cloud9-fearless-scout.static.hf.space/index.html
- **Hugging Face Space:** https://huggingface.co/spaces/blablastudio/cloud9-fearless-scout
- **GitHub Source Code:** https://github.com/blalab-studio/cloud9-fearless-scout
- **Demo Video (2:38):** https://youtu.be/TDqwwXmeomA *(see [DEMO_SCRIPT.md](DEMO_SCRIPT.md))*
- **AI Workflow Story ($1,000 Bonus):** See [AI_SHOWCASE.md](AI_SHOWCASE.md)

---

## Key Capabilities (v3 Pro-Coach)
1. **Official 2-Stage GRID GraphQL Pipeline (`grid_client.py`)** — Central Data (`api-op.grid.gg/central-data/graphql`) + Series State (`api-op.grid.gg/live-data-feed/series-state/graphql`), with seamless offline fallback across 5 Pro Bo5 series (including Game 5 Silver Scrapes with 40 globally locked champions).
2. **Real-Time Draft Win-Probability & Comp-Archetype Engine (`draft_engine.py`)** — Blue vs Red win probability, Comp Archetype Tags, AD/AP/Hybrid Damage Profile, 6-axis Comp Radar (Early/Scaling/Engage/Peel/Waveclear/Synergy), and Lane Matchup Edges.
3. **Next-Game Hard-Fearless Lockout Forecaster ("What-If Stress Test")** — simulates locking Game N picks into Game N+1, computes per-team role attrition risk (`LOW / MEDIUM / CRITICAL`), and recommends Phase-1 pinch bans.
4. **1-Click Export Coach Tactical Brief (`.md` + Printable HTML)** — instant Markdown download, clipboard copy, printable HTML view, and FastAPI `POST /api/fearless/brief` endpoint.

---

## Quickstart & Tests

```bash
pip install -r requirements.txt
uvicorn cloud9_fearless_scout.server:app --host 0.0.0.0 --port 8000 --reload
pytest -v
```

---

## Attribution & Legal Disclaimer

**Powered by GRID** — Esports data integration designed for the official GRID Central Data and Live Data Feed Series State GraphQL APIs.

Cloud9 Fearless Scout isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.
