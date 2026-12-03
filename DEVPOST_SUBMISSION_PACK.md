# Devpost Submission Pack — Cloud9 x JetBrains Hackathon 2026

> **Human Confirmation Gate:** Review every field below before submitting on https://cloud9.devpost.com/ (due Jan 12, 2027 11:00 AM PST).

---

## 1. Core Form Fields (Copy-Paste Ready)

- **Project Name:** `Cloud9 Fearless Scout`
- **Tagline (<= 140 chars):**  
  `Zero-login LoL macro scouting & Hard Fearless Draft coach workbench — 2-stage GRID GraphQL + Champion Pool Stress Index.`
- **Target Tracks / Prizes:**
  - **Category 2:** League of Legends Macro Scouting & Fearless Draft
  - **Bonus Prize:** Best AI-Powered Workflow Story (`$1,000`) — JetBrains IDE + Junie
- **Try It Out (Live Public Zero-Login URL, active through Feb 3, 2027):**  
  `https://blablastudio-cloud9-fearless-scout.static.hf.space/index.html`
- **Hosted Space Page:**  
  `https://huggingface.co/spaces/blablastudio/cloud9-fearless-scout`
- **Public Demo Video (< 3:00, exact length 2:38):**  
  `https://youtu.be/TDqwwXmeomA`
- **Public Repository URL:**  
  *(Recommended: push `cloud9_fearless_scout/` contents to a dedicated public GitHub repo `https://github.com/blalab-studio/cloud9-fearless-scout` with root MIT `LICENSE`, keeping `blalab-studio/bounty-sprint` private!)*
- **Built With:** `python`, `fastapi`, `graphql`, `grid-esports-api`, `httpx`, `pytest`, `docker`, `jetbrains`, `junie`, `huggingface-spaces`

---

## 2. Project Story (Copy-Paste Ready for Devpost Markdown Body)

### Inspiration
In League of Legends best-of-five **Hard Fearless Draft**, every champion picked by either team in earlier games is permanently locked out for the rest of the series. By Game 4, **30 champions are gone**, and coaching staffs have under 60 seconds between games to detect comfort-pool collapse, identify Phase 1 ban pinches, and avoid illegal repeat selections. We built **Cloud9 Fearless Scout** to turn multi-game series telemetry into instant, explainable coaching decisions.

### What It Does
1. **Official 2-Stage GRID GraphQL Pipeline (`grid_client.py`):**
   - **Stage 1 (`api-op.grid.gg/central-data/graphql`)** discovers LoL (`titleId: 3`) pro series and tournaments.
   - **Stage 2 (`api-op.grid.gg/live-data-feed/series-state/graphql`)** extracts per-game draft actions, net worth, and objective control telemetry.
   - Reads `GRID_API_KEY` solely from environment variables and degrades seamlessly to a deterministic **Cloud9 Kia vs Team Liquid Honda Bo5 Fearless Draft** fixture when no key is set—guaranteeing zero crashes for judges.
2. **Macro Scouting & Champion Pool Stress Index (CPSI):**
   - Surfaces series KPIs (`+1,047g` Avg GD@15, `72.2%` Voidgrub share, `66.7%` First Blood rate, `3.33` VPM) and generates coach callouts pinpointing opponent roles with depleted comfort pools.
3. **Interactive Hard Fearless Draft Simulator (`draft_engine.py`):**
   - Strictly enforces the 30-champion global lockout wall across Games 1–3, flags illegal repeat drafts (`FEARLESS_LOCKOUT_VIOLATION`), and ranks remaining legal picks by synergy, damage balance, player comfort, opponent denial, and projected win-probability delta.
4. **Zero-Login, Zero-Cold-Start Live Web App:**
   - Hosted live on Hugging Face Static Spaces (`https://blablastudio-cloud9-fearless-scout.static.hf.space/index.html`) alongside full Docker / Render / Fly.io deployment manifests for the FastAPI backend.

### How We Built It (Best AI-Powered Workflow Story — JetBrains & Junie)
We anchored the project around **`.junie/guidelines.md`** inside JetBrains IDE + Junie. Rather than ad-hoc prompting, we specified module boundaries, two-stage GRID GraphQL contracts, Hard Fearless invariants, and verbatim Riot legal requirements upfront and paired every invariant with automated `pytest` tests (`6/6` passing in `0.27s`, including `httpx.MockTransport` 2-stage GRID tests and automated legal/asset hygiene scans). See `AI_SHOWCASE.md` in the repository for detailed evidence and diffs.

### Attribution & Legal Disclaimer
**Powered by GRID.** MIT Licensed.

Cloud9 Fearless Scout isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.

---

## 3. Pre-Submit Final Red-Team Verification (ALL GREEN)
- [x] Verbatim Riot Games legal disclaimer in `app_dashboard.html` footer, `README.md`, YouTube description, and Devpost story.
- [x] `"Powered by GRID"` attribution visible in UI, `README.md`, and video.
- [x] Zero unlicensed Riot art/CDN links or copyrighted music.
- [x] Live zero-login public URL verified HTTP 200 (`https://blablastudio-cloud9-fearless-scout.static.hf.space/index.html`).
- [x] Public `< 3:00` YouTube demo published (`https://youtu.be/TDqwwXmeomA`, `2:38`).
- [x] MIT `LICENSE`, `.junie/guidelines.md`, `AI_SHOWCASE.md`, and `6/6 pytest` passing.
- [ ] *(Optional 2-minute boost for `$1,000` JetBrains bonus)* Capture 2 screenshots inside PyCharm/IntelliJ + Junie (`01_junie_guidelines_and_task.png`, `02_jetbrains_git_diff_and_pytest.png`) and publish clean standalone public GitHub repo `blalab-studio/cloud9-fearless-scout`.
