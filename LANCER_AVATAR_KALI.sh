#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
python3 MIGRER_PROFILS_AVATAR.py
echo 'DESK Avatar v2 · Méthodologie & Outline · http://127.0.0.1:8766'
exec python3 server.py --port 8766
