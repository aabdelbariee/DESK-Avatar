"""Manual offline OSCP knowledge workbench. No network clients, shell, subprocess, scanning or AI.
All inputs are user-authored observations; never infer a vulnerability or execute a command.
"""
import json, sqlite3, datetime, re

KINDS={'attempt','observation','check','proof','pivot','evidence','note','route','session'}
TABLES=('profiles','settings','edits','notes','history','machines','records','record_versions','prefs')
OPTIONAL_LEGACY_TABLES=('mission_machines','mission_observations','mission_attempts','mission_checkpoints','mission_routes','mission_session','mission_item_hidden','vault_meta','vault_credentials','technique_checklists','technique_stage_overrides','technique_guides')
def snapshot_tables(con):
    available={r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    return TABLES+tuple(t for t in OPTIONAL_LEGACY_TABLES if t in available)
MAX_RECORD=20000

def stamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')

def safe_str(v,limit=MAX_RECORD):
    if not isinstance(v,str) or len(v)>limit or '\x00' in v:
        raise ValueError('Texte invalide ou trop long')
    return v

def init_db(con):
    con.executescript('''
      CREATE TABLE IF NOT EXISTS machines(
        id INTEGER PRIMARY KEY AUTOINCREMENT, profile_id INTEGER NOT NULL,
        alias TEXT NOT NULL, ip TEXT NOT NULL DEFAULT '', os TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'recon', domain TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS records(
        id INTEGER PRIMARY KEY AUTOINCREMENT, profile_id INTEGER NOT NULL, machine_id INTEGER,
        kind TEXT NOT NULL, title TEXT NOT NULL, content TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'todo', meta TEXT NOT NULL DEFAULT '{}',
        revision INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS record_versions(
        id INTEGER PRIMARY KEY AUTOINCREMENT, record_id INTEGER NOT NULL,
        revision INTEGER NOT NULL, previous TEXT NOT NULL, changed_at TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS prefs(
        profile_id INTEGER NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL,
        PRIMARY KEY(profile_id,key));
      CREATE TABLE IF NOT EXISTS snapshots(
        id INTEGER PRIMARY KEY AUTOINCREMENT, label TEXT NOT NULL,
        content TEXT NOT NULL, created_at TEXT NOT NULL);
    ''')
    con.commit()

def require_profile(con,p):
    p=int(p)
    if not con.execute('SELECT id FROM profiles WHERE id=?',(p,)).fetchone():
        raise ValueError('Profil inconnu')
    return p

def require_machine(con,p,m):
    if m in ('',None):return None
    m=int(m)
    if not con.execute('SELECT id FROM machines WHERE id=? AND profile_id=?',(m,p)).fetchone():
        raise ValueError('Machine absente de ce profil')
    return m

def workspace(con,p):
    p=require_profile(con,p)
    return {'machines':[dict(r) for r in con.execute('SELECT * FROM machines WHERE profile_id=? ORDER BY id',(p,))],
            'records':[{**dict(r),'meta':json.loads(r['meta'])} for r in con.execute('SELECT * FROM records WHERE profile_id=? ORDER BY id DESC',(p,))],
            'prefs':{r['key']:r['value'] for r in con.execute('SELECT key,value FROM prefs WHERE profile_id=?',(p,))},
            'snapshots':[dict(r) for r in con.execute('SELECT id,label,created_at FROM snapshots ORDER BY id DESC LIMIT 100')],
            'profile_id':p}

def snapshot_data(con):
    return {'format':'OSCP_EXAM_SAFE_SNAPSHOT_V2','tables':{t:[dict(row) for row in con.execute(f'SELECT * FROM {t}')] for t in snapshot_tables(con)}}

def load_snapshot(con,obj):
    if obj.get('format')!='OSCP_EXAM_SAFE_SNAPSHOT_V2' or not isinstance(obj.get('tables'),dict):
        raise ValueError('Format de sauvegarde non reconnu')
    d=obj['tables']
    if any(t not in d or not isinstance(d[t],list) for t in TABLES):
        raise ValueError('Tables de sauvegarde incomplètes')
    if sum(len(d[t]) for t in TABLES)>50000:raise ValueError('Sauvegarde trop grande')
    # Same transaction; foreign keys intentionally not used in this local-only schema.
    supported=snapshot_tables(con)
    for t in reversed(supported):con.execute(f'DELETE FROM {t}')
    for t in supported:
        if t not in d:continue
        for r in d[t]:
            if not isinstance(r,dict):raise ValueError('Ligne incorrecte')
            keys=list(r)
            allowed=[x['name'] for x in con.execute(f'PRAGMA table_info({t})')]
            if any(k not in allowed for k in keys):raise ValueError('Colonne inconnue')
            if not keys:continue
            con.execute(f'INSERT INTO {t} ({",".join(keys)}) VALUES ({",".join("?" for _ in keys)})',list(r.values()))

def export_report(con,p):
    ws=workspace(con,p)
    name=con.execute('SELECT name FROM profiles WHERE id=?',(p,)).fetchone()['name']
    # User-authored record content may contain sensitive data: caller should review before export.
    out=['# Rapport de lab — '+name,'',f'Généré localement : {stamp()}','',
         'Contenu provenant uniquement de notes et observations saisies manuellement.',
         'Ne constitue ni un scan ni une preuve de vulnérabilité vérifiée.','']
    for m in ws['machines']:
        out.extend(['## '+m['alias']+' — '+m['ip'],'',f"Système déclaré : {m['os']} | État : {m['status']}",''])
        for r in ws['records']:
            if r['machine_id']==m['id']:
                out.extend([f"### {r['kind']} — {r['title']}",f"Statut : {r['status']}",r['content'],''])
    for r in ws['records']:
        if r['machine_id'] is None:
            out.extend([f"## {r['kind']} — {r['title']}",f"Statut : {r['status']}",r['content'],''])
    return '\n'.join(out)

def process(con,path,obj):
    if path=='/api/workspace/get':return workspace(con,obj['profile_id'])
    if path=='/api/workspace/machine/save':
        p=require_profile(con,obj['profile_id'])
        fields=[safe_str(str(obj.get(k,'')),200) for k in ('alias','ip','os','status','domain')]
        if not fields[0].strip():raise ValueError('Alias de machine requis')
        if fields[1] and not re.fullmatch(r'[a-zA-Z0-9.:-]{1,200}',fields[1]):raise ValueError('IP / hostname invalide')
        ident=obj.get('id')
        if ident:
            m=require_machine(con,p,ident)
            con.execute('UPDATE machines SET alias=?,ip=?,os=?,status=?,domain=?,updated_at=? WHERE id=? AND profile_id=?',(*fields,stamp(),m,p))
        else:
            ident=con.execute('INSERT INTO machines(profile_id,alias,ip,os,status,domain,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?)',(p,*fields,stamp(),stamp())).lastrowid
        return {'saved':True,'id':ident}
    if path=='/api/workspace/machine/delete':
        p=require_profile(con,obj['profile_id']);m=require_machine(con,p,obj['id'])
        con.execute('DELETE FROM records WHERE machine_id=? AND profile_id=?',(m,p))
        con.execute('DELETE FROM vault_credentials WHERE machine_id=? AND profile_id=?',(m,p))
        con.execute('DELETE FROM machines WHERE id=? AND profile_id=?',(m,p))
        con.execute('DELETE FROM prefs WHERE profile_id=? AND key=?',(p,'active_machine'))
        return {'deleted':True}
    if path=='/api/workspace/record/save':
        p=require_profile(con,obj['profile_id']);m=require_machine(con,p,obj.get('machine_id'))
        kind=str(obj.get('kind','note'))
        if kind not in KINDS:raise ValueError('Type non autorisé')
        title=safe_str(str(obj.get('title','')),250).strip();body=safe_str(str(obj.get('content','')))
        status=safe_str(str(obj.get('status','todo')),60)
        meta=obj.get('meta',{});
        if not isinstance(meta,dict) or len(json.dumps(meta))>5000:raise ValueError('Métadonnées trop longues')
        if not title:raise ValueError('Titre requis')
        ident=obj.get('id')
        if ident:
            r=con.execute('SELECT * FROM records WHERE id=? AND profile_id=?',(int(ident),p)).fetchone()
            if not r:raise ValueError('Fiche introuvable dans ce profil')
            if int(obj.get('revision',0))!=r['revision']:raise ValueError('Conflit : la fiche a changé, recharge avant modification')
            con.execute('INSERT INTO record_versions(record_id,revision,previous,changed_at) VALUES (?,?,?,?)',(ident,r['revision'],json.dumps(dict(r),ensure_ascii=False),stamp()))
            con.execute('UPDATE records SET machine_id=?,kind=?,title=?,content=?,status=?,meta=?,revision=?,updated_at=? WHERE id=? AND profile_id=?',
                (m,kind,title,body,status,json.dumps(meta),r['revision']+1,stamp(),int(ident),p))
        else:
            ident=con.execute('INSERT INTO records(profile_id,machine_id,kind,title,content,status,meta,revision,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?,?)',
                (p,m,kind,title,body,status,json.dumps(meta),1,stamp(),stamp())).lastrowid
        return {'saved':True,'id':ident}
    if path=='/api/workspace/record/delete':
        p=require_profile(con,obj['profile_id'])
        r=con.execute('SELECT * FROM records WHERE id=? AND profile_id=?',(int(obj['id']),p)).fetchone()
        if not r:raise ValueError('Introuvable')
        con.execute('INSERT INTO record_versions(record_id,revision,previous,changed_at) VALUES (?,?,?,?)',(r['id'],r['revision'],json.dumps(dict(r),ensure_ascii=False),stamp()))
        con.execute('DELETE FROM records WHERE id=? AND profile_id=?',(r['id'],p))
        return {'deleted':True}
    if path=='/api/workspace/record/restore':
        p=require_profile(con,obj['profile_id']);ident=int(obj['id'])
        version=con.execute('SELECT previous FROM record_versions WHERE record_id=? ORDER BY id DESC LIMIT 1',(ident,)).fetchone()
        if not version:raise ValueError('Aucune version précédente')
        r=json.loads(version['previous'])
        if r['profile_id']!=p:raise ValueError('Profil différent')
        con.execute('INSERT OR REPLACE INTO records(id,profile_id,machine_id,kind,title,content,status,meta,revision,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
            [r[k] for k in ('id','profile_id','machine_id','kind','title','content','status','meta','revision','created_at','updated_at')])
        return {'restored':True}
    if path=='/api/workspace/pref/save':
        p=require_profile(con,obj['profile_id'])
        k=str(obj.get('key',''))
        if k not in ('active_machine','active_panel','last_search','last_phase','time_start','timebox_minutes'):raise ValueError('Préférence non reconnue')
        v=safe_str(str(obj.get('value','')),200)
        if k=='active_machine' and v:require_machine(con,p,v)
        con.execute('INSERT INTO prefs(profile_id,key,value) VALUES (?,?,?) ON CONFLICT(profile_id,key) DO UPDATE SET value=excluded.value',(p,k,v))
        return {'saved':True}
    if path=='/api/workspace/snapshot/create':
        label=safe_str(str(obj.get('label','Snapshot manuel')),150).strip() or 'Snapshot manuel'
        data=snapshot_data(con)
        ident=con.execute('INSERT INTO snapshots(label,content,created_at) VALUES (?,?,?)',(label,json.dumps(data,ensure_ascii=False),stamp())).lastrowid
        return {'saved':True,'id':ident}
    if path=='/api/workspace/snapshot/restore':
        r=con.execute('SELECT content FROM snapshots WHERE id=?',(int(obj['id']),)).fetchone()
        if not r:raise ValueError('Sauvegarde inconnue')
        # Safety: preserve current state as automatic rollback before restoring.
        backup=json.dumps(snapshot_data(con),ensure_ascii=False)
        con.execute('INSERT INTO snapshots(label,content,created_at) VALUES (?,?,?)',('Sauvegarde automatique avant restauration',backup,stamp()))
        load_snapshot(con,json.loads(r['content']))
        return {'restored':True}
    if path=='/api/workspace/snapshot/export':
        r=con.execute('SELECT content FROM snapshots WHERE id=?',(int(obj['id']),)).fetchone()
        if not r:raise ValueError('Snapshot introuvable')
        return {'snapshot':json.loads(r['content'])}
    if path=='/api/workspace/report':
        return {'markdown':export_report(con,require_profile(con,obj['profile_id']))}
    raise ValueError('Fonction non disponible dans Exam Safe')
