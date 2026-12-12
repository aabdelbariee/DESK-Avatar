"""Manual OSCP mission workspace: persistence and text-only reporting.
No process execution, sockets, network clients, external dependencies, task scheduler or AI.
"""
import datetime
import json
import re
import sqlite3
from pathlib import Path

TABLES = {'machines','observations','attempts','checkpoints','routes'}
COLUMNS = {
 'machines':['alias','ip','hostname','domain','os','status','notes'],
 'observations':['machine_id','kind','title','detail'],
 'attempts':['machine_id','technique','status','duration','notes'],
 'checkpoints':['machine_id','key','value','note'],
 'routes':['source','destination','network','notes']
}
LIMITS={'alias':100,'ip':100,'hostname':200,'domain':200,'os':80,'status':100,'notes':4000,
 'machine_id':20,'kind':80,'title':250,'detail':6000,'technique':240,'duration':5,'key':100,
 'value':10,'note':1000,'source':140,'destination':140,'network':140}
SAFE_META=re.compile(r'^[\w .:/@-]{0,200}$',re.UNICODE)
DANGEROUS_KEYS=re.compile(r'password|secret|token|api.?key|credential',re.I)


def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')

def initialize(con):
    for table in TABLES:
        cols=['id INTEGER PRIMARY KEY AUTOINCREMENT','profile_id INTEGER NOT NULL','updated_at TEXT NOT NULL']
        for field in COLUMNS[table]:cols.append(f'"{field}" TEXT NOT NULL DEFAULT \'\'')
        con.execute(f'CREATE TABLE IF NOT EXISTS mission_{table} ({", ".join(cols)})')
        con.execute(f'CREATE INDEX IF NOT EXISTS ix_mission_{table}_profile ON mission_{table}(profile_id)')
    con.execute('CREATE TABLE IF NOT EXISTS mission_session(profile_id INTEGER NOT NULL,key TEXT NOT NULL,value TEXT NOT NULL, PRIMARY KEY(profile_id,key))')
    con.execute('CREATE TABLE IF NOT EXISTS mission_item_hidden(item_id TEXT PRIMARY KEY,updated_at TEXT NOT NULL)')

def _profile(con,id_):
    p=con.execute('SELECT id FROM profiles WHERE id=?',(id_,)).fetchone()
    if p is None:raise ValueError('Profil absent')

def _active(con):
    r=con.execute("SELECT value FROM settings WHERE key='active'").fetchone()
    return int(r['value'])

def _machine(con,pid,mid):
    if mid and not con.execute('SELECT 1 FROM mission_machines WHERE id=? AND profile_id=?',(mid,pid)).fetchone():
        raise ValueError('Machine hors du profil sélectionné')

def _field(k,v):
    val=str(v if v is not None else '').strip()
    if len(val)>LIMITS[k]:raise ValueError('Champ trop long : '+k)
    if k in {'ip','domain','hostname','network','source','destination'} and not SAFE_META.fullmatch(val):
        raise ValueError('Caractères non autorisés : '+k)
    if k in {'notes','note','detail'} and DANGEROUS_KEYS.search(val) and len(val)<80:
        # May be a harmless title. We don't claim secrets can be reliably detected.
        pass
    return val

def state(con,pid=None):
    pid=int(pid or _active(con));_profile(con,pid)
    data={'profile_id':pid}
    for name in TABLES:
        data[name]=[dict(r) for r in con.execute(f'SELECT * FROM mission_{name} WHERE profile_id=? ORDER BY id DESC',(pid,))]
    data['session']={r['key']:r['value'] for r in con.execute('SELECT key,value FROM mission_session WHERE profile_id=?',(pid,))}
    data['hidden']=[r['item_id'] for r in con.execute('SELECT item_id FROM mission_item_hidden')]
    return data

