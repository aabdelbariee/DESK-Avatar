#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
printf '\nDESK Avatar v2 — Recette non offensive\n'
for test in test_exam_safe.py test_phases.py test_final_backend.py test_recette_backend.py test_avatra_e2e.py test_avatar_dynamic_backend.py test_avatar_vault_crypto.py test_methodology_backend.py test_paths_guides_backend.py; do
  python3 -m unittest discover -s tests -p "$test" -v
done
if command -v node >/dev/null 2>&1; then
  for file in assets/{app,search,vault,vault_ui,studio,mission,methodology}.js; do node --check "$file"; done
  node tests/test_template.js; node tests/test_phases.js; node tests/test_avatra_guard.js; node tests/test_methodology_catalogue.js; node tests/test_paths_guides.js
  node - <<'JS'
const {search}=require('./assets/search.js'),data=require('./assets/catalog.json');
const results=search(data.entries,'exploit');
if(results.length===0||!results.some(x=>/evil.winrm/i.test(x.title)))throw Error('Alias evil-winrm manquant');
console.log('PASS recherche globale : exploit => Evil-WinRM,',results.length,'fiches');
JS
else
  echo 'NON TESTÉ : tests Node/crypto sans Node.js.'
fi
if python3 -c 'import playwright.sync_api' >/dev/null 2>&1; then
  python3 tests/test_recette_ui.py
  python3 tests/test_methodology_browser.py
  if [ "${AVATAR_EXTRA_VISUAL:-0}" = '1' ]; then python3 tests/test_cyberpunk_visual.py; else echo 'INFO : second test de captures en option (AVATAR_EXTRA_VISUAL=1).'; fi
else
  echo 'NON TESTÉ : Playwright non présent ; fonctionnalités utilisables sans Playwright.'
fi
printf '\nTests terminés. Ceci ne valide PAS l’exécution des 3 091 commandes sur des cibles.\n'
