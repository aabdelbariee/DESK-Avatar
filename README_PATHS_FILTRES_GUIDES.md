# DESK Avatar v2 — Chemins Kali, filtres méthodologiques et guides

## Lancement

Sur Mac, après extraction de l'archive :

```bash
cd ~/Downloads/DESK_Avatar_v2_Methodologie_Paths && bash LANCER_AVATAR_MAC.command
```

Sur Kali :

```bash
cd ~/Desktop/DESK_Avatar_v2_Methodologie_Paths && bash LANCER_AVATAR_KALI.sh
```

Ouvrir `http://127.0.0.1:8766/`. Ne jamais démarrer deux éditions sur le même port. Le lanceur migre la base SQLite depuis une édition précédente **seulement si la nouvelle base n'existe pas**. Faire un export de sauvegarde avant toute migration. Le coffre des credentials conserve son chiffrement : sa phrase maîtresse n'est ni migrée ni stockée par le serveur.

## 1. Chemins Kali

Le formulaire de profil comporte désormais `Racine outils Kali`, par défaut `/home/kali/Desktop/script` (valeur de l'ancien audit). Elle s'applique aux chaînes de chemins référencées via `{{tool.winpeas}}`, `{{tool.linpeas}}`, etc., et aux anciens préfixes connus `~/Desktop/script/...` à **l'affichage et à la copie**. Les sources ne sont pas réécrites. Deux chemins déclarés anciens sont automatiquement normalisés pour la présentation : `windows/powershell/powersploit/...` → `PowerSploit/...` et `windows/powershell/nishang/...` → `nishang/...`.

Le panneau `Chemins et transferts Kali` de l'accueil fournit l'inventaire et 15 exemples SCP, IWR, Evil-WinRM et HTTP à **copier manuellement**. Les exemples PowerShell ne sont pas des commandes Bash. SCP vers Windows nécessite OpenSSH/SSH sur la cible ; ce n'est pas systématiquement disponible. `http.server` se lance **manuellement** et expose son répertoire de travail : attention aux informations sensibles.

**Vérification volontaire des chemins sur la vraie VM Kali (à exécuter avant l'examen) :**

```bash
cd ~/Desktop/DESK_Avatar_v2_Methodologie_Paths
python3 VERIFIER_CHEMINS_KALI.py --root /home/kali/Desktop/script
```

Le script ne fait que tester les chemins locaux via `stat`. Aucun binaire n'est exécuté, aucune cible n'est contactée. Le résultat est `rapports/PATHS_KALI.json`. Les statuts de l'interface sont ceux de l'audit du 26/10/2026 et peuvent devenir obsolètes.

**Ne pas confondre les trois états :** `chemin trouvé dans l'ancien audit`, `chemin déclaré/non confirmé`, `commande testée fonctionnellement`. La dernière catégorie n'est pas attribuée automatiquement.

## 2. Filtres

Ouvrir `Toutes les commandes`, choisir catégorie, système (Windows/Linux/AD/Web/Mixte), étape méthodologique, Phase, guide et recherche textuelle. Les filtres se combinent. `Effacer les filtres` les réinitialise. La catégorie `Privilege Escalation` comprend 42 fiches Windows et 34 fiches Linux, chacune organisée par famille de vérification. L'Outline filtre sur la section sélectionnée au lieu de charger des milliers de cartes d'un coup.

## 3. Guide technique

Chaque fiche présente, dans son panneau **Guide technique**, six champs : Quand utiliser, Objectif, Prérequis, Interprétation, Prochaine vérification, Alternative. Les textes initiaux sont des **modèles contextuels déterministes**, et non une validation indépendante de chacun des 3 091 blocs. Si un texte est inadapté à la commande, l'éditer avec `Modifier` ; les corrections sont enregistrées en SQLite dans `technique_guides` et figurent dans les snapshots/export JSON (hors coffre). Les fiches originales ne sont pas modifiées.

## 4. Vérifier l'installation

```bash
bash TESTER_AVATAR_V2.sh
```

Le test navigateur exige Playwright/Chromium ; s'il est absent, le rapport doit indiquer **non testé**. Les tests Python/JS et le catalogue ne requièrent ni Internet ni programme de pentest.

## 5. Restrictions examen

Le dashboard ne lance **aucun** outil de pentest, scan ou transfert, ne détecte pas automatiquement les outils, n'utilise aucun LLM et n'exige aucun serveur externe. L'audit Kali volontaire et les éventuelles installations doivent être effectués **avant l'examen**. La simple présence d'un texte ou d'une commande dans la bibliothèque ne vaut pas autorisation OffSec pour l'utiliser. Référence : https://help.offsec.com/hc/en-us/articles/360040165632-OSCP-Exam-Guide.
