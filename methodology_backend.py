"""Local/manual technique checklist and methodology ordering, no execution or network access."""
import re
import datetime

STAGES=('discover','network','identities','credentials','misconfig','validate','privesc','lateral','report')
STATUSES=('todo','done','na')
ID_PATTERN=re.compile(r'^[A-Za-z0-9:_-]{1,120}$')
STEP_PATTERN=re.compile(r'^[a-z][a-z0-9_-]{0,50}$')


def initialize(con):
    con.executescript('''
       CREATE TABLE IF NOT EXISTS technique_checklists (
         profile_id INTEGER NOT NULL, machine_key TEXT NOT NULL,
         item_id TEXT NOT NULL, step_id TEXT NOT NULL,
         status TEXT NOT NULL CHECK(status IN ('todo','done','na')),
         updated_at TEXT NOT NULL,
         PRIMARY KEY(profile_id,machine_key,item_id,step_id));
       CREATE TABLE IF NOT EXISTS technique_stage_overrides (
         item_id TEXT PRIMARY KEY, stage_id TEXT NOT NULL, updated_at TEXT NOT NULL);
       CREATE TABLE IF NOT EXISTS technique_guides (
           item_id TEXT PRIMARY KEY, context_json TEXT NOT NULL, updated_at TEXT NOT NULL);
       CREATE INDEX IF NOT EXISTS ix_technique_profile ON technique_checklists(profile_id,machine_key);
    ''')


def machine_key(con,pid,key):
    if not isinstance(key,str) or len(key)>64:raise ValueError('Machine invalide')
    if not key:return ''  # checklist at profile level
    m=re.fullmatch(r'(mission|atelier):(\d+)',key)
    if not m:raise ValueError('Identifiant de machine invalide')
    table='mission_machines' if m[1]=='mission' else 'machines'
    if not con.execute(f'SELECT 1 FROM {table} WHERE id=? AND profile_id=?',(int(m[2]),pid)).fetchone():
        raise ValueError('Machine hors du profil actif')
    return key


def active(con):
    return int(con.execute("SELECT value FROM settings WHERE key='active'").fetchone()[0])


def state(con):
    pid=active(con)
    status=[dict(r) for r in con.execute('SELECT machine_key,item_id,step_id,status FROM technique_checklists WHERE profile_id=?',(pid,))]
    stages={r['item_id']:r['stage_id'] for r in con.execute('SELECT item_id,stage_id FROM technique_stage_overrides')}
    machines=[{'key':'mission:'+str(r['id']),'name':r['alias'],'ip':r['ip']}
              for r in con.execute('SELECT id,alias,ip FROM mission_machines WHERE profile_id=? ORDER BY id',(pid,))]
    machines += [{'key':'atelier:'+str(r['id']),'name':r['alias'],'ip':r['ip']}
                 for r in con.execute('SELECT id,alias,ip FROM machines WHERE profile_id=? ORDER BY id',(pid,))]
    contexts={r['item_id']:__import__('json').loads(r['context_json']) for r in con.execute('SELECT item_id,context_json FROM technique_guides')}
    return {'profile_id':pid,'statuses':status,'stages':stages,'machines':machines,'contexts':contexts}


def act(con,path,obj):
    if path=='/api/method/state':return state(con)
    pid=active(con)
    item=str(obj.get('item_id',''))
    if not ID_PATTERN.fullmatch(item):raise ValueError('Identifiant de fiche incorrect')
    now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    if path=='/api/method/guide':
        fields=('when','goal','prereq','interpret','next','alternatives')
        ctx={k:obj.get(k,'') for k in fields}
        if any(not isinstance(v,str) or len(v)>2500 for v in ctx.values()):raise ValueError('Contenu de guide incorrect')
        if not any(ctx.values()):con.execute('DELETE FROM technique_guides WHERE item_id=?',(item,))
        else:
            import json
            con.execute('''INSERT INTO technique_guides(item_id,context_json,updated_at) VALUES (?,?,?)
                ON CONFLICT(item_id) DO UPDATE SET context_json=excluded.context_json,updated_at=excluded.updated_at''',(item,json.dumps(ctx,ensure_ascii=False),now))
        return {'saved':True}
    if path=='/api/method/check':
        key=machine_key(con,pid,obj.get('machine_key',''))
        step=obj.get('step_id')
        if not isinstance(step,str) or not STEP_PATTERN.fullmatch(step):raise ValueError('Étape incorrecte')
        status=obj.get('status')
        if status not in STATUSES:raise ValueError('Statut incorrect')
        con.execute('''INSERT INTO technique_checklists VALUES(?,?,?,?,?,?)
          ON CONFLICT(profile_id,machine_key,item_id,step_id) DO UPDATE
          SET status=excluded.status,updated_at=excluded.updated_at''',(pid,key,item,step,status,now))
        return {'saved':True,'status':status}
    if path=='/api/method/reset':
        key=machine_key(con,pid,obj.get('machine_key',''))
        con.execute('DELETE FROM technique_checklists WHERE profile_id=? AND machine_key=? AND item_id=?',(pid,key,item))
        return {'reset':True}
    if path=='/api/method/stage':
        stage=obj.get('stage_id')
        if stage!='' and stage not in STAGES:raise ValueError('Étape méthodologique inconnue')
        if stage=='':con.execute('DELETE FROM technique_stage_overrides WHERE item_id=?',(item,))
        else:
            con.execute('''INSERT INTO technique_stage_overrides VALUES (?,?,?)
              ON CONFLICT(item_id) DO UPDATE SET stage_id=excluded.stage_id,updated_at=excluded.updated_at''',(item,stage,now))
        return {'saved':True,'stage_id':stage}
    raise ValueError('Action non reconnue')
