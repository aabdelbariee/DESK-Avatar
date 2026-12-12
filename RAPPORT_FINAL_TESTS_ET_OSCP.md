# OSCP Desk Studio — Rapport de validation, périmètre et limites

**Date :** 26 octobre 2026  
**Édition :** Exam Safe / Mission Workspace (offline)

## Bilan des modules (F21–F34)

| Module | Implémentation effective | Validation réalisée | Limite importante |
|---|---|---|---|
| F21 What Next? | Arbres documentaires prédéfinis, branche choisie par l'utilisateur, liens vers les fiches, prise de notes | Navigation UI réelle | Pas d'inférence de vulnérabilité |
| F22 Command Palette | Ctrl/⌘+K, recherche plein texte et filtre Phase | Chromium relais + JS | Classement simple par correspondance, pas de ranking sémantique |
| F23 Command Preflight | Variables manquantes, contrôle textuel restrictions et syntaxes historiques connues | JS, navigateur | Pas de parser exhaustif shell, pas de validation Kali |
| F24 Evidence Matcher | Import manuel de .txt/.log/.xml/.json, recherche littérale d'un terme choisi, liens et notes | Interface Chromium + modèle texte | Pas d'analyse automatique de vulnérabilité |
| F25 Failure Navigator | Catalogue d'erreurs, vérifications et alternatives statiques | UI et références | Couverture non exhaustive |
| F26 Workflow Checkpoints | Checklist par machine/profil, statuts persistants | Backend et Chromium | Validation manuelle |
| F27 Proof Guard | Checklist preuve + IP + capture + soumission manuelle | Backend et Chromium | Ne lit jamais local.txt/proof.txt ni ne soumet le flag |
| F28 AD Permission Matrix | GenericAll/GenericWrite/WriteDacl/etc., prérequis, accès aux fiches | UI test | Ne calcule pas les chemins d'attaque |
| F29 PrivEsc Signal Decoder | Indicateurs WinPEAS/LinPEAS prédéfinis, prérequis, fiches | UI test | Pas de validation d'exploitation |
| F30 Timebox & Attempt Journal | Début/fin manuels, historique et statut SQLite | Backend, tests UI | Aucun minuteur ni automation de suivi en arrière-plan |
| F31 Pivot Planner | Machines, routes et pivots saisis et sauvegardés manuellement | Backend, UI | Ne crée ni tunnel ni route réseau |
| F32 Results Diff | Comparaison locale de lignes par multiensemble | Test Chromium | Ne tient pas compte de l'ordre des lignes |
| F33 Session Recovery | Profil et machine/onglet actifs persistants, snapshots restaurables | Backend, Chromium | Le snapshot SQLite n'écrase pas les originaux externes |
| F34 OSCP Compliance Guard | Contrôle textuel des commandes restreintes, avertissements, doublons exacts non destructifs | JS + navigateur | Filtrage non exhaustif, pas une certification OffSec |

## Validations techniques effectuées

**Plateforme réellement utilisée pour ces tests :** Linux isolé, Python 3.13.5, Node.js 22.16.0, Chromium 144.0.7559.96 (pas Kali Linux de l'utilisateur). **Date :** 26 octobre 2026.

- **5 tests** du backend historique Exam Safe : routes privées, profils, import/export, sauvegardes, non-exécution.
- **4 tests** du filtre Phase, y compris une migration d'ancien schéma SQLite.
- **5 tests** du nouveau backend : séparation des machines, versions et conflits, suppression/restauration, snapshot complet, reporting.
- **2 tests JavaScript** de variables, blocage copie, tags de phase et migration.
- **1 scénario navigateur Chromium**, avec plusieurs sous-vérifications : 8 onglets, CRUD machine, ajout de tentative, checklist, matrice AD, diff de résultats, création de snapshot, variables et palette, sans erreur JavaScript observée ; **mobile 420 px : débordement horizontal de 0 px**.
- **28/28 fichiers originaux** identiques par SHA-256 à l'édition Exam Safe + Phases ; catalogue de **3 091 entrées**.
- Aucun appel à un serveur Internet nécessaire : HTML/CSS/JS/images locaux, Python standard library, SQLite.
- Modules backend de production sans `subprocess`, `requests`, `httpx`, clients réseau externes, LLM, scan ni tunnel.

**Limite du test Chromium :** la politique de mon environnement bloque la navigation HTTP du navigateur, même sur localhost. Pour tester l'interface, le navigateur a utilisé les fichiers HTML/JS/CSS réels et un relais local vers **le véritable backend Python lancé dans un dossier temporaire**, plutôt qu'un navigateur connecté par son propre réseau. Ce test est plus proche d'un test d'intégration qu'un test GUI réseau de bout en bout sur Kali.

## À valider avant l'examen

1. **Sur ton Kali** : Python, démarrage `OUVRIR_SUR_KALI.sh`, permissions du dossier, SQLite, tests UI réels, import de sauvegarde existante.
2. **Outils Kali** : pas de diagnostic en mode examen ; leur présence et leur version doivent être contrôlées manuellement avant l'examen avec l'audit que tu as déjà réalisé.
3. **Syntaxes** : les 3 091 blocs de commandes ne sont pas individuellement vérifiés en laboratoire ; les correspondances historiques Impacket/NetExec/BloodHound sont documentées, pas remplacées aveuglément.
4. **Command Preflight** : pas de parseur complet Bash/Zsh/CMD/PowerShell ; ne considère pas une commande marquée « prête à copier » comme « testée sur une cible ».
5. **OffSec** : la conformité officielle d'un logiciel personnalisé n'est **pas** garantie ni certifiée. Ne pas utiliser les fonctions ambiguës d'analyse documentaire si elles sont jugées hors du périmètre autorisé. Revoir les règles le jour J.
6. **Confidentialité** : notes/résultats libres peuvent contenir des secrets non détectés. Les snapshots et exports JSON de données de travail ne sont **pas chiffrés** ; ne stocke pas d'informations de compte réelles ni de tokens.
7. **Tests complets exhaustifs** : tous les états possibles de tous les boutons, chemins d'import, erreurs navigateur, systèmes d'exploitation et 3 091 commandes n'ont pas été testés exhaustivement.

## Fonctions désactivées / non intégrées en Exam Safe

- Aucune IA/chatbot/LLM interactif ; aucun service cloud ou télémétrie.
- Aucune détection automatique d'outils, `subprocess`, commande système, scan, exploitation, tunnel ou chemin d'attaque actif.
- Aucune récupération ou soumission automatique de flags.
- Evidence Matcher limité à la **recherche littérale déclenchée manuellement**, et les modules AD/PrivEsc à un catalogue de vérifications documentaires.
- Les HTML sources originaux restent hors des routes HTTP, mais sont fournis intégralement dans `originaux/` et peuvent être consultés séparément si nécessaire, avec les précautions appropriées.

## Références officielles utilisées

- OSCP+ Exam Guide, mise à jour 21 octobre 2026 : https://help.offsec.com/hc/en-us/articles/360040165632-OSCP-Exam-Guide
- OSCP+ Exam FAQ : https://help.offsec.com/hc/en-us/articles/4412170923924-OSCP-Exam-FAQ
- AI Usage Policy, mise à jour 1 juillet 2026 : https://help.offsec.com/hc/en-us/articles/35549468971156-AI-Usage-Policy-in-OffSec-Exams

La disponibilité et la conformité de cette application pendant une épreuve nécessitent la vérification des règles applicables à ta session. L'édition Exam Safe ne constitue pas une approbation OffSec.
