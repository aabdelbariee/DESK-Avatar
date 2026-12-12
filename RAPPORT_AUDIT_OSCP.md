# Rapport d'audit — OSCP Desk Studio « Exam Safe »

**Date :** 26 octobre 2026  
**Périmètre :** la version `OSCP_Desk_Spec_v1` réellement disponible dans cette session, et la nouvelle édition `OSCP_Exam_Safe`.  
**Référence normative :** [OffSec OSCP+ Exam Guide](https://help.offsec.com/hc/en-us/articles/360040165632-OSCP-Exam-Guide), [OSCP+ Exam FAQ](https://help.offsec.com/hc/en-us/articles/4412170923924-OSCP-Exam-FAQ), [OffSec Exam FAQ](https://help.offsec.com/hc/en-us/articles/24828221457940-OffSec-Certification-Exam-FAQ), consultés le 26 octobre 2026.

## 1. Avis de conformité

Cette édition est **conçue pour limiter les risques** : uniquement consultation de documentation locale, variables, édition, notes, profils, copie de texte et stockage SQLite. **Ce n'est pas une certification d'OffSec** ni une garantie absolue d'acceptation par un proctor. L'utilisateur reste responsable de respecter les règles OffSec au moment de l'examen. Toute activité doit se faire sur l'ordinateur partagé avec le logiciel de proctoring.

Le guide OSCP+ interdit notamment les chatbots IA, SQLmap / SQLninja et outils similaires d'exploitation automatique, les scanners massifs de vulnérabilités, ainsi que certains logiciels commerciaux. Metasploit et Meterpreter sont limités à **une machine cible**. Il autorise l'utilisation des notes et de ressources documentaires, ainsi que plusieurs outils d'énumération manuelle. La présence d'une commande dans une fiche n'est pas en soi son exécution : il faut distinguer les notes passives d'une fonctionnalité d'automatisation active.

## 2. Périmètre technique vérifié

- **61 fichiers potentiellement exécutables ou structurants** de l'ancien tableau de bord inventoriés (HTML, CSS, JS, Python, shell). Voir `AUDIT_INVENTAIRE_COMPLET.csv` avec chemin, SHA-256 et signaux par type.
- **28 fichiers originaux** conservés à l'octet près, comparés par SHA-256 (voir `MANIFEST_ORIGINAUX.csv`). Ce nombre inclut fichiers macOS annexes et scripts archivés : ils ne sont pas servis au navigateur.
- **10 copies statiques de guides**, dont les scripts, attributs événementiels et intégrations interactives ont été retirés. Le texte restant est consultable ; les cartes issues d'anciens JavaScript restent consultables via la bibliothèque centrale.
- **3 091 fiches indexées** (3 052 extraites, 39 compléments), conservées comme données textuelles et non comme code exécuté.
- Vérification statique de l'absence de dépendance runtime à un CDN, d'appel `subprocess`, de commandes de pentest exécutées et de connexion WebSocket/EventSource côté nouveau portail.

Les comptages de chaînes tels que `https://`, `sqlmap`, `subprocess` dans les sources anciennes **ne prouvent pas leur exécution** : beaucoup proviennent d'exemples ou de documentations. L'audit de sécurité se fonde donc également sur les appels réels et routes disponibles.

## 3. Modifications : supprimé / conservé / incertain

| Élément | Décision Exam Safe | Motivation |
|---|---|---|
| `/api/tools/check`, `safe_tool_check`, `subprocess.run` | **Supprimés du nouveau serveur** | Aucun lancement de programmes tiers, même pour `--help`. |
| `AUDIT_KALI.sh`, inventaire `~/Desktop/script`, `/api/scripts` | **Non exposés ni exécutés** | À utiliser éventuellement avant l'examen dans l'édition de développement seulement. |
| Assistant IA, appels à LLM/cloud | **Absents** | Interdiction OffSec des chatbots IA. |
| Scan automatique, auto-exploitation, cron/tâches de fond | **Absents** | Aucune exécution de commande système/de pentest depuis l'application. |
| Outils externes / CDN / polices distantes | **Absents** | Tous les actifs du nouveau tableau de bord sont locaux. |
| HTML originaux avec JavaScript interactif | **Conservés uniquement dans l'archive `originaux/` non servie** | Préserver sans exécuter ; les copies de lecture sont statiques. |
| Documentation, recherche, catégories, filtres | **Conservés** | Usage documentaire ouvert par OffSec. |
| Variables `$ip`, `$domain`, `$kali` et profils | **Conservés** | Substitution textuelle uniquement et blocage des variables requises manquantes. |
| Copie de commandes | **Conservée, avec garde-fous** | Aucun lancement automatique ; garde textuelle conservatrice sur appels directs d'outils bannis. |
| Édition des fiches, notes propres à chaque profil | **Conservées** | SQLite sur disque, écritures uniquement à la demande de l'utilisateur. |
| Export/import JSON | **Conservé** | Fichiers locaux et action explicite ; pas d'envoi cloud. |
| Coffre à secrets | **Retiré de l'édition** | Éviter la conservation de mots de passe et secrets sensibles ; pas de champ `$password` persistant. |
| Rapports auto-enrichis ou assistants de dépannage | **Non inclus** | Éviter toute activité proactive ou assistance en temps réel. |
| Utilisation d'un serveur Python localhost sous proctoring | **À confirmer si nécessaire** | Non listé comme interdit en soi ; OffSec ne préapprouve pas toutes les applications personnalisées. |
| Modèles historiques de commandes offensives | **Présents comme références textuelles** | Les règles d'exécution restent à respecter manuellement. |

## 4. Sécurité et comportement réel du nouveau code

- `server.py` est basé uniquement sur la bibliothèque standard de Python 3, lié explicitement à `127.0.0.1`, avec routes statiques **en liste blanche**. `/server.py`, `/originaux/...`, `/AUDIT_KALI.sh` et `/api/tools/check` sont inaccessibles depuis le navigateur.
- Seules les API nécessaires aux profils, notes, modifications et sauvegardes sont disponibles. Les écritures requièrent un en-tête dédié et vérification de l'origine HTTP ; pas d'API d'exécution de commandes.
- En-têtes CSP stricts : scripts, styles et connexions limités à la même origine ; images en ligne locales autorisées ; `object-src`, frames, ressources distantes non activées.
- `assets/catalog.json` stocke des commandes comme **chaînes de texte**. Les entrées sont échappées avant leur insertion dans la page ; aucune `eval` ou fonction de lancement n'est associée au bouton Copier.
- Les mots de passe et tokens ne sont pas des champs persistants. Un placeholder `$password` reconnu reste non résolu, ce qui bloque la copie « prête à l'emploi ».
- Les changements résident dans `.local_data/exam_safe.sqlite3`, sans modification du dossier original. Export JSON explicite. **Attention : les notes libres peuvent contenir des secrets si l'utilisateur en saisit, et l'export n'est pas chiffré.** Éviter d'y enregistrer des secrets.
- La garde empêchant la copie de certains outils bannis est **heuristique** : elle n'analyse pas la sémantique de toutes les commandes et ne remplace pas les règles officielles. Aucune fiche n'est présentée comme techniquement validée sur un laboratoire.

## 5. Tests réalisés et limites

| Test | Résultat | Environnement |
|---|---|---|
| Python `unittest` : refus d'API risquées et d'accès privé | PASS | Linux isolé Python 3.13, 26/10/2026 |
| Profils indépendants / notes propres aux profils / SQLite | PASS | Linux isolé Python 3.13, 26/10/2026 |
| Édition, réinitialisation, export/import / persistance disque | PASS | Linux isolé Python 3.13, 26/10/2026 |
| Refus de configuration contenant des métacaractères | PASS | Linux isolé Python 3.13, 26/10/2026 |
| Audit AST serveur : aucun import d'outil de lancement | PASS | Linux isolé Python 3.13, 26/10/2026 |
| Tests JavaScript des variables et de la garde OSCP | PASS | Node.js isolé, 26/10/2026 |
| Intégrité des 28 originaux SHA-256 | PASS | Analyse locale, 26/10/2026 |
| Absence d'éléments actifs dans les copies statiques | PASS | Analyse HTML, 26/10/2026 |
| Test graphique Chromium de bout en bout | **NON VALIDÉ ICI** | Accès HTTP bloqué par la politique du navigateur de test (`ERR_BLOCKED_BY_ADMINISTRATOR`). Script fourni pour exécution avant examen sur l'ordinateur de l'utilisateur. |
| Compatibilité du nouveau serveur avec macOS / Kali de l'utilisateur | **À VALIDER** | Non exécuté sur ses appareils. |
| Autorisation explicite de cette application personnalisée par OffSec | **NON FOURNIE** | À confirmer auprès d'OffSec si nécessaire. |

## 6. Procédure recommandée le jour de l'examen

1. Avant l'examen, installer le ZIP, exécuter les tests et vérifier le mode avion / réseau déconnecté tout en gardant le serveur local fonctionnel. Ne pas lancer le script de diagnostic Kali pendant l'examen.
2. Lancer uniquement `python3 server.py --port 8766` sur l'ordinateur qui diffuse l'écran au proctor ; naviguer vers `http://127.0.0.1:8766`.
3. Ne pas ouvrir les sources `originaux` dans un navigateur pendant l'examen : seules les pages `/guides/` sont transformées en lecture statique.
4. Ne pas ouvrir de chatbot IA, de service distant d'assistance ou d'automatisation. Ne pas exécuter de commande d'outil interdit en copiant une fiche.
5. Vérifier, avant usage, que toute commande et outil exécuté manuellement correspond aux règles OffSec ; Metasploit/Meterpreter sont strictement limités.
6. Si la politique du proctoring interdit l'exécution de ton serveur Python personnalisé ou si un proctor formule une objection, **arrêter le serveur et consulter les notes statiques** après clarification. Ne pas contourner le proctoring.

**Conclusion :** architecture minimaliste, passive et sans automatisation offensive, sensiblement moins risquée que le portail initial. Validation réglementaire formelle non garantie.
