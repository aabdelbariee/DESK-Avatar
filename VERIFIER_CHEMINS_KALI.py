#!/usr/bin/env python3
"""Audit local volontaire et non offensif des chemins d'outils : fichiers seulement.
Ne démarre aucun outil, scan ni serveur. Conçu pour être lancé AVANT l'examen.
"""
import json, os, argparse, pathlib, datetime, sys, stat
BASE=pathlib.Path(__file__).resolve().parent
REGISTRY=BASE/'assets/tool-paths.json'

def run():
    ap=argparse.ArgumentParser(description='Contrôle non intrusif des chemins Kali pour DESK Avatar v2')
    ap.add_argument('--root',default='/home/kali/Desktop/script',help='Dossier racine des scripts Kali')
    ap.add_argument('--out',default='',help='Emplacement facultatif rapport JSON')
    a=ap.parse_args();base=pathlib.Path(a.root).expanduser();data=json.loads(REGISTRY.read_text())
    out=[]
    for tool in data['paths']:
        f=base/tool['relative'];valid=f.is_file() or f.is_dir();mode=f.stat().st_mode if valid else 0
        out.append({'id':tool['id'],'file':str(f),'exists':valid,'kind':'directory' if f.is_dir() else 'file' if f.is_file() else 'absent','executable_bit':bool(mode & stat.S_IXUSR) if valid else False,'origin':'local-fs-check','tool_execution':'NOT_RUN'})
    report={'app':'DESK Avatar v2','date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'root':str(base),'tools':out,'files_present':sum(r['exists'] for r in out),'total':len(out),'execution':'NONE'}
    outpath=pathlib.Path(a.out).expanduser() if a.out else BASE/'rapports'/'PATHS_KALI.json';outpath.parent.mkdir(parents=True,exist_ok=True);outpath.write_text(json.dumps(report,indent=2,ensure_ascii=False))
    for row in out:print(('PRESENT' if row['exists'] else 'ABSENT '),row['id'],'=>',row['file'])
    print(f"Résultat: {report['files_present']}/{report['total']} chemins présents; aucune commande de pentest exécutée. Rapport: {outpath}")
if __name__=='__main__':run()
