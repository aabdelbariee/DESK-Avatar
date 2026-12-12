# OSCP Desk — Révision visuelle Cyberpunk Rouge & Cyan

Date : 26 octobre 2026. **Périmètre : changement d'apparence uniquement.**

## Sources des visuels

- Première capture fournie : interface HUD noir/rouge, filets rouges, labels cyan et accents jaune ambre.
- Deuxième capture fournie : avatar cyberpunk, recadré et réduit pour le logo et le favicon, sans générer de nouvelle identité.
- CSS entièrement local : `assets/cyberpunk.css`. Aucun chargement de ressources distantes.

## Fichiers modifiés

- `index.html` : références au thème et au nouveau logo uniquement.
- `mission.html` : références au thème et au nouveau logo uniquement.
- `guides/d01.html` à `d10.html` : chargement du thème et icône de navigation ; **texte visible inchangé**.
- `server.py` : autorisation explicite de trois nouvelles ressources statiques seulement (CSS, logo, favicon). Aucune nouvelle API ou commande.
- Nouveaux médias : `branding/neon-monk.png`, `branding/neon-monk-favicon.png`, `branding/neon-monk-poster.webp`.

## Tests exécutés dans l'environnement Linux de génération

| Contrôle | Résultat |
|---|---|
| Tests backend d'origine : Exam Safe (5), phases (4), atelier (5), recette (3) | **17/17 réussis** |
| Tests JavaScript purs, analyse syntaxique | **Réussis** |
| Chromium via relais vers un véritable backend local | **Réussi**, avec les limitations du relais |
| Test propre au thème : CSS et icônes HTTP, navigation, filtre Phase, recherche, éditeur, annulation, atelier et mission | **Réussi** |
| Mobile à 420 px | **Pas de débordement horizontal détecté** |
| 28 fichiers d'origine dans `originaux/` | **SHA-256 identique** |
| 10 guides statiques | **Texte visible identique** |
| `app.js`, `studio.js`, `mission.js`, Python métier et catalogue JSON | **SHA-256 identique** |
| `.local_data/exam_safe.sqlite3` | **SHA-256 identique** |
| Compatibilité Kali de tous les outils | **Non testée**, hors périmètre visuel |
| Validation OSCP officielle individuelle | **À confirmer auprès d'OffSec** |

## Limites

- Les tests Chromium injectent le CSS et le JavaScript locaux et utilisent le véritable backend au travers d'un relais de test, car le navigateur de cet environnement ne navigue pas directement vers son serveur HTTP local. Une validation sur Mac ou Kali reste recommandée.
- Pas de test d'exécution offensive. Aucun exploit, scan, outil de diagnostic ou service externe ajouté.
- Le style suit l'identité visuelle fournie en **conservant la structure d'application existante** ; il ne copie pas littéralement l'interface du jeu.
- Ne modifie pas les commandes, variables, profils, notes, base SQLite ni les originales.

## Démarrage

Sur Kali, dans le dossier extrait :

```bash
bash OUVRIR_SUR_KALI.sh
```

Sur Mac :

```bash
bash OUVRIR_SUR_MAC.command
```

Site local dans le navigateur, port indiqué par le lanceur.

Pour reproduire la recette :

```bash
bash TESTER_RECETTE.sh
python3 tests/test_cyberpunk_visual.py   # Playwright + Chromium nécessaires
```
