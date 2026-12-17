#!/usr/bin/env bash
cd "$(dirname "$0")/app/web"
[ -n "$1" ] && echo "window.API_BASE = '${1%/}';" > config.js
fuser -k 5173/tcp 2>/dev/null
exec python3 -m http.server 5173 --bind 0.0.0.0
