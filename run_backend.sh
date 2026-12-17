#!/usr/bin/env bash
cd "$(dirname "$0")/app/backend"
fuser -k 5002/tcp 2>/dev/null
exec uvicorn main:app --host 0.0.0.0 --port 5002 --proxy-headers --forwarded-allow-ips="*"
 