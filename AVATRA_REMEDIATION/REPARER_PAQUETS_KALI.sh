#!/usr/bin/env bash
# Actions explicites facultatives. Utiliser AVANT l'examen seulement.
set -euo pipefail
usage() {
 cat <<'TXT'
Usage: bash REPARER_PAQUETS_KALI.sh [--repair-node | --install-optionals | --link-powersploit]

La commande sans argument NE MODIFIE RIEN.
--repair-node       Réinstalle libbrotli1 via APT (peut demander Internet/sudo).
--install-optionals Installe rlwrap, enum4linux-ng, bloodhound-ce-python, powersploit.
--link-powersploit  Crée un lien dans ~/Desktop/script/PowerSploit vers le répertoire
                    Kali existant, sans remplacer aucun dossier existant.

Aucune commande offensive, scan, installation de SQLninja ou SQLmap.
TXT
}
case "${1:-}" in
 --repair-node)
    command -v apt-get >/dev/null || { echo 'APT indisponible';exit 1; }
    sudo apt-get install -y --reinstall libbrotli1
    if command -v ldconfig >/dev/null 2>&1; then sudo ldconfig; fi
    echo 'Node :';node --version
    ;;
 --install-optionals)
    command -v apt-get >/dev/null || { echo 'APT indisponible';exit 1; }
    sudo apt-get install -y rlwrap enum4linux-ng bloodhound-ce-python powersploit
    echo 'Paquets facultatifs installes. Contrôler les commandes et versions avant emploi.'
    ;;
 --link-powersploit)
    dst="$HOME/Desktop/script/PowerSploit"
    if [ -e "$dst" ] || [ -L "$dst" ]; then echo "Déjà présent: $dst";exit 0;fi
    for src in /usr/share/powersploit /usr/share/windows-resources/powersploit; do
      if [ -d "$src" ]; then
        mkdir -p "$(dirname "$dst")"
        for dst in "$HOME/Desktop/script/PowerSploit" "$HOME/Desktop/script/powersploit"; do
          if [ -e "$dst" ] || [ -L "$dst" ]; then
            echo "Préservé (déjà présent): $dst"
          else
            ln -s "$src" "$dst"
            echo "Lien créé : $dst -> $src"
          fi
        done
        exit 0
      fi
    done
    echo 'PowerSploit absent. Installer le paquet facultatif avant de créer le lien.' >&2
    exit 1
    ;;
 *) usage;exit 0;;
esac
