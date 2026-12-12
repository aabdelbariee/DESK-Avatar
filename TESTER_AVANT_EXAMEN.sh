#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
echo '[1/4] Tests backend historiques Exam Safe'
python3 -m unittest discover -s tests -p 'test_exam_safe.py' -v
echo '[2/4] Filtrage Phase et migrations'
python3 -m unittest discover -s tests -p 'test_phases.py' -v
echo '[3/4] Nouvel atelier SQLite'
python3 -m unittest discover -s tests -p 'test_final_backend.py' -v
if command -v node >/dev/null 2>&1; then
  echo '[4/4] Tests JavaScript statiques'
  node --check assets/app.js
  node --check assets/studio.js
  node tests/test_template.js
  node tests/test_phases.js
else
  echo '[4/4] Node.js absent : tests JS ignorés (la navigation reste utilisable)'
fi
echo 'PASS — Tests automatisés non offensifs achevés.'
