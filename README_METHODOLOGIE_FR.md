# DESK Avatar v2 — Méthodologie, checklists et Outline

Édition locale hors ligne construite sur **DESK Avatar v2 Dynamique Exam Safe**.

## Démarrer

Sur **macOS** : `bash LANCER_AVATAR_MAC.command` (le lanceur ouvre le navigateur).
Sur **Kali** : `bash LANCER_AVATAR_KALI.sh`, puis ouvrir `http://127.0.0.1:8766`.
Arrêt : `Ctrl+C` dans le terminal.

Pour les installations dans `~/Downloads` ou `~/Desktop`, le premier lancement copie, **uniquement si la nouvelle base n'existe pas**, la dernière base `exam_safe.sqlite3` trouvée dans les dossiers des éditions antérieures. Il n'écrase et ne supprime jamais les données sources. En cas d'usage dans un autre dossier, exporter/importer le JSON (sans secrets de coffre) ou recopier une sauvegarde SQLite à serveur arrêté.

## Utilisation

1. Ouvrir **Toutes les commandes** ou une catégorie (ex. Active Directory).
2. Choisir le profil HTB/OSCP existant. Dans **Atelier de mission**, créer au besoin une machine.
3. En haut de la bibliothèque, sélectionner **Tout le profil** ou la **machine** à laquelle associer les checklists ; cliquer sur **Actualiser les machines** après une création.
4. Utiliser l'**Outline** fixe à droite. Les intitulés de phases et de sous-sections permettent le défilement direct sans recharger la page. **Masquer/afficher** si besoin ; en écran étroit, le panneau devient rétractable.
5. Chaque fiche porte une étape méthodologique et un bouton **Checklist**. Cocher **Terminé** ou **Non applicable** selon les vérifications réellement réalisées ; le total et les prochaines vérifications documentaires sont mis à jour. **Réinitialiser** efface les statuts de cette fiche pour le profil/machine actifs.
6. Pour corriger un classement, ouvrir **Modifier**, choisir l'**Étape méthodologique**, puis **Enregistrer**. L'attribution explicite a priorité sur le classement initial heuristique.

La consultation, la recherche, les variables, les fonctions Copier/Modifier, le coffre credentials et l'atelier Mission sont conservés.

## Données / sécurité

- Catalogue de **3 091 fiches** non modifié. Aucun script de cheat sheet n'est exécuté.
- Les états sont enregistrés dans SQLite, par **profil + machine + fiche + identifiant d'étape** ; sans machine, ils sont propres au profil.
- Une liste d'étapes **déterministe et statique** est construite par fiche, avec des contrôles transversaux et des compléments en fonction des mots-clés (AD, SMB, LDAP, Kerberos, Nmap, Web, Linux, Windows, pivot). C'est une **méthodologie indicative**, pas une revue experte exhaustive de chacun des 3 091 cas.
- Les correspondances ne prétendent pas identifier ni prouver une vulnérabilité.
- Les états et reclassements participent aux snapshots SQLite / exports complets du dashboard. Les secrets chiffrés du coffre restent exclus des exports ordinaires.
- Aucune connexion externe obligatoire, IA, scan, exploitation ou tâche en arrière-plan.
- L'OSCP impose de respecter les règles officielles ; ce logiciel personnalisé n'est pas certifié par OffSec.

## Tests

```bash
bash TESTER_AVATAR_V2.sh
```

Les tests Python/JS fonctionnent avec Python3 et Node. Les tests navigateur ont besoin de **Playwright + Chromium uniquement pour les essais**, pas pour l'utilisation normale du dashboard. En cas d'échec d'une dépendance de test, le lanceur continue d'être utilisable normalement.

Les originaux sont archivés dans `originaux/` et ne sont pas servis par l'application HTTP.
