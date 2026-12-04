# Demo Video Script — Cloud9 Fearless Scout (Target Length: 2:45, Strictly < 3:00)

- **Hard Cap:** Strictly `< 3:00` (aim for **2:35–2:50**).
- **Audio Policy:** Voiceover only (or verified royalty-free background track — **zero** Riot Games music or sound effects).
- **Visual Policy:** Screen recording of the live hosted public URL + PyCharm / JetBrains Junie IDE (zero unlicensed Riot champion splash art).
- **Hosting:** Public or Unlisted YouTube video linked on Devpost.

---

## Shot-by-Shot Script (2:45 Total)

### [0:00 – 0:20] Hook: The Hard Fearless Draft Coaching Problem
- **Visual:** Open the live public URL (`https://blablastudio-cloud9-fearless-scout.static.hf.space/index.html`) in an incognito browser window showing zero login and instant load of the Cloud9 Fearless Scout dashboard.
- **Narration:**  
  *"In League of Legends Bo5 Hard Fearless Draft, every champion picked by either team is permanently locked out for the rest of the series. By Game 4, 30 champions are gone—and coaches have under 60 seconds between games to spot comfort-pool collapse and call Phase 1 bans. Meet Cloud9 Fearless Scout, built for Cloud9 x JetBrains Hackathon 2026."*

### [0:20 – 0:55] Architecture: Official 2-Stage GRID GraphQL + Zero-Failure Resilience
- **Visual:** Hover over the `"Powered by GRID"` badge and data-mode indicator; briefly flash `grid_client.py` in PyCharm showing `STAGE1_ALL_SERIES_QUERY` (`api-op.grid.gg/central-data/graphql`) and `STAGE2_SERIES_STATE_QUERY` (`api-op.grid.gg/live-data-feed/series-state/graphql`).
- **Narration:**  
  *"Under the hood, our FastAPI backend implements GRID's official two-stage GraphQL pipeline: Stage 1 discovers League of Legends series from Central Data, and Stage 2 pulls per-game drafts and objective telemetry from Series State. If a judge opens the app without a GRID API key, it degrades seamlessly into our deterministic Cloud9 Kia versus Team Liquid Bo5 Fearless fixture—so the war room never breaks."*

### [0:55 – 1:45] Live Demo: Macro Scouting, CPSI & Game 4 Fearless Simulation
- **Visual:**
  1. Scroll across the top Macro KPI cards (`+1047g` avg GD@15, `65.0%` Voidgrub share, `30` globally locked champions) and Coach Tactical Callouts.
  2. Point out the **Fearless Pool Stress Index (CPSI)** panel showing opponent comfort-pool exhaustion by role.
  3. Click **"Load C9 vs TL Game 4 Fearless Scenario"** -> click **"Run Fearless Simulation"** -> inspect the Top-5 ranked MID recommendations with projected win-probability delta, comfort match, opponent-pool denial, and teamfight synergy reasons.
  4. Quickly type a Game 1 locked champion (e.g., `Orianna`) into Blue Picks and re-run to demonstrate the **Hard Fearless Lockout Violation** detector turning red immediately.
- **Narration:**  
  *"Here we enter Game 4 with Cloud9 leading 2–1. Our scouting panel surfaces Cloud9's 65% Voidgrub share and flags Team Liquid's highest Champion Pool Stress Index roles for Phase 1 ban pinches. In the simulator, 30 champions from Games 1 through 3 are strictly locked out. When we evaluate Game 4 Mid-lane options alongside Wukong and Jax, the engine ranks legal picks by synergy, damage balance, comfort depth, and opponent denial—and immediately flags any illegal Fearless repeat."*

### [1:45 – 2:20] JetBrains & Junie AI-Powered Workflow Highlight ($1,000 Bonus Tie-In)
- **Visual:** Switch to PyCharm / IntelliJ with `.junie/guidelines.md` open beside `draft_engine.py` and the green `pytest -v` test runner output (all tests passing, including the automated Riot legal & GRID attribution checks).
- **Narration:**  
  *"We built and verified the entire workbench inside JetBrains IDE with Junie guided by `.junie/guidelines.md`. Junie enforced our hard Fearless invariants, mocked two-stage GRID GraphQL tests, and automated pre-submission Red-Team checks for Riot legal compliance and zero hardcoded secrets."*

### [2:20 – 2:45] Closing & Compliance
- **Visual:** Return to the live hosted dashboard, scroll cleanly to the footer showing `"Powered by GRID"` and the verbatim Riot Games disclaimer.
- **Narration:**  
  *"Cloud9 Fearless Scout is MIT-licensed, live with zero login required, and ready for real Bo5 draft prep. Try the public demo link in our Devpost submission—thanks for watching!"*
