# OSCP Desk Studio — Cahier des charges d'évolution fonctionnelle et technique

**Version :** 1.1 — proposition, non implémentée  
**Date :** 26 octobre 2026  
**Statut :** à valider avant tout développement  
**Périmètre :** 14 modules F21–F34, en complément des fonctions F01–F20 du cahier des charges précédent  
**Instruction de conservation :** aucun fichier, commande, profil ou donnée utilisateur ne doit être modifié pendant cette phase de spécification.

## 0. Résumé exécutif

OSCP Desk Studio doit évoluer d'une bibliothèque de cheat sheets vers un **assistant documentaire et méthodologique déterministe, hors ligne et entièrement piloté par le pentester**, sans devenir un agent d'exploitation. Les fonctionnalités existantes (recherche, Phase, profils, variables, Copier/Modifier, SQLite, notes) seront réutilisées et non dupliquées. Les 14 modules serviront à relier **observation → hypothèse → vérification manuelle → fiche/commande → résultat → preuve → prochaine décision**.

**Contraintes absolues :** pas d'IA/LLM interactif ; aucun `subprocess`, shell, scan, exploitation, lancement de tunnel ou action réseau vers une cible depuis la version Exam Safe ; aucun upload/telemetry ; import et analyse de fichiers uniquement après action explicite ; tout résultat automatisé se limite à l'indexation documentaire et ne constitue pas une découverte de vulnérabilité ; séparation des labs et des secrets ; originaux conservés et restaurables. Un libellé « Exam Safe » n'est pas une certification OffSec.

**Références normatives à revalider avant l'examen :**
- OSCP+ Exam Guide : https://help.offsec.com/hc/en-us/articles/360040165632-OSCP-Exam-Guide (mise à jour du 21 octobre 2026)
- OSCP+ Exam FAQ : https://help.offsec.com/hc/en-us/articles/4412170923924-OSCP-Exam-FAQ
- AI Usage Policy in OffSec Exams : https://help.offsec.com/hc/en-us/articles/35549468971156-AI-Usage-Policy-in-OffSec-Exams
- OSCP+ Reporting Requirements : https://help.offsec.com/hc/en-us/articles/360046787731-OSCP-Reporting-Requirements

**Interprétation prudente :** notes, recherche locale, édition et checklists manuelles sont compatibles avec un outil documentaire ; les composants qui infèrent automatiquement des chemins d'exploitation à partir de sorties ou de graphes doivent rester **désactivés dans Exam Safe** jusqu'à clarification. Les restrictions OffSec visent notamment les outils d'exploitation automatique, scanners massifs, chatbots/LLM et certains usages de Metasploit. L'utilisateur reste responsable du respect des règles.

## 1. Situation existante et stratégie d'intégration

Les versions précédentes du projet disposent déjà de : catalogue de 3 091 fiches (compte indiqué par la version précédente, à recompter lors de la migration), catégories, filtre Phase, recherche, profils indépendants, variables dynamiques, Copier/Modifier, notes, SQLite local, sauvegarde, édition versionnée et édition Exam Safe. Il ne faut **pas** créer un second moteur de recherche, un second registre de variables ou une seconde base de profils.

### 1.1 Invariants de données

- Chaque fiche possède un identifiant stable, indépendant de son titre ou de sa position dans les résultats.
- Les commandes originales et leurs sources sont immuables ; les changements se font par versions/overlays explicitement publiés.
- Une fiche peut appartenir à plusieurs phases, outils, plateformes et règles de décision.
- Un profil possède ses cibles, observations, preuves, tentatives et variables, sans héritage implicite d'un autre profil.
- Une observation contient sa provenance, la date, la cible, la méthode de collecte, une citation de l'extrait et un niveau de confiance **humain**.
- Aucun secret (mot de passe, ticket, hash sensible, token) ne doit être mis dans les index de recherche, logs d'erreurs, télémétrie, URLs ou export non chiffré. Le coffre chiffré reste un composant distinct.

### 1.2 Modes de fonctionnement

**Exam Safe :** édition/recherche, checklists, index documentaire, association manuelle de observations aux fiches, modèles de commandes, notes, preuves, diff textuel explicite. Zéro lancement d'outil, analyse réseau, suggestions générées par IA, scoring automatique de vulnérabilités, écoute active de terminal ou ingestion en arrière-plan.

