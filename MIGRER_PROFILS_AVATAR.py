#!/usr/bin/env python3
"""On first launch only: copy latest existing Avatar SQLite database safely.
No background tasks or network. Existing destination database is never overwritten.
"""
from pathlib import Path
import sqlite3, os, shutil
root=Path(__file__).resolve().parent
target=root/'.local_data/exam_safe.sqlite3'
home=Path.home()
candidates=[
 home/'Downloads/DESK_Avatar_v2_Methodologie/.local_data/exam_safe.sqlite3',
 home/'Desktop/DESK_Avatar_v2_Methodologie/.local_data/exam_safe.sqlite3',
 home/'Downloads/DESK_Avatar_v2_Dynamique/.local_data/exam_safe.sqlite3',
 home/'Desktop/DESK_Avatar_v2_Dynamique/.local_data/exam_safe.sqlite3',
 home/'Downloads/DESK_Avatra_v2_Kali_Corrige/.local_data/exam_safe.sqlite3',
 home/'Desktop/DESK_Avatra_v2_Kali_Corrige/.local_data/exam_safe.sqlite3',
 home/'Downloads/DESK_Avatra_v2/.local_data/exam_safe.sqlite3',
 home/'Desktop/DESK_Avatra_v2/.local_data/exam_safe.sqlite3',
]
if target.exists():
    print('Données locales existantes conservées : aucune migration.')
else:
    source=next((p for p in candidates if p.is_file() and p.resolve()!=target.resolve()),None)
    if source:
        target.parent.mkdir(parents=True,exist_ok=True)
        os.chmod(target.parent,0o700)
        with sqlite3.connect(f'file:{source}?mode=ro',uri=True) as previous:
            with sqlite3.connect(target) as new:previous.backup(new)
        os.chmod(target,0o600)
        srcsn=source.parent/'snapshots';dest=target.parent/'snapshots'
        if srcsn.is_dir() and not dest.exists():shutil.copytree(srcsn,dest)
        print('Profils/notes/credentials chiffrés copiés depuis :',source)
    else:print('Installation initiale : aucune base SQLite précédente trouvée.')