def act(con,path,data):
    pid=_active(con)
    if path=='/api/mission/state':return state(con)
    if path=='/api/mission/save':
        # 'entity' désigne la table métier ; 'kind' peut aussi être le type
        # d'observation (Nmap, WinPEAS...), distinct du nom de table.
        # Accepter l'ancien format pour les sauvegardes et clients historiques.
        kind=data.get('entity') or data.get('kind')
        if kind not in TABLES:raise ValueError('Catégorie inconnue')
        values={k:_field(k,data.get(k,'')) for k in COLUMNS[kind]}
        if 'machine_id' in values:
            mid=int(values['machine_id'] or 0)
            _machine(con,pid,mid)
        rowid=int(data.get('id') or 0)
        cols=COLUMNS[kind]
        if rowid:
            if not con.execute(f'SELECT 1 FROM mission_{kind} WHERE id=? AND profile_id=?',(rowid,pid)).fetchone():raise ValueError('Élément absent du profil')
            sets=', '.join(f'"{k}"=?' for k in cols)
            con.execute(f'UPDATE mission_{kind} SET {sets}, updated_at=? WHERE id=? AND profile_id=?',(*values.values(),stamp(),rowid,pid))
        else:
            colsql=', '.join('"'+x+'"' for x in cols)
            placeholders=', '.join('?' for _ in cols)
            cur=con.execute(f'INSERT INTO mission_{kind} (profile_id,updated_at,{colsql}) VALUES (?, ?, {placeholders})',(pid,stamp(),*values.values()))
            rowid=cur.lastrowid
        return {'saved':True,'id':rowid}
    if path=='/api/mission/delete':
        kind=data.get('kind'); rowid=int(data.get('id') or 0)
        if kind not in TABLES:raise ValueError('Catégorie invalide')
        if kind=='machines':
            for other in ('observations','attempts','checkpoints'):
                con.execute(f'UPDATE mission_{other} SET machine_id=\'\' WHERE machine_id=? AND profile_id=?',(str(rowid),pid))
        cur=con.execute(f'DELETE FROM mission_{kind} WHERE id=? AND profile_id=?',(rowid,pid))
        return {'deleted':cur.rowcount==1}
    if path=='/api/mission/session':
        key=str(data.get('key',''))
        if key not in ('view','machine','phase','search'):raise ValueError('Paramètre de session inconnu')
        val=_field('note',data.get('value',''))
        con.execute('INSERT INTO mission_session VALUES (?,?,?) ON CONFLICT(profile_id,key) DO UPDATE SET value=excluded.value',(pid,key,val))
        return {'saved':True}
    if path=='/api/mission/item/delete':
        item=str(data.get('id',''))
        if not re.fullmatch(r'[A-Za-z0-9:_-]{1,120}',item):raise ValueError('ID invalide')
        con.execute('INSERT OR REPLACE INTO mission_item_hidden VALUES(?,?)',(item,stamp()))
        return {'hidden':True}
    if path=='/api/mission/item/restore':
        item=str(data.get('id',''))
        con.execute('DELETE FROM mission_item_hidden WHERE item_id=?',(item,))
        return {'restored':True}
    raise ValueError('Action non disponible (aucune exécution autorisée)')

def report(con,pid=None):
    data=state(con,pid); pid=data['profile_id']
    p=con.execute('SELECT name,config FROM profiles WHERE id=?',(pid,)).fetchone();cfg=json.loads(p['config'])
    out=['# Journal de laboratoire — '+p['name'],'','Date UTC : '+stamp(),
         'Profil : '+p['name'],'Cible : '+cfg.get('ip',''),
         'Note : rapport de travail documentaire ; ne prouve pas une réussite technique.','']
    machines={str(m['id']):m['alias'] for m in data['machines']}
    for m in data['machines']:
        out+=['## Machine '+m['alias'],'',f"IP : {m['ip']} · OS : {m['os']} · Statut : {m['status']}",'',m['notes'],'']
    for label,items in [('Observations','observations'),('Tentatives','attempts'),('Checklist','checkpoints'),('Routes','routes')]:
        out+=['## '+label,'']
        for r in data[items]:
            if items=='observations':s=f"- [{r['updated_at']}] {machines.get(r['machine_id'],'Profil')} : {r['title']} ({r['kind']}) — {r['detail']}"
            elif items=='attempts':s=f"- [{r['updated_at']}] {machines.get(r['machine_id'],'Profil')} : {r['technique']} · {r['status']} · {r['duration']} min — {r['notes']}"
            elif items=='checkpoints':s=f"- {machines.get(r['machine_id'],'Profil')} / {r['key']} : {r['value']} — {r['note']}"
            else:s=f"- {r['source']} → {r['destination']} · {r['network']} — {r['notes']}"
            out.append(s)
        out.append('')
    return '\n'.join(out)
