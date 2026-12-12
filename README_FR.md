# OSCP Desk — Exam Safe

Application locale en Python 3 (bibliothèque standard), HTML/CSS/JavaScript, SQLite.

## Démarrer (hors ligne)

Depuis le répertoire décompressé :

```bash
python3 server.py --port 8766
```

Puis ouvrir manuellement **http://127.0.0.1:8766** sur l'ordinateur utilisé pour le proctoring. Stopper avec **Ctrl+C**. Ne pas ouvrir directement `index.html` en `file://` : l'API SQLite ne fonctionnerait pas.

Sur macOS : `bash OUVRIR_SUR_MAC.command`. Sur Kali : `bash OUVRIR_SUR_KALI.sh`.

Aucune installation de package Python supplémentaire, aucune API IA, aucune connexion Internet nécessaire. Aucun script d'attaque n'est lancé automatiquement. Les HTML archivés dans `originaux/` ne sont pas servis par le backend : consulter plutôt les pages `Guides statiques` ou `Toutes les commandes`.

## Sauvegarde

Profils, notes et fiches éditées sont enregistrés dans `.local_data/exam_safe.sqlite3` (créé au premier lancement), dont il est conseillé de faire une copie. Les sauvegardes JSON passent par les boutons **Exporter** et **Importer**. Le JSON n'est pas chiffré : ne pas saisir de mots de passe ou secrets dans les notes.

`originaux/` contient les 28 fichiers originaux inchangés. `MANIFEST_ORIGINAUX.csv` permet de vérifier les empreintes. Les originaux sont conservés uniquement pour archivage et restauration ; les copies de guides servent à la consultation passive.

## Vérifications avant l'examen

```bash
python3 -m unittest discover -s tests -p 'test_exam_safe.py' -v
node tests/test_template.js
```

Le second test requiert Node.js uniquement pour les tests, pas pour l'utilisation du dashboard. Test graphique complémentaire (Playwright installé **avant l'examen**) :

```bash
python3 tests/test_browser.py
```

Le test graphique requiert le serveur déjà démarré et Playwright/Chromium configurés. **Ne pas exécuter les tests pendant l'examen.** Le test navigateur n'a pas pu être validé dans notre environnement isolé à cause d'une politique bloquant le HTTP ; il doit être confirmé sur la machine de l'utilisateur avant usage réel.

Voir `RAPPORT_AUDIT_OSCP.md` pour limites et référence aux règles OffSec officielles.
