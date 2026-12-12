# OSCP Desk Studio — Édition finale Exam Safe (26 octobre 2026)

## Installation / démarrage

Aucune dépendance cloud ni package Python externe : Python 3 (avec `sqlite3`) suffit pour utiliser le portail.

```bash
cd OSCP_Desk_Final_Exam_Safe
bash OUVRIR_SUR_KALI.sh
# puis ouvrir http://127.0.0.1:8766 sur la machine surveillée
```

Sur macOS : `bash OUVRIR_SUR_MAC.command`. Pour arrêter : `Ctrl+C` dans le terminal.

**Ne pas ouvrir directement `index.html`** : l'application utilise un serveur Python limité à `127.0.0.1` pour la sauvegarde SQLite.

## Utilisation rapide

1. **Tableau de bord** : créer un profil HTB/OSCP, renseigner `ip`, `domain`, `dc`, `kali`, etc. puis **Enregistrer sur disque**.
2. **Phase** : filtrer les fiches par étape du pentest ; recherche combinée avec le texte et les catégories.
3. **Toutes les commandes** : chercher, copier une commande résolue, modifier sa fiche, consulter ses versions et restaurer une version. Bouton `Masquer doublons exacts` facultatif.
4. **Atelier de mission** : choisir une machine et naviguer entre **What Next?, Commandes, Résultats, Journal & temps, Jalons & preuves, AD / PrivEsc, Pivot / Diff, Sauvegardes**.
5. **Snapshots** : créer un point de restauration SQLite avant une modification ; les originaux ne sont jamais écrasés.
6. **Rapport** : exporter un Markdown à partir des notes et observations que **tu as toi-même enregistrées**.

## Sauvegardes et migration

La base locale apparaît lors du premier démarrage dans `.local_data/exam_safe.sqlite3` (permissions restreintes). Pour transférer ton ancienne base Exam Safe + Phases :

- Arrête les deux applications.
- Crée d'abord une copie de ton dossier de données de l'ancienne version.
- Copie la base SQLite et, le cas échéant, les fichiers `-wal`/`-shm` uniquement quand aucun serveur ne les utilise (préférer une sauvegarde SQLite propre si possible).
- Redémarre la nouvelle édition ; les nouvelles tables sont ajoutées par migration non destructive.

La sauvegarde **Exporter JSON** de l'ancienne application couvre les profils, notes et modifications historiques mais **pas** forcément les machines/records du nouvel atelier. Les snapshots du nouvel atelier couvrent la base et sont exportables. Sauvegarde également ton dossier `originaux` avec l'archive ZIP complète.

Attention : les noms, notes et sorties importées peuvent contenir des secrets que le logiciel ne sait pas toujours détecter. Ne colle pas de vrais mots de passe, clés, tokens ou flags d'examen dans un export que tu pourrais partager.

## Conditions de fonctionnement

- Mode strict **hors ligne** après extraction et démarrage ; aucune IA, télémétrie, téléchargement, exploitation, scan ou contrôle automatique de Kali.
- Import manuel de sorties uniquement, **rapprochement textuel exact** et aucun verdict automatique sur l'exploitabilité.
- Commandes uniquement affichées et copiées ; aucun terminal intégré et aucune exécution d'outil.
- Les commandes historiques et les versions d'outils ne sont pas toutes vérifiées sur ta VM. Les équivalences Impacket/NetExec dans l'atelier sont des **références**, pas des remplacements silencieux.
- `Command Preflight` vérifie variables manquantes, signatures d'outils restreints et syntaxes historiques connues ; **ce n'est pas** un parseur exhaustif Bash/PowerShell ni une validation réelle sur Kali.
- Les guides HTML originalement fournis sont conservés **intacts** dans `originaux` (hors des routes HTTP accessibles) ; leurs copies de consultation servent la lecture statique.

## Tests (à effectuer AVANT l'examen, pas pendant)

```bash
bash TESTER_AVANT_EXAMEN.sh
```

Pour le test navigateur facultatif : installer Playwright **uniquement dans un venv de test avant l'examen** et exécuter `python3 tests/test_final_browser.py`. Il requiert Chromium. Le test utilise un serveur temporaire et un relais de requêtes HTTP de test parce que l'environnement où il a été créé ne permet pas la navigation Chromium directe vers `127.0.0.1` ; ce n'est pas une simulation des réponses métiers, qui proviennent du vrai backend temporaire.

## Conservation des sources

28 fichiers originaux préservés byte-à-byte. Voir `MANIFEST_ORIGINAUX_SHA256.csv`. Les nouvelles commandes, fiches, phases et notes sont enregistrées dans SQLite en surcouche, pas publiées en écrasant les HTML d'origine.

## Avertissement OffSec

Cette édition est conçue comme un outil documentaire manuel ; **elle n'est pas certifiée par OffSec**. Les guides officiels doivent être relus avant l'examen :

- https://help.offsec.com/hc/en-us/articles/360040165632-OSCP-Exam-Guide
- https://help.offsec.com/hc/en-us/articles/4412170923924-OSCP-Exam-FAQ
- https://help.offsec.com/hc/en-us/articles/35549468971156-AI-Usage-Policy-in-OffSec-Exams

Si OffSec juge ambigu un traitement automatisé d'un résultat, n'utilise pas cette fonctionnalité pendant l'examen ; limite-toi à la recherche manuelle de tes notes.
