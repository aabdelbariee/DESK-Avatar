"""Audit statique, sans execution des commandes. Signale uniquement des cas a reviser."""
from pathlib import Path
import collections,csv,json,re,hashlib
ROOT=Path(__file__).resolve().parents[1]
entries=json.loads((ROOT/'assets/catalog.json').read_text())['entries']
counts=collections.Counter(e['code'].strip() for e in entries)
patterns={
 'ancien_lanceur_impacket':re.compile(r'(?<![\w-])(?:\./)?(?:GetNPUsers|GetUserSPNs|secretsdump|psexec|wmiexec)\.py\b',re.I),
 'crackmapexec_historique':re.compile(r'\bcrackmapexec\b',re.I),
 'python2_historique':re.compile(r'\b(?:python2(?:\.7)?|python\s+2\.\d+)\b',re.I),
 'outil_oscp_restreint':re.compile(r'\b(?:sqlmap|sqlninja|db_autopwn|browser_autopwn|nessus|openvas|gvm-cli)\b',re.I),
 'ip_litterale':re.compile(r'(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])'),
 'parametres_exemple':re.compile(r'\b(?:IP_CIBLE|IP_KALI|TARGET|RHOSTS?)\b|\$\{?\b(?:ip|IP|domain|dc|user|kali|lhost|password)\b',re.I),
 'chemin_local_historique':re.compile(r'\b(?:\./(?:linpeas|winpeas|GetNPUsers|GetUserSPNs)|/home/(?:kali|attacker)/|/Users/\w+/)',re.I),
 'placeholder_generique':re.compile(r'<(?:IP|TARGET|USER|HOST|PORT|DOMAIN|PASSWORD|KALI|LHOST|RHOST)\b|\{\{[^}]+\}\}',re.I),
}
keys=collections.Counter();rows=[]
for e in entries:
 flags=[k for k,v in patterns.items() if v.search(e['code'])]
 keys.update(flags)
 c=e['code']; env='À confirmer'
 if re.search(r'(^|\n)\s*(?:powershell|Get-|Set-|New-|Invoke-|\$env:|Import-Module|Write-Host)\b',c,re.I):env='PowerShell probable'
 elif re.search(r'(^|\n)\s*(?:reg (?:query|save)|sc\.exe|whoami /priv|net user|cmd /c|icacls)\b',c,re.I):env='CMD probable'
 elif re.search(r'(^|\n)\s*(?:export |sudo |nmap |curl |find |ls |grep |python3? |smbclient |nxc |impacket-)',c,re.I):env='Bash/Kali probable'
 elif e.get('category')=='Windows':env='Windows (à confirmer)'
 elif e.get('category') in ('Linux','Web','Active Directory'):env='Linux/Kali (à confirmer)'
 rows.append({
  'id':e['id'],'categorie':e['category'],'titre':e['title'],'environnement_estime':env,
  'phases':';'.join(e.get('phases',[])),'copies_exactes':counts[c],
  'anomalies_indicatives':';'.join(flags),'statut_syntaxe':'NON VALIDEE individuellement',
  'statut_execution_kali':'NON TESTEE sur la VM utilisateur','source':e.get('source','')
 })
out=ROOT/'AUDIT_RECETTE_3091_COMMANDES.csv'
with out.open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
summary={'catalogue_total':len(entries),'categories':dict(collections.Counter(e['category'] for e in entries)),
 'blocs_identiques_en_plus':sum(n-1 for n in counts.values() if n>1),
 'motifs_signales':dict(keys),'environnements_deduits':dict(collections.Counter(r['environnement_estime'] for r in rows)),
 'hash_catalogue_sha256':hashlib.sha256((ROOT/'assets/catalog.json').read_bytes()).hexdigest(),
 'statut':'audit statique documentaire; aucune commande n’a été exécutée ni syntaxe individuelle validée'}
(ROOT/'AUDIT_RECETTE_STATS.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
