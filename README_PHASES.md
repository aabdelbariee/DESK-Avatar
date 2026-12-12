# OSCP Desk — Exam Safe + filtre par phase

Version du 26 octobre 2026. Il s'agit d'une **extension de l'édition OSCP Exam Safe**, pas du dashboard de développement (dont le diagnostic d'outils peut exécuter des programmes locaux).

## Mise en route (Mac / Kali, sans accès Internet)

Dans `OSCP_Exam_Safe_Phases` :

```bash
python3 server.py --port 8766
```

Puis ouvrir `http://127.0.0.1:8766`.

**Important :** ne pas ouvrir `index.html` via `file://` : les profils et modifications sont enregistrés par le backend dans SQLite.

## Nouveau bouton « Phase »

Le bouton **Phase** est visible dans la barre supérieure. Neuf phases et **Toutes les phases** sont disponibles. La sélection affiche automatiquement la bibliothèque et reste active en naviguant entre les catégories, en faisant une recherche ou après rechargement du navigateur (stockage local du nom de la phase, sans données sensibles).

- Le filtre est combiné avec la recherche, les catégories et le choix du guide (intersection).
- Chaque fiche peut être associée à **plusieurs phases** : **Modifier → Phases associées → Enregistrer**.
- La nouvelle affectation est enregistrée dans SQLite et incluse dans l'export/import JSON.
- Le bouton **Toutes les phases** annule seulement le filtre de phase. Le bouton **Réinitialiser les filtres** efface aussi la recherche et les autres filtres.
- L'onglet **Guides statiques** liste les documents correspondant à la phase sélectionnée ; l'ouverture du fichier statique affiche encore l'intégralité du document (la copie source n'est pas modifiée).

## Conservation des données existantes

Les **28 sources sous `originaux/` sont inchangées**. Le catalogue contient toujours **3 091 fiches**, auxquelles a été ajouté un champ éditorial `phases`.

Si vous utilisiez une ancienne édition Exam Safe avec des données personnelles :

1. Ouvrir l'ancienne application, cliquer **Exporter JSON**, sauvegarder le fichier.
2. Fermer l'ancien serveur.
3. Lancer cette nouvelle édition, cliquer **Importer**, choisir le JSON.

Cette importation conserve les profils, modifications et notes. Pour une copie directe de la base, arrêter d'abord le serveur puis copier le fichier SQLite et, le cas échéant, ses journaux WAL/SHM. La migration ajoute la colonne `phases` sans supprimer les anciennes fiches modifiées. **Le transfert JSON est recommandé.**

## Statut de la classification

Les phases initiales ont été proposées automatiquement par lecture **locale** des titres, catégories et sections des fiches. Elles peuvent donc contenir des attributions approximatives. Elles ne certifient ni les commandes ni les techniques. Corrigez-les au moyen de l'éditeur si nécessaire. Voir `PHASES_CATALOGUE.md` pour les volumes par phase.

## OSCP Exam Safe

Le serveur demeure lié à `127.0.0.1`, avec une liste fermée de ressources HTTP. Il n'inclut pas de diagnostic Kali, d'IA, d'appel cloud, de scan, de lancement de commande ou d'exploitation automatisée. Le filtre Phase est uniquement une opération de recherche sur des données locales. Cela ne constitue pas une homologation officielle par OffSec.

## Tests reproductibles

```bash
python3 -m unittest discover -s tests -p 'test_exam_safe.py' -v
python3 -m unittest discover -s tests -p 'test_phases.py' -v
node tests/test_template.js
node tests/test_phases.js
```

Test du navigateur avec API simulée (nécessite Playwright et Chromium) :

```bash
python3 tests/test_phases_browser_embedded.py
```

Dans le conteneur de développement, la navigation réelle de Chromium vers `localhost` était bloquée par l'administrateur. Le backend a été testé sur HTTP local avec `urllib` et l'interface dans Chromium avec API simulée. **Il reste à valider le parcours de bout en bout dans un navigateur normal sur votre Mac/Kali avant l'examen.**