**Lab (hors examen) :** peut proposer des fonctions supplémentaires après revue et activation explicite. Ce cahier des charges n'autorise pas leur implémentation automatique. Les statuts de compatibilité OffSec sont provisoires.

## 2. Catalogue détaillé des 14 modules

Pour chaque fiche ci-dessous : gain de temps = **hypothèse à mesurer** en tests utilisateur, jamais une promesse.

### F21 — What Next? : arbre de décision documentaire

- **Priorité :** indispensable ; **difficulté :** moyenne ; **compatibilité :** conforme *si* règles statiques, déclenchement manuel et liens documentaires ; **incertaine** si le logiciel déduit de lui-même une exploitabilité.
- **Problème :** l'utilisateur doit consulter plusieurs guides pour transformer une observation en plan de vérifications.
- **Entrées :** type d'observation saisi ou sélectionné manuellement (service, port, permission, plateforme), cible et phase actives ; pas de scan intégré.
- **Fonctionnement :** arbre versionné rédigé à l'avance (`condition`, `question`, `prérequis`, `fiche liée`, `vérification suggérée`, `issue`). Le parcours se poursuit uniquement lorsque l'utilisateur choisit une branche ou confirme une observation ; les suggestions sont présentées comme **hypothèses**, non comme exploitation garantie.
- **Sorties :** checklist ordonnée, fiches associées, alternatives et lien « noter le résultat ».
- **Exemple :** ports 88/389/445 signalés manuellement → vérifier domaine/contrôleur, accès SMB/LDAP, comptes disponibles, puis consulter les fiches Kerberos/BloodHound.
- **Gain cible :** 2–5 minutes par réorientation, car plusieurs recherches deviennent un parcours local guidé.
- **Règles d'échec :** ne jamais inférer « AD exploitable » de ports ouverts ; toujours afficher la condition manquante.
- **Acceptation :** choix manuel → parcours reproductible ; règle incorrecte modifiable/versionnée ; aucun `fetch` extérieur ni subprocess ; résultat explicable par identifiants des règles suivies.

### F22 — Command Palette universelle

- **Priorité :** indispensable ; **difficulté :** faible à moyenne ; **compatibilité :** conforme.
- **Problème :** recherche lente dans de longues fiches ; trop de navigation par menus.
- **Fonctionnement :** palette `Ctrl/⌘+K` réutilisant le moteur d'index existant ; recherche par nom, outil, permission, synonyme, code d'erreur, port, phase et plateforme ; aperçu du passage et ouverture à l'ancre de la commande. Filtres de phase/profil existants maintenus.
- **Exemple :** `backup win` montre SeBackupPrivilege et ses prérequis ; `ldap resolve` montre les erreurs BloodHound liées à DNS.
- **Gain cible :** fiche trouvée en moins de 5 secondes, contre des recherches manuelles multiples.
- **Acceptation :** navigation intégralement au clavier ; recherche par contenu sans faux résultat entre profils privés ; temps de réponse médian cible <150 ms sur corpus chargé et P95 <300 ms sur machine de référence à définir.

### F23 — Command Preflight (validation statique avant copie)

- **Priorité :** indispensable ; **difficulté :** élevée ; **compatibilité :** conforme tant qu'il ne lance aucun programme.
- **Problème :** variables manquantes, mauvais guillemets, binaire historique, IP de mauvais lab, shells incompatibles.
- **Fonctionnement :** enrichit le moteur de template déjà présent : AST de placeholders **uniquement connus** (`{{ip}}`, `$ip`, `${domain}`...), schéma des paramètres obligatoires, contexte (`Kali Bash`, `macOS Zsh`, `Windows CMD`, `PowerShell`, `cible Linux/Windows`), dépendances déclarées, contraintes de versions et politique de copie.
- **États :** `prêt-à-copier`, `valeur-manquante`, `shell-incompatible`, `dépendance-non-confirmée`, `syntaxe-historique`, `outil-interdit-en-examen`.
- **Exemple :** `nmap -sV -sC {{ip}}` avec profil Return → commande affichée `nmap -sV -sC 10.129.95.241`. Une variable obligatoire absente bloque la copie ; pas de remplacement arbitraire.
- **Règles :** ne jamais exécuter `--help`; statut version outil importé depuis l'audit **pré-examen**, avec sa date et provenance ; quoting adapté au shell, et aucune interpolation via `eval` ou `innerHTML` non sécurisé. Les credentials masqués ne sont pas injectés silencieusement.
- **Gain cible :** 1–5 minutes par erreur évitée.
- **Acceptation :** 100 % des placeholders définis résolus ; placeholders inconnus non supprimés ; tentative de copie bloquée en cas de variable obligatoire absente ; profil changé → valeurs changées immédiatement dans toutes les vues.

