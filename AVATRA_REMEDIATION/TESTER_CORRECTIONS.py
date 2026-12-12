#!/usr/bin/env python3
"""Regression statique sur une copie de DESK Avatra v2. Ne lance jamais les commandes du catalogue."""
import json, hashlib, pathlib, re, subprocess, sys
root=pathlib.Path(__file__).resolve().parents[1]
old_path=root/'AVATRA_REMEDIATION/catalog_original_avant_corrections.json'
new_path=root/'assets/catalog.json'
old=json.loads(old_path.read_text(encoding='utf-8'))['entries']
new=json.loads(new_path.read_text(encoding='utf-8'))['entries']
assert len(old)==len(new)==3091
omap={x['id']:x for x in old};nmap={x['id']:x for x in new}
assert omap.keys()==nmap.keys()
modified=[id for id in omap if omap[id]!=nmap[id]]
assert len(modified)==22,(len(modified),modified)
allowed=re.compile(r'(?m)^\s*(?:\./)?(?:GetNPUsers|GetUserSPNs|secretsdump|psexec|wmiexec)\.py(?=[ \t]|$)',re.I)
for id in modified:
 a,b=omap[id],nmap[id]
 assert all(a.get(k)==b.get(k) for k in a if k!='code'),id
 assert b['code']!=a['code']
 assert id=='d06:pre602' or bool(allowed.search(a['code'])),id
s=nmap['d06:pre602']['code']
r=subprocess.run(['bash','-n'],input=s,text=True,capture_output=True,timeout=3)
assert r.returncode==0,r.stderr
assert hashlib.sha256(old_path.read_bytes()).hexdigest()==hashlib.sha256((root/'AVATRA_REMEDIATION/catalog_original_avant_corrections.json').read_bytes()).hexdigest()
print('PASS: 3091 fiches, 22 patches limites, anciens textes sauvegardes, fermeture du guillemet verifiee par bash -n')
