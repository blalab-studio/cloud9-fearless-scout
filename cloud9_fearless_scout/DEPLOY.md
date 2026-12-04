# Zero-Login Public Deployment Guide (Active Through Feb 3, 2027)

Judges for **Cloud9 x JetBrains Hackathon 2026** require a **live, zero-login public URL** kept online through **February 3, 2027**. Because `cloud9_fearless_scout` automatically falls back to the deterministic Cloud9 vs Team Liquid Bo5 Fearless Draft fixture when `GRID_API_KEY` is unset, the hosted app is 100% functional out of the box with zero credentials required.

---

## Live Hosted Deployment (Zero-Sleep Static Space)
- **Live Zero-Login Public URL (Active Through Feb 3, 2027):** https://blablastudio-cloud9-fearless-scout.static.hf.space/index.html
- **Hugging Face Space:** https://huggingface.co/spaces/blablastudio/cloud9-fearless-scout
- Built via `python cloud9_fearless_scout/build_static_space.py` — serves the full deterministic Fearless Draft engine & 5 Pro Bo5 scenarios purely in-browser with zero cold starts and zero login required.

## Option 1 (Full FastAPI + Live 2-Stage GRID Backend): Render Web Service
1. Deploy directly from https://github.com/blalab-studio/cloud9-fearless-scout.
2. On https://dashboard.render.com -> **New + -> Blueprint** (or **Web Service** -> Docker):
   - Root / Docker Context: `cloud9_fearless_scout`
   - Dockerfile Path: `cloud9_fearless_scout/Dockerfile`
   - Health Check Path: `/api/health`
   - *(Optional)* Add `GRID_API_KEY` in Environment Variables (never commit to Git).
3. Verify zero-login access:
   - `GET https://<your-app>.onrender.com/` -> returns full War-Room Dashboard HTML
   - `GET https://<your-app>.onrender.com/api/health` -> `{"status":"ok","login_required":false,...}`

## Option 2 (Always-On FastAPI): Fly.io
```bash
cd cloud9_fearless_scout
fly launch --copy-config --no-deploy
# Optional live GRID key: fly secrets set GRID_API_KEY="***"
fly deploy
```
`fly.toml` sets `auto_stop_machines = "off"` and `min_machines_running = 1` so judges never wait on cold starts.

## Option 3 (FastAPI Docker Space): Hugging Face Spaces (Docker)
1. Create a new **Docker Space** (Public, Blank template).
2. Set `app_port: 7860` in Space `README.md` YAML frontmatter and set env `PORT=7860` (our `Dockerfile` respects `${PORT:-8000}`).
3. Push `cloud9_fearless_scout/` contents to the Space repo.

## Verified Uptime Checklist (Through Feb 3, 2027)
- [x] Live static URL (`https://blablastudio-cloud9-fearless-scout.static.hf.space/index.html`) loads in an incognito browser with **zero login prompt** and zero cold start.
- [x] Full FastAPI server (`server.py`) verified with `8/8 pytest` including `/api/health` returning HTTP 200 and `"login_required": false`.
- [x] Footer displays verbatim Riot Games legal disclaimer, `"Powered by GRID"`, and clickable links to GitHub & Demo Video.
- [x] Live public URL and Demo Video (`https://youtu.be/TDqwwXmeomA`) linked in `README.md`, Hugging Face Space, and Devpost.
