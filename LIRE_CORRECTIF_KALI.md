# DESK Avatra v2 — Édition de correction Kali

Copie séparée de DESK Avatra v2. La version précédente et les modifications enregistrées sur ton Kali restent inchangées.

## Démarrer

```bash
cd ~/Desktop/DESK_Avatra_v2_Kali_Corrige
bash AVATRA_REMEDIATION/DIAGNOSTIC_KALI.sh
python3 AVATRA_REMEDIATION/TESTER_CORRECTIONS.py
```

Si Node échoue pour `libbrotlienc.so.1`, choisir **explicitement** :

```bash
bash AVATRA_REMEDIATION/REPARER_PAQUETS_KALI.sh --repair-node
```

Pour les paquets documentaires facultatifs (avant l'examen, avec réseau si nécessaire) :

```bash
bash AVATRA_REMEDIATION/REPARER_PAQUETS_KALI.sh --install-optionals
bash AVATRA_REMEDIATION/REPARER_PAQUETS_KALI.sh --link-powersploit
```

La commande sans option de `REPARER_PAQUETS_KALI.sh` est **sans effet** : elle affiche seulement l'aide.

## Préserver tes données utilisateur

Cette archive ne contient **aucune base SQLite provenant de tes profils utilisateur**.

1. Arrêter le serveur de l'ancien dashboard.
2. Si tu as des données à transférer :

```bash
mkdir -p ~/Desktop/DESK_Avatra_v2_Kali_Corrige/.local_data
cp -a ~/Desktop/DESK_Avatra_v2/.local_data/. ~/Desktop/DESK_Avatra_v2_Kali_Corrige/.local_data/
```

3. Lancer ensuite la nouvelle copie :

```bash
cd ~/Desktop/DESK_Avatra_v2_Kali_Corrige
bash TESTER_AVATRA_V2.sh
bash OUVRIR_SUR_KALI.sh
```

La base ancienne est **copiée, pas déplacée**. Conserver un backup externe avant toute migration. Vérifier qu'aucun ancien serveur n'occupe le port 8766.

## Préservation et réserves

- 3091 fiches conservées, 28 originaux identiques.
- 22 corrections statiques ciblées, originaux du catalogue avant modification conservés dans `AVATRA_REMEDIATION/`.
- Pas de lancement d'attaque ni d'exploitation automatisée.
- La validation de toutes les commandes sur la VM Kali reste impossible sans contexte et essais manuels autorisés.
- En mode examen, ne pas lancer les scripts d'installation ou d'audit : utiliser uniquement l'application documentaire si conforme aux règles OffSec.

Lire `AVATRA_REMEDIATION/CONCLUSIONS_KALI.md` et `RESULTATS_ET_LIMITES.md`.
