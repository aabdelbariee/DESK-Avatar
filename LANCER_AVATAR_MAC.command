#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python3 MIGRER_PROFILS_AVATAR.py
(sleep 1; open 'http://127.0.0.1:8766/') &
echo 'DESK Avatar v2 · Méthodologie & Outline · http://127.0.0.1:8766'
exec python3 server.py --port 8766
