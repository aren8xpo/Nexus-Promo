# NEXUS PROMO

Local-first YouTube promotion workspace for Android / Termux. Python standard library only: no FastAPI, Pydantic, Rust, or pip packages.

## Install

    pkg update -y && pkg install -y git
    git clone https://github.com/aren8xpo/Nexus-Promo.git ~/nexus-promo
    cd ~/nexus-promo
    bash install.sh
    nexus-promo

Open http://127.0.0.1:8766 in your phone browser.

## Commands

- `nexus-promo` — start dashboard.
- `nexus-promo-stop` — stop server.
- Logs: `~/nexus-promo/data/server.log`
- Database: `~/nexus-promo/data/nexus_promo.sqlite3`

## MVP scope

- Mobile-friendly dashboard; create, list, copy, and delete promotion drafts.
- SQLite persistence on-device.
- Approval-first; no automated publishing or artificial engagement.
- No external accounts or API keys required.

YouTube OAuth/API publishing, FFmpeg media tools, captions, outreach tracking, and scheduling are not enabled yet. They should be added as separate tested modules, with explicit approval before external actions.

## Network safety

The server binds to `127.0.0.1` only. It is not exposed publicly. Do not expose the port without authentication and appropriate security controls.
