# Deployment (optional)

The app is one container (API + UI) on port 8000 with one SQLite file in `/data`. A live link is **optional** for the hackathon — local Docker is the primary path.

| Option | Notes |
|---|---|
| **Small VPS** (any provider) + Docker | `git clone`, `docker compose up -d --build`; put Caddy/nginx in front for HTTPS (needed for the microphone on non-localhost). Most control, cheap. |
| **Render / Railway / Fly.io** (Docker deploy) | Point at the repo's `Dockerfile`; **attach a persistent disk/volume mounted at `/data`** or data resets on redeploy. Free tiers may sleep or have no disk — fine for a demo, not for real shops. |
| **Shop laptop (LAN)** | Run Docker on one PC; other phones use `http://<pc-ip>:8000`. Microphone needs HTTPS on non-localhost, so voice works on the PC itself; typing works everywhere. |

Environment variables: see `.env.example`. Never commit real keys; set them in the host's secret settings.
Not done here: no hosting account was used, so **no live deployment exists yet**. There is no login — add authentication before exposing real shop data publicly.
