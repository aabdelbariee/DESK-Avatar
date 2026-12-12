# DESK Avatar v2 — Recette de la mise à jour dynamique

**Date :** 26 octobre 2026. **Source :** `DESK_Avatra_v2_Kali_Corrige_Complet.zip` (copie de travail, jamais remplacé). **Milieu testé :** Linux isolé/Python 3, Node.js et Chromium via relais Python vers le vrai serveur local. Aucun test exécuté sur le Mac de l'utilisateur pour cette nouvelle édition.

## Problèmes détectés dans le socle

1. La recherche utilisait un simple `includes()` : pas de synonymes, donc `exploit` ne retrouvait pas nécessairement Evil-WinRM.
2. Les champs de profil mettaient à jour les commandes rapides, mais pas les listes déjà visibles ; en outre ils ne s'enregistraient que lors d'un clic manuel.
3. `password` était explicitement bloqué ; aucun coffre chiffré ni sélection d'identifiants par lab.
4. Plusieurs pages possédaient des index de recherche différents.

## Corrections apportées

- **Recherche** : index déterministe commun, titres/code/descriptions/tags/catégories/phases, accents normalisés, synonymes (avec priorité de titre), combinable avec le filtre Phase. Exemple test : `exploit` → « Evil-WinRM : connexion » parmi les premiers résultats.
- **Variables** : synchronisation sur la frappe, redessin des listes et commandes rapides, persistance SQLite automatique avec délai de 600 ms, en plus du bouton Enregistrer. Affectations fixes simples `export IP='...'` corrigées seulement *dans la copie générée*, pas dans la source. Analyse syntaxique shell partielle ; les commandes multi-shell restent à revoir.
- **Credentials** : chiffrement côté navigateur AES-GCM 256 bits + PBKDF2/SHA-256 320 000 itérations, sel par lab ; secret et métadonnées d'identité chiffrés avant SQLite. Les profils et machines sont cloisonnés et une clé déchiffrée n'est conservée qu'en RAM. Modèles de commandes pour Evil-WinRM, NXC et Impacket, copiables uniquement sur clic humain. Les mots de passe complexes intégrés au champ `user:password@host` d'Impacket sont désactivés dans ce modèle si `:` ou `@` est présent.
- **Export** : aucune donnée du coffre dans `/api/export` ; les snapshots SQLite conservent les credentials chiffrés. Les autres notes/profils restent en clair dans SQLite.
- **Serveur** : aucune fonction d'exécution de cible, uniquement HTTP local et écriture de données.

## Tests réellement exécutés

| Test | Résultat | Périmètre |
|---|---|---|
| Tests historiques Python | 19/19 réussis | API, profils, édition, restauration, journaux |
| Nouveaux tests backend du coffre | 3/3 réussis | Accès chiffré, isolation par profil et machine, refus d'export ordinaire |
| AES-GCM et PBKDF2 réels via Node WebCrypto + HTTP local | 1/1 réussi | Chiffrement, phrase correcte/fausse, verrouillage, déchiffrement et isolation |
| Tests Node existants | 3/3 réussis | Interpolation, filtres, garde-fous |
| Index déterministe (`exploit`) | Réussi | Recherches dans les 3 091 fiches |
| Chromium avec vrai backend via relais | Réussi | Recherche, IP persistée, profil A/B, copie, éditeur, 8 onglets et mobile |
| Test Cyberpunk Chromium séparé | Réussi | Page principale et Mission, affichage mobile |
| Fichiers originaux | 28/28 identiques | SHA-256/octets |
| Catalogue | 3 091/3 091 identiques | SHA-256 identique à la version fournie |
| Navigateur direct vers localhost sur Mac | **Non testé** | Machine de l'utilisateur inaccessible |
| Cohérence de 3 091 commandes sur Kali | **Non testé par exécution** | Syntaxe et sémantique non toutes vérifiées |
| Certification de conformité OSCP par OffSec | **À confirmer** | Pas d'approbation formelle |

## Limites et risques connus

- Le coffre emploie le stockage chiffré : **une phrase maîtresse perdue rend les secrets irrécupérables**.
- Un secret copié dans une ligne de commande pourrait apparaître dans l'historique shell, le presse-papiers ou la liste des processus. Effacer ces traces après les labs et ne pas copier de secrets d'examen dans une application distante.
- L'analyse des commandes shell ne certifie **pas** toutes les syntaxes/options Kali. Les commandes en PowerShell/CMD et les vieilles commandes d'autres outils restent à examiner.
- Les exports JSON ordinaires ne contiennent pas le coffre. Pour sauvegarder les identifiants chiffrés, sauvegarder le fichier SQLite (avec WAL si le serveur tourne, ou via backup SQLite propre).
- L'utilisation de ce logiciel personnalisé en examen doit respecter les règles OffSec à la date de l'examen ; aucune automatisation d'exploitation n'est fournie.
