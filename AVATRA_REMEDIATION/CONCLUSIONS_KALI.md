# DESK Avatra v2 — Corrections Kali fondées sur le rapport réel

## Résultats exacts du Kali utilisé

- OS : Linux 7.1.5+kali-amd64, Python 3.14.7.
- Catalogue : 3091 fiches ; SHA-256 d'origine `66ffbef5427ff20a3d3f509416d4f30c13c23b337211fb99054ed78b92758b9d`.
- Outils dans PATH : **50 / 56**, **15 aides/versions réussies**. La plupart des autres programmes n'ont **pas été lancés**, car le testeur limite ses sondes locales.
- Fichiers trouvés : 10/12. Les 2 absences sont les chemins `powersploit` et `PowerSploit` d'un **même outil**.
- Bash : 1382 grammaires OK, 194 erreurs de contexte ou syntaxe, 1515 non applicables. Le triage primaire décompose 194 en SQL/payload web 36, HTML/XML/PHP 5, Cypher 8, documentation 8, PowerShell 2, placeholders 30, web à classer 16, Bash à examiner 89.
- **Node.js** : `/usr/bin/node` existe, mais l'exécution échoue pour `libbrotlienc.so.1` introuvable. `libbrotli1` fournit normalement cette bibliothèque. Vérifier `ldd /usr/bin/node` puis réinstaller proprement le paquet si nécessaire.
- **Ligolo** : le nom générique `ligolo-ng` absent n'est pas une preuve d'absence ; binaires agent/proxy 0.9.2 existants. Le paquet APT Kali fournit `ligolo-agent`/`ligolo-proxy`.
- **PowerShell** : `pwsh` présent et `powershell` absent est normal sur Linux.
- **SQLninja** : absent, inutile à installer pour l'OSCP, qui interdit l'exploitation automatique, notamment SQLninja et SQLmap.
- **Impacket** : les lanceurs modernes `impacket-GetNPUsers`, `impacket-GetUserSPNs`, `impacket-secretsdump`, `impacket-psexec` et `impacket-wmiexec` sont tous présents.

## Corrections appliquées dans cette copie du dashboard

1. Remplacement **uniquement en début de ligne de commande** des anciens lanceurs Impacket `.py` par leurs noms Kali modernes (sans modifier prose ni chemins de sources clonées).
2. Correction d'un guillemet manquant dans le bloc `d06:pre602` (snippet `python3 -c`).
3. Les originaux archivés dans `originaux/` sont laissés intacts. Une sauvegarde byte-à-byte du `catalog.json` précédent est conservée sous `AVATRA_REMEDIATION/catalog_original_avant_corrections.json`.
4. Les exemples multi-langages, captures d'écran en texte, diagrammes et placeholders sont conservés et ne sont **pas** artificiellement transformés en Bash pour améliorer le score.

## Corrections à appliquer sur le Kali réel (actions explicites)

```bash
cd ~/Desktop/DESK_Avatra_v2_Kali_Corrige
bash AVATRA_REMEDIATION/DIAGNOSTIC_KALI.sh
```

Si Node échoue encore à cause de Brotli, **avant l'examen** :

```bash
bash AVATRA_REMEDIATION/REPARER_PAQUETS_KALI.sh --repair-node
```

Si les outils documentaires facultatifs sont nécessaires :

```bash
bash AVATRA_REMEDIATION/REPARER_PAQUETS_KALI.sh --install-optionals
bash AVATRA_REMEDIATION/REPARER_PAQUETS_KALI.sh --link-powersploit
```

Ne pas utiliser ces commandes d'installation le jour de l'examen. Les paquets téléchargés nécessitent parfois une connexion Internet.

## Limites : statut non certifié

- Le correctif n'a **pas** été exécuté dans ta VM Kali. La réparation de la bibliothèque Node est **à confirmer**.
- Les 194 erreurs `bash -n` ne sont **pas toutes** des erreurs Bash ; aucune garantie d'absence de problème dans des commandes individuelles.
- Les commandes destinées à PowerShell Windows, CMD, SQL, C, Cypher ne deviennent pas Bash sous prétexte d'éliminer un signalement.
- Les 3091 commandes **ne sont pas validées opérationnellement** et ne doivent pas être exécutées en lot.
- Le tableau de bord demeure sans exploitation automatique ; la conformité OSCP du logiciel personnalisé n'est pas certifiée par OffSec.

## Sources de validation

- Kali : https://www.kali.org/tools/ligolo-ng/ ; https://www.kali.org/tools/powersploit/ ; https://www.kali.org/tools/powershell/
- Debian : https://packages.debian.org/trixie/libbrotli1
- OffSec OSCP+ : https://help.offsec.com/hc/en-us/articles/360040165632-OSCP-Exam-Guide
