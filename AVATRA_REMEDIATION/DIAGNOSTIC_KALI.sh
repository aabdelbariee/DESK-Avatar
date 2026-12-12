#!/usr/bin/env bash
# DESK Avatra v2 — diagnostic local non offensif. Aucun scan, aucun outil de pentest lancé.
set -u
BASE="${HOME}/Desktop/script"
printf '\n=== DESK Avatra v2 : contrôle Kali non offensif ===\n'
printf 'Date locale : %s\n' "$(date +'%F %T %Z')"
printf 'Système : %s\n' "$(uname -srmo)"
printf '\n[NODE.JS]\n'
if command -v node >/dev/null 2>&1; then
  NODE="$(command -v node)"
  printf 'Chemin : %s\n' "$NODE"
  if command -v ldd >/dev/null 2>&1; then
    printf 'Bibliothèques manquantes :\n'
    ldd "$NODE" 2>&1 | grep -E 'not found|introuvable' || printf 'Aucune dépendance manquante selon ldd\n'
  fi
  node --version 2>&1 || printf 'ECHEC NODE : voir libbrotli1 et dependances ci-dessus.\n'
else
  printf 'Node absent du PATH (facultatif pour le runtime Python+JS navigateur, utile aux tests)\n'
fi
printf '\n[ALIASES/ROLES]\n'
for tool in pwsh powershell enum4linux enum4linux-ng bloodhound-python bloodhound-ce-python \
            ligolo-ng ligolo-agent ligolo-proxy rlwrap nxc impacket-GetNPUsers impacket-GetUserSPNs; do
  if command -v "$tool" >/dev/null 2>&1; then
    printf '%-25s OK %s\n' "$tool" "$(command -v "$tool")"
  else
    printf '%-25s ABSENT PATH (peut etre non requis)\n' "$tool"
  fi
done
printf '\n[SCRIPTS LOCAUX]\n'
for f in "$BASE/linux/pivot/ligolo-ng_proxy_0.9.2_linux_amd64" \
         "$BASE/linux/pivot/ligolo-ng_agent_0.9.2_linux_amd64" \
         "$BASE/PowerSploit" "$BASE/powersploit" \
         /usr/share/powersploit /usr/share/windows-resources/powersploit; do
  if [ -e "$f" ]; then printf 'OK : %s\n' "$f"; else printf 'Absent : %s\n' "$f"; fi
done
printf '\n[PAQUETS LOCAUX]\n'
for pkg in libbrotli1 rlwrap enum4linux-ng bloodhound-ce-python powersploit ligolo-ng; do
  val="$(dpkg-query -W -f='${Status} ${Version}' "$pkg" 2>/dev/null || true)"
  printf '%-25s %s\n' "$pkg" "${val:-Non installe par dpkg}"
done
printf '\nAucune commande des fiches n a ete executee.\n'
