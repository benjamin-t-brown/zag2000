#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
export VITASDK="${VITASDK:-/c/progs/vitasdk}"
export PATH="$VITASDK/bin:/ucrt64/bin:/usr/bin:$PATH"

VITA_IP="${VITA_IP:-192.168.0.148}"
TITLE_ID="ZAG200001"

cd "$PROJECT_DIR"
cmake --preset vita
cmake --build --preset vita
ls -lh "$PROJECT_DIR/build/vita/eboot.bin" "$PROJECT_DIR/build/vita/ZAG2000.vpk"

if [[ "$1" == "--deploy" ]]; then
  echo "quit $TITLE_ID" | nc -w 2 "$VITA_IP" 1338 2>/dev/null || true
  sleep 1
  curl -s -T "$PROJECT_DIR/build/vita/eboot.bin" "ftp://$VITA_IP:1337/ux0:/app/$TITLE_ID/eboot.bin"
  echo "launch $TITLE_ID" | nc -w 2 "$VITA_IP" 1338 2>/dev/null || true
fi
