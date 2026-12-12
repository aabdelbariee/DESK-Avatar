# DESK Avatar v2 — Édition dynamique (Mac / Kali)

Édition **hors ligne**, basée sur le ZIP Avatra existant et son catalogue inchangé de **3 091 fiches**. Aucun scan, exploit ou diagnostic automatique de Kali. Seul un serveur HTTP Python sur `127.0.0.1:8766` est nécessaire.

## Installation / migration sur Mac

1. Arrêter l'ancien serveur avec `Ctrl+C` si le port 8766 est occupé.
2. Décompresser `DESK_Avatar_v2_Dynamique_ExamSafe.zip` dans `~/Downloads`.
3. `cd ~/Downloads/DESK_Avatar_v2_Dynamique && bash LANCER_AVATAR_MAC.command`.
4. Le lanceur effectue **une seule fois** une sauvegarde transactionnelle SQLite de l'ancienne édition `~/Downloads/DESK_Avatra_v2_Kali_Corrige` si celle-ci existe. Il ne remplace ni l'ancienne base ni une nouvelle base existante.

Pour une commande `avatar` permanente sous Zsh :

```bash
printf "\nalias avatar='cd \"\$HOME/Downloads/DESK_Avatar_v2_Dynamique\" && bash LANCER_AVATAR_MAC.command'\n" >> ~/.zshrc
source ~/.zshrc
```

Sur Kali : `cd ~/Desktop/DESK_Avatar_v2_Dynamique && bash LANCER_AVATAR_KALI.sh`.

## Recherche

La recherche indexe les **titres, commandes, phases, descriptions, catégories, guides et tags**. Elle gère les accents et quelques synonymes documentés (`exploit` → Evil-WinRM, Impacket PsExec, etc.). La phase active reste un filtre explicite ; clique sur **Chercher toutes les phases** pour lever ce filtre sans effacer la recherche. La palette utilise le même index.

## Variables et credentials

Les variables non secrètes de profil sont actualisées immédiatement et sauvegardées automatiquement dans SQLite après ~600 ms ; tu peux aussi cliquer sur **Enregistrer sur disque**. Les lignes simples `export IP='...'` sont adaptées à l'IP du profil lors de l'affichage/copie sans modifier l'original. Les IP intégrées à un payload, les cas ambigus, les commandes multi-shell et tous les outils non testés exigent une vérification manuelle.

Pour les secrets :

1. Choisir le profil HTB/OSCP, puis ouvrir le **Coffre Credentials**.
2. Définir une **phrase maîtresse longue (minimum 12 caractères)**, mémorisée **uniquement en RAM**.
3. Associer les identifiants au profil entier ou à une machine choisie. Le nom d'utilisateur, domaine, service et secret sont chiffrés ensemble via **AES-256-GCM** ; la clé est dérivée en **PBKDF2-SHA-256 avec 320 000 itérations** et un sel aléatoire différent pour chaque profil.
4. Sélectionner l'identifiant et copier manuellement une commande préparée (Evil-WinRM, NetExec, Impacket PsExec ou secretsdump). Les placeholders `$user`, `$domain`, `$password`, `$hash` et `{{...}}` sont également pris en compte dans les fiches par le moteur de copie. Les secrets sont masqués dans l'aperçu.
5. Cliquer sur **Verrouiller** dès que tu termines ; le changement de profil verrouille aussi le coffre.

**Attention :** le secret peut figurer dans le presse-papiers, dans l'historique de ton terminal et dans les arguments de processus si tu exécutes la commande copiée. Évite l'usage avec de vrais secrets hors des labs autorisés. Un hash NTLM doit avoir 32 caractères hexadécimaux (ou LM:NT). Les credentials contenant `:` ou `@` ne sont pas placés automatiquement dans la syntaxe de connexion Impacket de type `user:password@host`, car le parseur de cible serait ambigu ; les autres modèles restent disponibles.

La phrase maîtresse **n'est pas récupérable** en cas d'oubli. Le backend Python **ne reçoit jamais le secret déchiffré**. Le fichier `.local_data/exam_safe.sqlite3` contient le coffre chiffré, mais aussi les profils et les notes ordinaires **non chiffrés**. Protéger les sauvegardes, utiliser un mot de passe fort pour le Mac/Kali et chiffrer le disque (FileVault/LUKS). **Exporter JSON** ne contient **aucun coffre**. Pour sauvegarder les credentials, faire une sauvegarde **SQLite complète** après arrêt de l'application ; le coffre sera toujours chiffré.

## Tests

`bash TESTER_AVATAR_V2.sh` lance les tests Python, JavaScript et (si Playwright est installé) le parcours Chromium. Un second test graphique détaillé est disponible via `AVATAR_EXTRA_VISUAL=1 bash TESTER_AVATAR_V2.sh`. L'usage normal ne requiert ni Node.js ni Playwright. Les tests de compatibilité syntaxique ne prouvent pas le fonctionnement des **3 091 commandes** sur chaque version d'outil.

## Statut OSCP Exam Safe

Aucune commande n'est exécutée, aucun outil Kali n'est sondé depuis l'interface, aucune IA ni API externe. Les données importées et les suggestions de recherche restent du texte. Les scripts du répertoire `tests/` sont destinés à la préparation **avant l'examen**, pas à son déroulement. La conformité d'un logiciel personnalisé n'est **pas certifiée par OffSec**.
