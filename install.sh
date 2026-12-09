#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
APP="$HOME/nexus-promo"
PREFIX="/data/data/com.termux/files/usr"
echo "== NEXUS PROMO installer =="
pkg update -y
pkg install -y python curl
mkdir -p "$APP/data" "$PREFIX/bin"
if [ ! -f "$APP/app.py" ]; then echo "app.py missing. Clone the repository into ~/nexus-promo first."; exit 1; fi
cat > "$PREFIX/bin/nexus-promo" <<'LAUNCH'
#!/data/data/com.termux/files/usr/bin/bash
APP="$HOME/nexus-promo"
cd "$APP"
if curl -fsS http://127.0.0.1:8766/api/status >/dev/null 2>&1; then echo "Already running: http://127.0.0.1:8766"; exit 0; fi
nohup python "$APP/app.py" > "$APP/data/server.log" 2>&1 &
sleep 1
if curl -fsS http://127.0.0.1:8766/api/status >/dev/null 2>&1; then echo "Started: http://127.0.0.1:8766"; else echo "Startup failed:"; tail -40 "$APP/data/server.log"; exit 1; fi
LAUNCH
cat > "$PREFIX/bin/nexus-promo-stop" <<'STOP'
#!/data/data/com.termux/files/usr/bin/bash
pkill -f "$HOME/nexus-promo/app.py" 2>/dev/null || true
echo "Stop requested."
STOP
chmod +x "$PREFIX/bin/nexus-promo" "$PREFIX/bin/nexus-promo-stop"
echo "Installed. Start with: nexus-promo"
echo "Open: http://127.0.0.1:8766"
