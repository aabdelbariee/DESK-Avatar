#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
printf '%s\n' 'DESK Avatra v2 — tests non offensifs'
python3 -m unittest discover -s tests -p 'test_exam_safe.py' -v
python3 -m unittest discover -s tests -p 'test_phases.py' -v
python3 -m unittest discover -s tests -p 'test_final_backend.py' -v
python3 -m unittest discover -s tests -p 'test_recette_backend.py' -v
python3 -m unittest discover -s tests -p 'test_avatra_e2e.py' -v
if command -v node >/dev/null 2>&1 && node --version >/dev/null 2>&1; then
  for f in assets/app.js assets/studio.js assets/mission.js; do node --check "$f"; done
  node tests/test_template.js
  node tests/test_phases.js
  node tests/test_avatra_guard.js
else
  echo 'ERREUR : Node absent ou cassé (par ex. libbrotlienc.so.1 manquante) ; vérifications JavaScript non exécutées'
  echo 'Consulter AVATRA_REMEDIATION/DIAGNOSTIC_KALI.sh et --repair-node'
  exit 2
fi
python3 tests/audit_catalogue.py
if python3 -c 'import playwright.sync_api' >/dev/null 2>&1; then
  python3 tests/test_recette_ui.py
  python3 tests/test_cyberpunk_visual.py
else
  echo 'NON TESTÉ : Playwright absent ; scénario graphique Chromium indisponible'
fi
printf '%s\n' 'Terminé : contrôler les résultats et les limites du rapport avant utilisation en examen.'
