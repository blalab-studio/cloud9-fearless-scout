# Zero-Login Public Deployment Guide (Active Through Feb 3, 2027)

Judges for **Cloud9 x JetBrains Hackathon 2026** require a **live, zero-login public URL** kept online through **February 3, 2027**. Because `cloud9_fearless_scout` automatically falls back to the deterministic Cloud9 vs Team Liquid Bo5 Fearless Draft fixture when `GRID_API_KEY` is unset, the hosted app is 100% functional out of the box with zero credentials required.

---

## Option 1 (Fastest — 2 Minutes): Render Web Service
1. Push branch `feat/cloud9-fearless-scout` (or merge to a dedicated public hackathon submission repo with MIT `LICENSE` at root).
2. On https://dashboard.render.com -> **New + -> Blueprint** (or **Web Service** -> Docker):
   - Root / Docker Context: `cloud9_fearless_scout`
   - Dockerfile Path: `cloud9_fearless_scout/Dockerfile`
   - Health Check Path: `/api/health`
   - *(Optional)* Add `GRID_API_KEY` in Environment Variables (never commit to Git).
3. Verify zero-login access:
   - `GET https://<your-app>.onrender.com/` -> returns full War-Room Dashboard HTML
   - `GET https://<your-app>.onrender.com/api/health` -> `{"status":"ok","login_required":false,...}`

## Option 2 (Always-On, Zero Cold Starts): Fly.io
```bash
cd cloud9_fearless_scout
fly launch --copy-config --no-deploy
# Optional live GRID key: fly secrets set GRID_API_KEY="***"
fly deploy
```
`fly.toml` sets `auto_stop_machines = "off"` and `min_machines_running = 1` so judges never wait on cold starts.

## Option 3 (Free Zero-Sleep Alternative): Hugging Face Spaces (Docker)
1. Create a new **Docker Space** (Public, Blank template).
2. Set `app_port: 7860` in Space `README.md` YAML frontmatter and set env `PORT=7860` (our `Dockerfile` respects `${PORT:-8000}`).
3. Push `cloud9_fearless_scout/` contents to the Space repo.

## Pre-Submission Uptime Checklist (Through Feb 3, 2027)
- [ ] Public URL loads `/` in an incognito browser with **zero login prompt**.
- [ ] `/api/health` returns HTTP 200 and `"login_required": false`.
- [ ] Footer displays verbatim Riot Games legal disclaimer and `"Powered by GRID"`.
- [ ] Paste the live public URL into `README.md` and the Devpost submission form.
