# DESK Avatar v2 — Rapport de correction Paths, Filtres et Guides

Date : 26 octobre 2026. Base : `DESK_Avatar_v2_Checklists_Outline.zip`.

## Résultat

- **3091/3091 fiches présentes**; catalogue identique octet pour octet à l'entrée (`SHA-256 10e5d27789acc272e1ea0b5c5848e03fa9f1a7279d008b7c69c2da7e31e5efab`).
- **28/28 sources originales intègres** par comparaison binaire avec l'archive source.
- **42 fiches PrivEsc Windows / 34 fiches PrivEsc Linux** : index et filtre dédiés; ordre contextuel + famille technique, par étape, combinable avec Phase, recherche, guide et catégorie.
- **Chemins Kali** : 15 entrées, dont 9 constatées dans le diagnostic fourni par l'utilisateur le 26/10 ; 6 seulement déclarées/à confirmer individuellement. PowerSploit a fait l'objet d'un lien symbolique dans le journal utilisateur mais l'existence individuelle de PowerUp.ps1 n'a pas été recontrôlée ici.
- Transferts : 15 exemples documentaires SCP/IWR/Evil-WinRM/HTTP, **jamais exécutés** par l'application.
- Guides : champs Quand/objectif/prérequis/interprétation/suite/alternatives générés par règles documentaires déterministes sur les 3091 fiches. **Non revus manuellement un par un** : il s'agit d'annotations indicatives et non de 3091 analyses d'exploitation confirmées.
- Les champs de guide édités sont stockés dans SQLite via la table `technique_guides`; sauvegarde/export/restauration testés. Pas de modification des commandes sources.
- Outline : navigation optimisée par filtre ciblé, au lieu du chargement simultané de milliers de cartes HTML.

## Tests effectués sur Linux isolé

- `bash TESTER_AVATAR_V2.sh` : **code retour 0**.
- **31 tests Python réussis** (28 historiques + 3 nouveaux). Inclut sauvegardes, éditions, isolations de profils, coffre cryptographique, API de guides et restauration SQLite.
- Tests Node : JS vérifiés par parseur et tests recherche/variables/OSCP, plus test des 3091 guides et des 15 chemins déclaratifs.
- Chromium/Playwright via relais vers le backend HTTP réel : scénarios historiques réussis + tests filtres PrivEsc 42/34, copie après interpolation, checklist, Outline, édition du contexte, changement de profil, mobile. **La navigation HTTP directe du navigateur reste à revalider sur la machine cible Mac/Kali**, car le test de cet environnement emploie un relais local.
- Le script volontaire `VERIFIER_CHEMINS_KALI.py` a été vérifié pour le classement de chemins absents en environnement isolé. Il **n'a PAS été lancé sur le Kali de l'utilisateur** et ne détecte rien en arrière-plan.
- **Aucune commande de pentest ni transfert exécuté** par les tests ou l'application.

## Limites et corrections encore possibles

1. Les chemins individuels WinPEAS x64, Mimikatz, PowerUp, Nishang TCP, Chisel Windows et Ligolo Windows n'ont pas été confirmés sur le Kali actuel. Vérifier avec `python3 VERIFIER_CHEMINS_KALI.py --root /home/kali/Desktop/script` **avant l'examen**.
2. Le catalogue conserve des IP littérales, anciens lanceurs, modèles incomplets et erreurs de classement historiques ; ils ne sont pas silencieusement remplacés. Le moteur résout certaines anciennes racines, mais ne garantit pas chaque commande.
3. Les modèles de guide donnent un point de départ structuré, pas une interprétation vérifiée des résultats de chaque technique. Les corriger dans l'éditeur quand nécessaire.
4. Les 3091 commandes n'ont pas été exécutées sur des cibles ; aucune attestation de fonctionnement de chaque commande ne peut être délivrée.
5. OffSec autorise les notes documentaires mais interdit notamment IA interactive et exploitation automatique ; conformité de cet outil personnalisé non certifiée par OffSec. Lire les règles officielles à la date de l'examen.

## Comparaison des fichiers avec la version précédente

**Fichiers modifiés** (11) : `MIGRER_PROFILS_AVATAR.py`, `TESTER_AVATAR_V2.sh`, `assets/app.js`, `assets/methodology.js`, `index.html`, `methodology_backend.py`, `server.py`, `tests/test_cyberpunk_visual.py`, `tests/test_methodology_browser.py`, `tests/test_recette_ui.py`, `workbench_backend.py`.

**Fichiers ajoutés** (7) : `README_PATHS_FILTRES_GUIDES.md`, `VERIFIER_CHEMINS_KALI.py`, `assets/avatar-guides.css`, `assets/avatar-guides.js`, `assets/tool-paths.json`, `tests/test_paths_guides.js`, `tests/test_paths_guides_backend.py`.

Aucune des 28 sources originales et aucun code de commande du catalogue n'a été supprimé ou altéré.

## Contrôle final de continuité (27/10/2026)

- Rejoué `bash TESTER_AVATAR_V2.sh` après revue du code : sortie **0**, 31 tests Python et tests Node/Chromium réussis.
- **Anomalie réelle corrigée** : lors de `avatar:credential-change` sur l’accueil, l’actualisation des chemins utilisait `p.config` alors que `p` n’était pas défini dans cette portée (`assets/app.js`). Le gestionnaire lit maintenant `profile()?.config||{}`. Un test de régression Chromium déclenche cet événement et refuse toute erreur JavaScript.
- Aucune entrée du catalogue ni source sous `originaux/` n’a été réécrite pendant cette correction.
- Les chemins Kali marqués « présents » proviennent du diagnostic historique, pas d’une vérification directe sur la VM actuelle.
- Les guides techniques préremplis restent des modèles déterministes, non des analyses individuelles certifiées.
