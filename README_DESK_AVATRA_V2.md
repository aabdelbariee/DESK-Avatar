# DESK Avatra v2 — Guide de démarrage

**Version :** 2.0, recette technique du 26 octobre 2026. **Mode :** documentation locale OSCP Exam Safe. Le thème noir/rouge/cyan et l'avatar personnalisé sont conservés.

## Démarrer

Sur Kali Linux ou macOS, extraire l'archive puis dans le dossier `DESK_Avatra_v2` :

```bash
bash OUVRIR_SUR_KALI.sh
# OU sur macOS : bash OUVRIR_SUR_MAC.command
```

Ouvrir **http://127.0.0.1:8766/**. Arrêter avec `Ctrl+C`. Le serveur Python 3 standard n'a pas besoin d'Internet et ne lance aucun outil de pentest.

## Utilisation

1. Dans **Profils & variables**, créer ou sélectionner un lab, remplir `ip`, `domain`, `dc`, `kali`, `user`, puis cliquer **Enregistrer sur disque**. Les modifications dans ce formulaire sont visibles immédiatement dans les commandes rapides, mais **leur persistance inter-pages nécessite Enregistrer**.
2. Utiliser le bouton **Phase**, le champ de recherche, les catégories et **Ctrl/⌘ K** (palette) pour retrouver les fiches.
3. Cliquer sur **Copier** après avoir vérifié les avertissements. Les variables non renseignées ou les outils restreints identifiés bloquent la copie. **Ne considérer aucune commande historique comme testée sur Kali**.
4. Modifier les fiches avec **Modifier → Enregistrer**. Les originaux dans `originaux/` ne sont pas écrasés ; les éditions sont enregistrées en SQLite. Les notes et les machines du lab sont propres au profil.
5. Dans **Atelier de mission** ou **mission.html**, suivre la progression, ajouter machines, observations, tentatives, preuves et exporter le rapport. Le formulaire **Observations** a été réparé dans cette édition.
6. Créer des snapshots réguliers dans l'atelier et utiliser **Exporter JSON** pour une sauvegarde externe. Les exports ne sont pas chiffrés : pas de secrets, hashes, tokens ou flags réels.

## Tester avant l'examen

```bash
bash TESTER_AVATRA_V2.sh
```

Le test navigateur utilise **Playwright** (facultatif) et Chromium. S'il n'est pas installé, les tests Python et Node restent possibles ; le test graphique est alors explicitement indiqué « non exécuté ». Aucun outil offensif n'est lancé pendant la recette.

## Sauvegarde des données existantes

Avant de remplacer une version précédente, **sauvegarder l'ancien dossier `.local_data`** et exporter son JSON. Le ZIP livré contient une base de démonstration initiale sans données personnelles. **Ne pas copier la base pendant qu'un serveur l'utilise** ; utiliser un snapshot SQLite propre.

## Limites de validation

- Les 3 091 fiches sont indexées, mais leur syntaxe et leur exécution n'ont pas été contrôlées individuellement sur Kali.
- Les guides originaux sont conservés mais lus en version statique ; les éditions passent par SQLite, elles ne réécrivent pas les HTML d'origine.
- Les scripts de contrôle de conformité bloquent des noms d'outils restreints connus ; ce n'est pas une certification OffSec, ni une reconnaissance sémantique complète.
- Les API sont locales au serveur. L'interface Chromium a été testée en relais HTTP vers le backend réel, et non par accès réseau direct sur ta VM Kali.
- Certaines fonctions du cahier des charges initial restent **partielles par choix de sécurité**, voir `rapports/RAPPORT_RECETTE_FINAL_V2.md`.

**Note d'examen :** vérifier les règles OffSec en vigueur au jour de l'examen. Ne pas utiliser ChatGPT ni d'autre assistant IA durant l'examen OSCP ou la rédaction du rapport.