### F24 — Evidence Matcher : rapprochement documentaire passif

- **Priorité :** utile ; **difficulté :** élevée ; **compatibilité :** **incertaine** pour inférence d'exploitabilité ; version Exam Safe limitée à recherche textuelle/étiquetage explicite et correspondances déterministes.
- **Problème :** sorties Nmap/PEAS/BloodHound longues, difficulté à rejoindre les notes pertinentes.
- **Fonctionnement Exam Safe :** utilisateur colle/sélectionne localement un résultat ; extraction contrôlée de **termes** (noms de privilèges, services, codes d'erreur), affichage de passages avec correspondances littérales, explications des règles, confirmation humaine. Pas de score de vulnérabilité, pas d'import automatique ou de capture de terminal.
- **Exemple :** `SeBackupPrivilege` dans une sortie WinPEAS → lien vers la fiche déjà existante, plus avertissement « privilège identifié ≠ exploitation démontrée ».
- **Gain cible :** 3–8 minutes par sortie volumineuse.
- **Acceptation :** importer une sortie locale ne lance aucun outil ; provenance/extrait visibles ; mise en évidence réversible ; analyser un fichier de données ne modifie jamais la cible ni la source ; blocage d'HTML/JS contenu dans les rapports importés.
- **Point à confirmer :** acceptabilité par OffSec du tri automatique d'hypothèses offensives ; désactivation par défaut de tout score, recommandation automatique ou décision de technique.

### F25 — Failure Navigator : arbre de dépannage

- **Priorité :** indispensable ; **difficulté :** moyenne ; **compatibilité :** conforme si catalogue statique.
- **Problème :** répétition des mêmes essais après `STATUS_LOGON_FAILURE`, erreur LDAP DNS, WinRM refusé ou erreur de syntaxe.
- **Fonctionnement :** catalogue versionné `signature_erreur → causes_possibles → vérifications manuelles → alternatives → liens`. L'utilisateur choisit l'erreur ; le moteur n'exécute pas de réparation.
- **Exemple :** `Failed to resolve LDAP server IP` → vérifier DNS, `/etc/hosts`, FQDN et `-dc`/`-ns` de BloodHound avant une nouvelle collecte.
- **Gain cible :** 5–15 minutes par blocage complexe.
- **Acceptation :** chaque message affiche au moins une vérification et une condition d'applicabilité ; le bouton « essayer une autre méthode » n'exécute rien ; choix enregistrable dans le journal de tentatives.

### F26 — Workflow Checkpoints : jalons par machine

- **Priorité :** indispensable ; **difficulté :** moyenne ; **compatibilité :** conforme.
- **Problème :** oublis d'étapes lors des transitions entre reconnaissance, accès initial et élévation.
- **Fonctionnement :** checklists versionnées par OS/contexte, liées à la cible active et à la Phase actuelle ; tâches `à faire / fait / non applicable / bloqué`, avec justification et preuve associée ; aucune validation automatique par le réseau.
- **Exemple :** accès initial Windows marqué confirmé → checklist d'énumération locale, services, privilèges, politiques et preuves.
- **Gain cible :** 2–5 minutes de réorientation par machine et moins d'oublis.
- **Acceptation :** l'état d'une machine A ne s'affiche pas comme complété sur B ; transitions manuelles et réversibles ; liens exacts vers les fiches sans copie de leur contenu.

### F27 — Proof Guard : contrôle documentaire des preuves

- **Priorité :** indispensable ; **difficulté :** faible à moyenne ; **compatibilité :** conforme, si aucune récupération automatique de flag.
- **Problème :** preuve manquante, capture insuffisante, oubli de soumission au panneau OffSec.
- **Fonctionnement :** checklist manuelle par machine/objectif : contenu du flag lu dans shell interactif à l'emplacement original, IP visible dans capture, chemin et contexte, capture enregistrée, soumission OffSec effectuée, étapes consignées pour rapport ; pas de lecture de flags, aucune soumission automatique.
- **Exemple :** fiche d'une cible Linux exige confirmation utilisateur pour capture `proof.txt` + IP, et état de soumission.
- **Gain cible :** 3–10 minutes de revue documentaire et surtout diminution du risque de perte de points.
- **Acceptation :** ne jamais marquer `preuve vérifiée` sans confirmation explicite ; possibilité de signaler une capture manquante ; rappel des règles OffSec avec lien et date.

### F28 — AD Permission Matrix : permissions BloodHound CE

- **Priorité :** indispensable ; **difficulté :** moyenne à élevée ; **compatibilité :** conforme si index statique/consultation, **incertaine** si calcul automatique de chemins d'attaque.
- **Problème :** dispersion des prérequis pour GenericAll, GenericWrite, WriteDacl, WriteOwner, AddMember, DCSync, délégations et droits de réplication.
- **Fonctionnement :** matrice de permissions et objets, chacune liée à : effet documenté, prérequis, restrictions, contexte requis, commandes de vérification, alternatives, erreurs, références, impacts et risques. Liens vers les pages AD existantes, pas de duplication de commandes.
- **Exemple :** relation `WriteDacl` choisie manuellement → afficher quel objet est concerné et quelles permissions doivent être confirmées avant toute méthode documentée.
- **Gain cible :** 2–7 minutes par relation.
- **Acceptation :** chaque relation a identifiant unique, prérequis et source ; aucun abus LDAP ou calcul de chemin exécuté par le dashboard ; aucune relation détectée n'est automatiquement marquée comme exploitable.

### F29 — PrivEsc Signal Decoder : index WinPEAS/LinPEAS

- **Priorité :** utile ; **difficulté :** moyenne ; **compatibilité :** conforme pour consultation statique, incertaine pour interprétation automatisée d'exploitabilité.
- **Problème :** indicateurs colorés PEAS difficiles à contextualiser.
- **Fonctionnement :** bibliothèque `indicateur → interprétation → validation manuelle → fiche → limites`. Séparation stricte entre « détecté », « condition plausible », « confirmé » et « testé en lab ».
- **Exemple :** ligne SUID inhabituelle → rappel du propriétaire, environnement, permissions effectives et condition de fonctionnement ; lien GTFOBins approprié, sans exécution.
- **Gain cible :** 3–6 minutes par indicateur.
- **Acceptation :** pas de verdict automatique root/SYSTEM ; validation humaine obligatoire ; version du signal et système consignés.

### F30 — Timebox & Attempt Journal : tentatives traçables

- **Priorité :** indispensable ; **difficulté :** faible à moyenne ; **compatibilité :** conforme.
- **Problème :** répétitions inutiles et temps disproportionné passé sur une seule piste.
- **Fonctionnement :** journal par profil/cible : méthode, objectif, heure début/fin, commande modèle non secrète, résultat, erreur, capture/référence, statut (`à vérifier`, `en cours`, `échec`, `confirmé`, `abandonné`), prochaine action. Minuterie locale optionnelle sans automatisation d'attaque.
- **Exemple :** après échec d'un chemin SMB, l'ancienne tentative est visible avec le code d'erreur, empêchant de répéter sans nouvel indice.
- **Gain cible :** 10–20 minutes économisées sur une longue session si le journal réduit les répétitions.
- **Acceptation :** pas d'inscription de secrets dans le journal ; pas de modification automatique d'état sans utilisateur ; export chronologique réversible et isolé par lab.

### F31 — Pivot Planner : plan de réseau manuel

- **Priorité :** utile ; **difficulté :** moyenne à élevée ; **compatibilité :** conforme si diagramme et commandes textuelles uniquement.
- **Problème :** confusion entre réseau local, cible, pivot, interface, ports et sens des tunnels.
- **Fonctionnement :** graphe dessiné à partir de machines/sous-réseaux saisis manuellement ; objets `hôte`, `interface`, `sous-réseau`, `liaison`, `route hypothétique`, `route vérifiée manuellement` ; liens vers Chisel, Ligolo-ng et SSH ; templates de commandes préparées mais jamais exécutées.
- **Exemple :** une machine intermédiaire est reliée visuellement à un réseau interne ; le planner montre les routes notées et les paramètres restant à renseigner.
- **Gain cible :** 5–15 minutes sur les labs nécessitant un pivot.
- **Acceptation :** aucun socket, proxy, VPN ou tunnel créé par l'application ; validation humaine des routes ; vues filtrées par cible.

### F32 — Results Diff : comparer deux sorties enregistrées

- **Priorité :** utile ; **difficulté :** moyenne ; **compatibilité :** conforme pour diff textuel local.
- **Problème :** résultats successifs difficiles à comparer.
- **Fonctionnement :** comparaison explicitement demandée entre deux textes/fichiers déjà importés : différences lignes, ajout, suppression, option de normaliser horodatages ; sans re-scan ni inférence de vulnérabilité.
- **Exemple :** comparaison de deux inventaires de services observés avant et après un changement d'accès.
- **Gain cible :** 2–5 minutes par comparaison.
- **Acceptation :** source A/B conservées ; diff reproductible ; données affichées comme texte non interprété ; aucun appel réseau externe.

### F33 — Session Recovery : reprise instantanée

- **Priorité :** indispensable ; **difficulté :** moyenne ; **compatibilité :** conforme.
- **Problème :** perdre le contexte après fermeture/plantage.
- **Fonctionnement :** état de session (profil, cible, phase, recherche, panneau, notes, tentatives, brouillon non secret) persisté en SQLite ; snapshots manuels versionnés ; dernier checkpoint restaurable après consentement. Mode dégradé lecture seule des guides si backend arrêté.
- **Exemple :** redémarrage → même cible, même fiche et la dernière piste ouverte sans IP provenant d'un autre profil.
- **Gain cible :** 5–15 minutes lors d'une interruption.
- **Acceptation :** fermeture et redémarrage préservent l'état ; crash simulé après transaction ne corrompt pas SQLite ; restauration partielle ou complète ; aucun secret exporté en clair.

### F34 — OSCP Compliance Guard : règles statiques et mise en garde

- **Priorité :** indispensable ; **difficulté :** faible à moyenne ; **compatibilité :** conforme pour avertissements statiques ; ne certifie rien.
- **Problème :** notes historiques contenant SQLmap/SQLninja, outils interdits, ou usages de Metasploit soumis à restrictions.
- **Fonctionnement :** fichier de règles statiques avec URL OffSec, date de lecture, catégorie `interdit / restreint / autorisé sous conditions / non évalué` et justification ; avertissement visible sur les fiches ; copie directe éventuellement bloquée pour les exemples nommément interdits dans le mode Exam Safe. Le moteur n'exécute pas de détection des outils du système.
- **Exemple :** fiche SQLmap historique conservée mais marquée « interdit pendant l'OSCP » ; une fiche Metasploit rappelle la limitation à une seule machine pour les modules restreints.
- **Gain cible :** faible en temps, élevé en prévention des erreurs réglementaires.
- **Acceptation :** liens officiels, date de validation et limites visibles ; absence d'affirmation « certifié OffSec » ; règle non reconnue affichée « non évalué », jamais « autorisé » par défaut.

## 3. Modèle de données proposé (SQLite)

Ne pas dupliquer les tables existantes `profiles`, `targets`, `commands`, `documents`, `phases`, `notes`, `snapshots` si déjà présentes : utiliser des migrations versionnées et tables complémentaires. Identifiants UUID/entiers stables et clés étrangères activées.

| Table logique | Champs essentiels | Cardinalité / contrainte |
|---|---|---|
| `kb_decision_rules` | id, version, input_kind, conditions_json, next_steps_json, provenance, active | règles statiques versionnées |
| `kb_command_metadata` | command_id, shell, platform, required_vars_json, tool_ids_json, compatibility_status | 1 à 1 sur commande existante |
| `kb_error_patterns` | id, signature, tool_id, causes_json, checks_json, source_url | erreurs de dépannage |
| `lab_observations` | id, profile_id, target_id, kind, summary, source_ref, collected_at, confirmed_by_user | aucune observation sans profil |
| `lab_artifacts` | id, profile_id, target_id, local_ref, type, sha256, imported_at, size | fichiers sous répertoire privé, sans upload |
| `observation_links` | observation_id, doc_id, match_type, rule_id, human_confirmed | n-n observation ↔ documentation |
| `lab_checkpoints` | id, target_id, template_id, status, updated_at, evidence_ref | isolé par cible |
| `lab_proofs` | id, target_id, flag_kind, screenshot_ref, verified_manual, submitted_manual, noted_at | aucun champ contenant un flag en clair par défaut |
| `ad_permission_catalog` | id, permission, object_type, prerequisites_json, notes, doc_refs_json | catalogue statique |
| `privesc_signal_catalog` | id, signal_pattern, os, docs_json, limitations_json | catalogue statique |
| `lab_attempts` | id, profile_id, target_id, technique_id, outcome, error_text_redacted, started_at, stopped_at, next_step | journal sans secrets |
| `network_nodes` / `network_edges` | profile_id, target_id, label, cidr, role, manually_verified | graphe manuel uniquement |
| `artifact_diffs` | id, left_ref, right_ref, created_at, options_json | n'insère pas de données privées dans le moteur de recherche global |
| `ui_session_state` | profile_id, user_local_id, target_id, phase_id, view_id, query, updated_at | isolé par profil |
| `compliance_rules` | id, tool_pattern, severity, message, official_url, reviewed_at, rule_version | catégorie inconnue = non évaluée |
| `module_audit_log` | id, timestamp, module, event, object_ref, result | événements non sensibles seulement |

**Isolation :** toute jointure et opération de lecture/écriture sur des objets de lab doit filtrer `profile_id`, et autant que possible vérifier `target_id`. Ne pas stocker `$password` dans SQLite ordinaire, ni inclure les secrets dans la sauvegarde par défaut. Une référence éventuelle au coffre doit être opaque et séparée.

## 4. Architecture technique

```
Navigateur local (HTML/CSS/JS)
    | Navigation, Command Palette, formulaires manuels, affichage compilé
    v
API HTTP locale Python (127.0.0.1)
    | validation d'entrées + autorisation locale + aucune exécution shell
    +--> SQLite (transactions, FK, WAL si pertinent, migrations)
    +--> Catalogue de fiches et liens documentaires (lecture seule)
    +--> Fichiers importés locaux privés (parse/diff à la demande)
    +--> Snapshots chiffrés si des données sensibles sont incluses
```

**Règles d'interface :** recherche et filtres réactifs sans rechargement ; une seule source d'état ; cache mémoire invalidé par `revision` ; rendu texte sûr (`textContent`) pour toute sortie d'outil ; validation stricte des modèles avant copie ; aucune exécution de commandes via boutons.

**API envisagée (noms indicatifs, pas encore implémentés) :**
- `GET /api/v1/search?q=...&phase=...&profile_id=...` : recherche de fiches, sans renvoyer de secret.
- `POST /api/v1/commands/preview` : compiler un template pour le profil actif et retourner les erreurs structurées ; jamais exécuter.
- `GET /api/v1/decision-rules/{id}` ; `POST /api/v1/decision-traces` : parcourir/enregistrer les décisions manuelles.
- `POST /api/v1/observations` ; `POST /api/v1/observations/{id}/links` : observations et associations humaines.
- `POST /api/v1/artifacts/import` : import explicitement déclenché, local, taille/format contrôlés ; pas d'accès réseau vers une cible.
- `POST /api/v1/artifacts/diff` : comparaison de deux artefacts possédés par le profil.
- `GET/POST /api/v1/attempts`, `/checkpoints`, `/proofs`, `/network` : CRUD isolé.
- `POST /api/v1/snapshots` ; `POST /api/v1/snapshots/{id}/restore-preview` ; `POST /api/v1/snapshots/{id}/restore` : aperçu puis restauration explicite.
- `GET /api/v1/compliance/rules` : lecture des règles documentaires et de leur date.

**Édition concurrente :** requête de mise à jour avec `expected_revision` ; réponse `409 Conflict` et diff si le document a changé depuis son ouverture. Sauvegarde atomique et snapshot avant toute publication. Ne jamais écraser automatiquement un fichier original.

## 5. Règles de classification et sécurité OSCP

1. Une correspondance littérale n'est pas une vulnérabilité confirmée.
2. Un prérequis manquant est visible et bloque le statut « prêt à copier » lorsqu'il s'agit d'une variable obligatoire.
3. Toute aide de type arbre utilise des règles statiques éditées et documentées, aucune IA, aucune auto-exploitation.
4. Aucun texte importé n'est traité comme instruction ou code exécutable.
5. Les fonctions `fetch` éventuelles de l'UI ne doivent cibler que `127.0.0.1` ; aucune télémétrie, CDN, police distante ni contrôle de version externe obligatoire.
6. Les routes d'API ne donnent pas accès à l'arborescence arbitraire de l'ordinateur ; fichiers privés servis uniquement via contrôles d'accès adaptés et chemins canoniques, voire non exposés.
7. Tokens/identifiants et valeurs de `$password` doivent être masqués dans exports/historiques et rapports de test ; les artefacts sensibles optionnels sont chiffrés ou exclus des sauvegardes.
8. Pour un examen, les fonctions analytiques ambiguës restent désactivées tant qu'elles n'ont pas reçu de clarification fiable ; l'interface Exam Safe doit afficher son mode et ses limitations.
9. Attention au proctoring : application ouverte sur l'ordinateur soumis à la surveillance ; aucune session distante opaque ni service cloud.
10. Les notes de preuve n'affirment jamais qu'un flag a été validé sans contrôle humain ; soumission dans le panneau OffSec exclusivement manuelle.

## 6. Critères d'acceptation transversaux

### Tests fonctionnels de non-régression
- **T01 :** 3 091 fiches (après recomptage) importées sans perte et chaque SHA-256 original conservé.
- **T02 :** changement profil A → B : aucune IP, domaine, tentative, preuve ou observation de A n'apparaît dans B.
- **T03 :** commande avec `{{ip}}` rend la bonne IP à l'affichage et à la copie ; variable absente → copie bloquée et message clair.
- **T04 :** même template Bash vs PowerShell produit la citation adéquate ou signale qu'aucune compilation fiable n'est définie.
- **T05 :** bouton Copier ne lance aucun programme, aucune connexion réseau ; uniquement Clipboard API navigateur.
- **T06 :** une fiche rattachée à deux phases apparaît dans chacune, et une recherche combine correctement `Phase + texte + catégorie`.
- **T07 :** arbre manuel fournit même réponse pour même choix/règle versionnée, sans inférence opaque.
- **T08 :** import de faux rapport PEAS/Nmap avec code HTML malveillant : aucune exécution JS, sortie affichée en texte échappé.
- **T09 :** Evidence Matcher n'ajoute pas d'état `exploitable` sans confirmation ; correspondance explicable et révocable.
- **T10 :** code d'erreur choisi manuellement affiche causes et vérifications liées ; aucune correction automatique.
- **T11 :** checkpoints et preuves sont isolés par cible ; cocher une case ne modifie jamais les autres machines.
- **T12 :** nouvelle tentative enregistrée avec horodatage ; aucune variable secrète retrouvée dans JSON ou index.
- **T13 :** Pivot Planner n'ouvre aucun socket et ne démarre aucun agent/tunnel.
- **T14 :** diff de fichiers ne modifie ni A ni B, et produit un résultat reproductible.
- **T15 :** fermeture/crash/redémarrage : état cohérent restauré sans corruption SQLite.
- **T16 :** deux éditions concurrentes produisent un 409 et un diff, sans perte silencieuse.
- **T17 :** snapshot/restauration récupère fiches, relations, notes, tentatives et métadonnées en conservant les originaux.
- **T18 :** outil non identifié dans règles OffSec = « non évalué », jamais « autorisé ».
- **T19 :** aucune route serveur ou dépendance n'appelle `subprocess`, socket de scan, exploitation ou API IA ; test de conformité statique.
- **T20 :** réseau Internet physiquement indisponible → recherche, édition, consultation, import local, journal et snapshots restent opérationnels.

### Mesures de performance — objectifs à mesurer

| Usage | Cible | Méthode de mesure |
|---|---|---|
| ouvrir une fiche connue | <5 s utilisateur | scénario chronométré |
| résultat de recherche | P95 <300 ms sur matériel de référence | tests sur corpus réel |
| copier une commande valide | ≤2 actions depuis résultat | test ergonomique |
| erreur de variable détectée | 100 % des variables déclarées absentes | jeux de tests paramétrés |
| basculement profil/cible | aucun mélange inter-profil | tests isolation automatisés |
| reprise de session | <15 s pour retrouver contexte | parcours avec redémarrage |
| requêtes vers Internet du dashboard | zéro | journal réseau en mode hors ligne |
| commandes offensives exécutées par le dashboard | zéro | audit de code + instrumentation tests |

Ces métriques sont **objectifs de conception**, pas des performances déjà constatées.

### Traçabilité des tests
Chaque test devra enregistrer : `test_id`, `date_iso`, `OS`, `Python`, `navigateur`, `SQLite`, version de l'application, `résultat`, `preuve`, `limitations`, `révision_git`. Ne jamais écrire de données confidentielles dans les fixtures publiées.

## 7. Plan de réalisation et dépendances

| Lot | Modules | Dépendances | Livraison vérifiable |
|---|---|---|---|
| **0 — Audit/migration** | transversal | version existante, copie des sources, base de tests | manifestes SHA-256, schéma actuel, sauvegarde de référence |
| **A — Accès et fiabilité** | F22, F23, F25, F34 | moteur actuel de recherche, variables, outils Kali référencés | palette, préflight, dépannage, avertisseur ; tests hors ligne |
| **B — Méthodologie** | F21, F26, F27, F30 | catégories/phases existantes, cible active | arbre manuel, checklists, preuves, journal |
| **C — Catalogue AD/PrivEsc** | F28, F29 | fiches BloodHound/PEAS existantes, références | matrices documentaires sans duplication |
| **D — Données et comparaison** | F24 (version prudente), F32 | import de fichiers sûrs, moteur d'index | rapprochements littéraux et diff local ; examen juridique des fonctions ambiguës |
| **E — Réseau et résilience** | F31, F33 | profils, machines, sauvegardes existantes | planificateur manuel, reprise/snapshot, mode dégradé |
| **F — Qualification finale** | tout | tests complets | non-régression, sécurité, performances, matrice Exam Safe, documentation |

**Ordre conseillé** : F22 → F23 → F25 → F34 → F21 → F26 → F27 → F30 → F28 → F29 → F33 → F31 → F32 → F24. Cette priorité place l'efficacité documentaire et la sûreté avant les fonctions d'analyse plus ambiguës.

## 8. Définition de terminé (« DoD »)

Un module n'est **terminé** que si son flux complet fonctionne sur le backend réel, sa persistance et ses erreurs sont testées, les données restent isolées par profil, la sécurité/offline sont contrôlées, les sources ne sont pas altérées, le comportement est décrit dans la documentation et un journal de test reproductible en précise versions, environnement et limites.

La version destinée à l'examen devra être relue par rapport aux règles OffSec alors en vigueur et rester une aide documentaire manuelle. Les modules dont la conformité est incertaine ne doivent pas être activés par défaut. **Aucun changement n'est autorisé sur les fichiers utilisateur par ce cahier des charges seul.**

## 9. Questions de conception à trancher avant développement

1. Quels exports peuvent contenir des observations sensibles et lesquels doivent rester chiffrés ou désactivés en Exam Safe ?
2. Faut-il permettre l'import de captures/images ou seulement le texte et les chemins locaux ?
3. Les correspondances Evidence Matcher doivent-elles rester littérales (recommandé en Exam Safe) ?
4. Les données de lab en cours doivent-elles être séparées physiquement dans une base SQLite dédiée par examen, en plus de l'isolation par profil ?
5. Quelle configuration matérielle et quel navigateur constituent le banc de performance cible ?
6. Comment afficher la date et la provenance des règles OffSec, et déclencher manuellement leur mise à jour *avant* l'examen sans dépendance réseau pendant l'épreuve ?

**Fin du document — aucune modification du dashboard n'est incluse dans cette spécification.**
