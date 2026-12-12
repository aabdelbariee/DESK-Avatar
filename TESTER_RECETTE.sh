#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
echo '== Backend et phases: tests historiques =='
python3 -m unittest discover -s tests -p 'test_exam_safe.py' -v
python3 -m unittest discover -s tests -p 'test_phases.py' -v
python3 -m unittest discover -s tests -p 'test_final_backend.py' -v
echo '== Recette nouvelle HTTP SQLite =='
python3 -m unittest discover -s tests -p 'test_recette_backend.py' -v
echo '== JS pur et analyse statique =='
if command -v node >/dev/null; then
 for f in assets/app.js assets/studio.js assets/mission.js; do node --check "$f"; done
 node tests/test_template.js
 node tests/test_phases.js
else echo 'Node absent: controles JS non testes';fi
python3 tests/audit_catalogue.py >/dev/null
echo '== Chromium: lance si Playwright est present =='
if python3 -c 'import playwright.sync_api' >/dev/null 2>&1; then
 python3 tests/test_recette_ui.py
else echo 'Playwright absent : navigateur non teste (facultatif pour les tests sans browser)';fi
printf '\nRECAP: fin de la recette automatisée (non offensif).\n'
