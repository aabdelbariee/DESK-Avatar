#!/usr/bin/env python3
"""OSCP Exam Safe: reference-only local application. Standard library only.
No subprocess, shell, scanning, AI, external HTTP clients, timers or background jobs.
"""
import argparse
import datetime
import json
import os
import re
import sqlite3
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from threading import RLock
from workbench_backend import init_db, workspace, process, snapshot_data, load_snapshot
import mission_backend as mission
import methodology_backend as methodology

ROOT = Path(__file__).resolve().parent
DATA = ROOT / '.local_data'
DB = DATA / 'exam_safe.sqlite3'
LOCK = RLock()
MAX_BODY = 8000000
ALLOWED_PROFILE = {'ip','kali','domain','dc','user','http','https','lport','interface','toolroot'}
PHASE_IDS = ('recon','enum','initial','linux-privesc','windows-privesc','ad','pivot','post','report')
def valid_phases(value):
    if value is None:return None
    if not isinstance(value,list) or len(value)>len(PHASE_IDS) or len(set(map(str,value)))!=len(value) or any(v not in PHASE_IDS for v in value):
        raise ValueError('Liste de phases invalide')
    return value
SAFE_VALUE = re.compile(r'^[A-Za-z0-9_.:/@\\-]{0,255}$')
DEFAULTS = {'ip':'','kali':'','domain':'','dc':'','user':'','http':'80','https':'443','lport':'4444','interface':'tun0','toolroot':'/home/kali/Desktop/script'}

def connect():
    DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(DATA,0o700)
    con=sqlite3.connect(DB)
    con.row_factory=sqlite3.Row
    con.execute('PRAGMA journal_mode=WAL')
    con.execute('PRAGMA busy_timeout=2000')
    con.executescript('''
        CREATE TABLE IF NOT EXISTS profiles(id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, config TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS edits(id TEXT PRIMARY KEY, title TEXT NOT NULL, category TEXT NOT NULL, subcategory TEXT NOT NULL, code TEXT NOT NULL, description TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 1, updated_at TEXT NOT NULL, phases TEXT DEFAULT NULL);
        CREATE TABLE IF NOT EXISTS notes(profile_id INTEGER NOT NULL, item_id TEXT NOT NULL, text TEXT NOT NULL, updated_at TEXT NOT NULL, PRIMARY KEY(profile_id,item_id));
        CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY AUTOINCREMENT, item_id TEXT NOT NULL, old TEXT, new TEXT, updated_at TEXT NOT NULL);
    ''')
    # Migration non destructive depuis Exam Safe v1 (colonne absente).
    if 'phases' not in [row['name'] for row in con.execute('PRAGMA table_info(edits)')]:
        con.execute('ALTER TABLE edits ADD COLUMN phases TEXT DEFAULT NULL')
    if not con.execute('SELECT id FROM profiles LIMIT 1').fetchone():
        con.execute('INSERT INTO profiles(name,config) VALUES (?,?)',('Lab vide',json.dumps(DEFAULTS)))
        con.execute('INSERT OR REPLACE INTO settings VALUES (?,?)',('active','1'))
    con.executescript('''
        CREATE TABLE IF NOT EXISTS vault_meta(
          profile_id INTEGER PRIMARY KEY, salt TEXT NOT NULL,
          verify_iv TEXT NOT NULL, verify_cipher TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS vault_credentials(
          id INTEGER PRIMARY KEY AUTOINCREMENT, profile_id INTEGER NOT NULL,
          machine_id INTEGER, iv TEXT NOT NULL, ciphertext TEXT NOT NULL,
          created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS idx_vault_credential_profile ON vault_credentials(profile_id,machine_id);
    ''')
    mission.initialize(con)
    methodology.initialize(con)
    init_db(con)
    con.commit()
    try:os.chmod(DB,0o600)
    except OSError:pass
    return con

def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def bootstrap(con):
    return {
        'profiles':[{'id':r['id'],'name':r['name'],'config':json.loads(r['config'])} for r in con.execute('SELECT * FROM profiles ORDER BY id')],
        'active':int(con.execute("SELECT value FROM settings WHERE key='active'").fetchone()['value']),
        'edits':{r['id']:{**dict(r),'phases':json.loads(r['phases']) if r['phases'] is not None else None} for r in con.execute('SELECT * FROM edits')},
        'notes':[dict(r) for r in con.execute('SELECT * FROM notes')]
    }

def validate_config(src):
    if not isinstance(src,dict):raise ValueError('Configuration de profil invalide')
    out={}
    for k in ALLOWED_PROFILE:
        v=str(src.get(k,DEFAULTS[k]));
        if not SAFE_VALUE.fullmatch(v):raise ValueError('Caractères interdits pour '+k)
        out[k]=v
    return out

def send_json(h,obj,status=200):
    data=json.dumps(obj,ensure_ascii=False).encode('utf8')
    h.send_response(status);h.send_header('Content-Type','application/json; charset=utf-8');h.send_header('Content-Length',str(len(data)))
    h.send_header('Cache-Control','no-store');h.end_headers();h.wfile.write(data)

class Handler(BaseHTTPRequestHandler):
    server_version='DESK-Avatar-v2'
    def log_message(self,*args):pass
    def end_headers(self):
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; font-src 'none'; frame-src 'none'; object-src 'none'; form-action 'none'; base-uri 'none'")
        super().end_headers()
    def valid_host(self):
        return self.headers.get('Host') in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}')
    def can_write(self):
        origin=self.headers.get('Origin')
        return self.headers.get('X-Exam-Safe')=='local' and (not origin or origin in (f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'))
    def do_GET(self):
        if not self.valid_host():return send_json(self,{'error':'Requête locale uniquement'},403)
        path=urlparse(self.path).path
        if path=='/api/bootstrap':
            with LOCK:
                con=connect()
                try:return send_json(self,bootstrap(con))
                finally:con.close()
        if path=='/api/method/state':
            with LOCK:
                con=connect()
                try:return send_json(self,methodology.state(con))
                finally:con.close()
        if path=='/api/mission/state':
            with LOCK:
                con=connect()
                try:return send_json(self,mission.state(con))
                finally:con.close()
        if path=='/api/mission/snapshots':
            return send_json(self,{'snapshots':list_snapshots()})
        if path=='/api/mission/report':
            with LOCK:
                con=connect()
                try:
                    data=mission.report(con).encode('utf8')
                    self.send_response(200);self.send_header('Content-Type','text/markdown; charset=utf-8')
                    self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data);return
                finally:con.close()
        if path=='/api/export':
            with LOCK:
                con=connect()
                try:
                    data=bootstrap(con)
                    data['schema']='OSCP_EXAM_SAFE_V1'
                    # Export complet des tables métier, y compris Mission et Atelier.
                    # Les snapshots historiques internes sont exclus pour éviter une
                    # expansion récursive. Ne jamais publier cet export non chiffré.
                    snapshot=snapshot_data(con)
                    # Exports JSON ordinaires = jamais de secrets, meme chiffrés.
                    snapshot['tables'].pop('vault_meta',None)
                    snapshot['tables'].pop('vault_credentials',None)
                    data['full_snapshot']=snapshot
                    return send_json(self,data)
                finally:con.close()
        routes={'/':ROOT/'index.html','/index.html':ROOT/'index.html',
            '/mission.html':ROOT/'mission.html', '/assets/mission.js':ROOT/'assets/mission.js', '/assets/mission.css':ROOT/'assets/mission.css',
            '/assets/app.js':ROOT/'assets/app.js','/assets/search.js':ROOT/'assets/search.js','/assets/vault.js':ROOT/'assets/vault.js','/assets/vault_ui.js':ROOT/'assets/vault_ui.js','/assets/style.css':ROOT/'assets/style.css',
            '/assets/cyberpunk.css':ROOT/'assets/cyberpunk.css','/assets/avatar-dynamic.css':ROOT/'assets/avatar-dynamic.css',
            '/assets/catalog.json':ROOT/'assets/catalog.json','/assets/guide.css':ROOT/'assets/guide.css',
            '/assets/studio.js':ROOT/'assets/studio.js','/assets/studio.css':ROOT/'assets/studio.css',
            '/assets/rules.json':ROOT/'assets/rules.json',
            '/assets/methodology.js':ROOT/'assets/methodology.js','/assets/methodology.css':ROOT/'assets/methodology.css',
            '/assets/avatar-guides.js':ROOT/'assets/avatar-guides.js','/assets/avatar-guides.css':ROOT/'assets/avatar-guides.css','/assets/tool-paths.json':ROOT/'assets/tool-paths.json',
            '/branding/favicon.png':ROOT/'branding/favicon.png','/branding/aang-icon.png':ROOT/'branding/aang-icon.png',
            '/branding/neon-monk.png':ROOT/'branding/neon-monk.png',
            '/branding/neon-monk-favicon.png':ROOT/'branding/neon-monk-favicon.png'}
        if re.fullmatch(r'/guides/d\d{2}\.html',path): routes[path]=ROOT/path.lstrip('/')
        file=routes.get(path)
        if not file or not file.is_file():return self.send_error(404,'Resource not found')
        data=file.read_bytes();typ=('image/png' if file.suffix=='.png' else 'application/json' if file.suffix=='.json' else 'text/javascript' if file.suffix=='.js' else 'text/css' if file.suffix=='.css' else 'text/html')
        self.send_response(200);self.send_header('Content-Type',typ+'; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_POST(self):
        if not self.valid_host() or not self.can_write():return send_json(self,{'error':'Ecriture refusée'},403)
        if self.headers.get('Content-Type','').split(';')[0]!='application/json':return send_json(self,{'error':'JSON requis'},415)
        try:
            length=int(self.headers.get('Content-Length','-1'))
            if length<0 or length>MAX_BODY:raise ValueError('Taille invalide')
            obj=json.loads(self.rfile.read(length))
            if not isinstance(obj,dict):raise ValueError('Objet requis')
            route=urlparse(self.path).path
            if route=='/api/mission/snapshot/create':
                with LOCK:return send_json(self,{'created':create_snapshot()})
            if route=='/api/mission/snapshot/restore':
                with LOCK:return send_json(self,{'restored':restore_snapshot(str(obj.get('name','')))})
            with LOCK:
                con=connect()
                try:
                    out=self.perform(con,route,obj)
                    con.commit()
                    return send_json(self,out)
                finally:con.close()
        except (ValueError,sqlite3.Error,TypeError,KeyError) as e:
            return send_json(self,{'error':str(e)},400)
    def perform(self,con,path,obj):
        if path.startswith('/api/method/'):
            return methodology.act(con,path,obj)
        if path.startswith('/api/mission/'):
            return mission.act(con,path,obj)
        if path.startswith('/api/vault/'):
            return vault_action(con,path,obj)
        if path=='/api/profile/save':
            name=str(obj.get('name','')).strip()[:100]
            if not name:raise ValueError('Nom requis')
            config=validate_config(obj.get('config',{}))
            id_=obj.get('id')
            if id_:
                old=con.execute('SELECT id FROM profiles WHERE id=?',(id_,)).fetchone()
                if not old:raise ValueError('Profil introuvable')
                con.execute('UPDATE profiles SET name=?,config=? WHERE id=?',(name,json.dumps(config),id_))
            else:
                id_=con.execute('INSERT INTO profiles(name,config) VALUES (?,?)',(name,json.dumps(config))).lastrowid
            return {'id':id_,'saved':True}
        if path=='/api/profile/activate':
            id_=int(obj['id'])
            if not con.execute('SELECT 1 FROM profiles WHERE id=?',(id_,)).fetchone():raise ValueError('Profil inconnu')
            con.execute('INSERT OR REPLACE INTO settings VALUES (?,?)',('active',str(id_)))
            return {'active':id_}
        if path=='/api/profile/delete':
            id_=int(obj['id'])
            if con.execute('SELECT count(*) FROM profiles').fetchone()[0]<=1:raise ValueError('Conserver au moins un profil')
            # Supprimer TOUTES les données liées au profil, y compris les tables du
            # tableau de mission historique. Sinon SQLite peut réutiliser un id
            # et exposer les observations d'un ancien lab dans le suivant.
            con.execute('DELETE FROM record_versions WHERE record_id IN (SELECT id FROM records WHERE profile_id=?)',(id_,))
            con.execute('DELETE FROM records WHERE profile_id=?',(id_,))
            con.execute('DELETE FROM machines WHERE profile_id=?',(id_,))
            con.execute('DELETE FROM prefs WHERE profile_id=?',(id_,))
            con.execute('DELETE FROM notes WHERE profile_id=?',(id_,))
            con.execute('DELETE FROM technique_checklists WHERE profile_id=?',(id_,))
            for table in ('mission_machines','mission_observations','mission_attempts','mission_checkpoints','mission_routes'):
                con.execute(f'DELETE FROM {table} WHERE profile_id=?',(id_,))
            con.execute('DELETE FROM mission_session WHERE profile_id=?',(id_,))
            con.execute('DELETE FROM vault_credentials WHERE profile_id=?',(id_,))
            con.execute('DELETE FROM vault_meta WHERE profile_id=?',(id_,))
            con.execute('DELETE FROM profiles WHERE id=?',(id_,))
            next_=con.execute('SELECT id FROM profiles ORDER BY id LIMIT 1').fetchone()[0]
            con.execute('INSERT OR REPLACE INTO settings VALUES (?,?)',('active',str(next_)))
            return {'deleted':True}
        if path=='/api/item/save':
            id_=str(obj.get('id',''))
            if not re.fullmatch(r'[A-Za-z0-9:_-]{1,120}',id_):raise ValueError('Identifiant invalide')
            fields=[str(obj.get(k,'')) for k in ('title','category','subcategory','code','description')]
            if len(fields[3])>50000 or any(len(s)>10000 for i,s in enumerate(fields) if i!=3):raise ValueError('Fiche trop longue')
            phases=valid_phases(obj.get('phases'))
            old=con.execute('SELECT * FROM edits WHERE id=?',(id_,)).fetchone()
            if old and obj.get('revision') is not None and int(obj['revision'])!=old['revision']:
                raise ValueError('Conflit de révision : fiche modifiée ailleurs, recharger')
            rev=(old['revision']+1) if old else 1
            con.execute('INSERT INTO history(item_id,old,new,updated_at) VALUES(?,?,?,?)',(id_,json.dumps(dict(old),ensure_ascii=False) if old else None,json.dumps(fields,ensure_ascii=False),stamp()))
            con.execute('''INSERT INTO edits(id,title,category,subcategory,code,description,revision,updated_at,phases) VALUES (?,?,?,?,?,?,?,?,?)
                ON CONFLICT(id) DO UPDATE SET title=excluded.title,category=excluded.category,subcategory=excluded.subcategory,code=excluded.code,description=excluded.description,revision=excluded.revision,updated_at=excluded.updated_at,phases=excluded.phases''',(id_,*fields,rev,stamp(),json.dumps(phases) if phases is not None else None))
            return {'saved':True,'revision':rev}
        if path=='/api/item/versions':
            ident=str(obj.get('id',''))
            return {'versions':[{'id':r['id'],'old':json.loads(r['old']) if r['old'] else None,'updated_at':r['updated_at']} for r in con.execute('SELECT * FROM history WHERE item_id=? ORDER BY id DESC LIMIT 30',(ident,))]}
        if path=='/api/item/restore':
            ident=str(obj.get('id',''))
            hist=con.execute('SELECT * FROM history WHERE id=? AND item_id=?',(int(obj.get('history_id',0)),ident)).fetchone()
            if not hist:raise ValueError('Version introuvable')
            current=con.execute('SELECT * FROM edits WHERE id=?',(ident,)).fetchone()
            if current and obj.get('revision') is not None and current['revision']!=int(obj['revision']):raise ValueError('Conflit de révision')
            con.execute('INSERT INTO history(item_id,old,new,updated_at) VALUES (?,?,?,?)',(ident,json.dumps(dict(current),ensure_ascii=False) if current else None,hist['old'],stamp()))
            past=json.loads(hist['old']) if hist['old'] else None
            if past:
                con.execute('INSERT OR REPLACE INTO edits(id,title,category,subcategory,code,description,revision,updated_at,phases) VALUES (?,?,?,?,?,?,?,?,?)',
                    (ident,past['title'],past['category'],past['subcategory'],past['code'],past['description'],(current['revision'] if current else 0)+1,stamp(),past.get('phases')))
            else:con.execute('DELETE FROM edits WHERE id=?',(ident,))
            return {'restored':True}
        if path=='/api/item/reset':
            id_=str(obj.get('id',''))
            old=con.execute('SELECT * FROM edits WHERE id=?',(id_,)).fetchone()
            if old:con.execute('INSERT INTO history(item_id,old,new,updated_at) VALUES (?,?,?,?)',(id_,json.dumps(dict(old),ensure_ascii=False),None,stamp()))
            con.execute('DELETE FROM edits WHERE id=?',(id_,))
            return {'reset':True}
        if path=='/api/notes/save':
            pid=int(obj['profile_id']);key=str(obj['item_id']);note=str(obj.get('text',''))
            if len(note)>10000 or len(key)>120:raise ValueError('Note invalide')
            if not con.execute('SELECT 1 FROM profiles WHERE id=?',(pid,)).fetchone():raise ValueError('Profil inconnu')
            con.execute('INSERT INTO notes VALUES (?,?,?,?) ON CONFLICT(profile_id,item_id) DO UPDATE SET text=excluded.text,updated_at=excluded.updated_at',(pid,key,note,stamp()))
            return {'saved':True}
        if path=='/api/import':
            if obj.get('schema') not in ('OSCP_EXAM_SAFE_V1','OSCP_EXAM_SAFE_V2'):
                raise ValueError('Format de sauvegarde incorrect')
            # Sauvegarde complète avant import ; accepte aussi les anciens exports V1.
            process(con,'/api/workspace/snapshot/create',{'label':'Avant import de profils/fiches'})
            if isinstance(obj.get('full_snapshot'),dict):
                backup=obj.get('full_snapshot')
                if not isinstance(backup,dict):raise ValueError('Archive V2 incomplète')
                load_snapshot(con,backup)
                if not con.execute('SELECT 1 FROM profiles LIMIT 1').fetchone():
                    raise ValueError('Archive sans profil')
                a=con.execute("SELECT value FROM settings WHERE key='active'").fetchone()
                if not a or not con.execute('SELECT 1 FROM profiles WHERE id=?',(a['value'],)).fetchone():
                    raise ValueError('Profil actif incohérent')
                return {'imported':True,'full_snapshot':True}
            # L'export historique V1 ne contient pas les journaux Mission/Atelier.
            # Il faut vider ces données à l'import pour éviter qu'un nouvel id
            # de profil ne récupère des observations d'un laboratoire précédent.
            con.execute('DELETE FROM record_versions')
            con.execute('DELETE FROM records');con.execute('DELETE FROM machines');con.execute('DELETE FROM prefs')
            for table in ('mission_machines','mission_observations','mission_attempts','mission_checkpoints','mission_routes','mission_session'):
                con.execute(f'DELETE FROM {table}')
            con.execute('DELETE FROM vault_credentials');con.execute('DELETE FROM vault_meta')
            con.execute('DELETE FROM technique_checklists');con.execute('DELETE FROM technique_stage_overrides');con.execute('DELETE FROM technique_guides');con.execute('DELETE FROM notes');con.execute('DELETE FROM edits');con.execute('DELETE FROM profiles');con.execute('DELETE FROM settings')
            ids=[]
            for p in obj.get('profiles',[]):
                cfg=validate_config(p['config'])
                con.execute('INSERT INTO profiles(id,name,config) VALUES(?,?,?)',(int(p['id']),str(p['name'])[:100],json.dumps(cfg)))
                ids.append(int(p['id']))
            if not ids:raise ValueError('Sauvegarde sans profils')
            active=int(obj.get('active',ids[0]));active=active if active in ids else ids[0]
            con.execute('INSERT INTO settings VALUES (?,?)',('active',str(active)))
            for id_,v in obj.get('edits',{}).items():
                if not re.fullmatch(r'[A-Za-z0-9:_-]{1,120}',id_):continue
                fields=[str(v.get(k,'')) for k in ('title','category','subcategory','code','description')]
                if len(fields[3])>50000:continue
                ph=valid_phases(v.get('phases'))
                con.execute('INSERT INTO edits(id,title,category,subcategory,code,description,revision,updated_at,phases) VALUES (?,?,?,?,?,?,?,?,?)',(id_,*fields,int(v.get('revision',1)),stamp(),json.dumps(ph) if ph is not None else None))
            for n in obj.get('notes',[]):
                if int(n['profile_id']) in ids:
                    con.execute('INSERT INTO notes VALUES (?,?,?,?)',(int(n['profile_id']),str(n['item_id'])[:120],str(n['text'])[:10000],stamp()))
            return {'imported':True}
        if path.startswith('/api/workspace/'):
            return process(con,path,obj)
        raise ValueError('Action indisponible en mode Exam Safe')

def vault_action(con,path,obj):
    """Receives ciphertext only. Server cannot decrypt or learn credentials."""
    import base64
    pid=int(obj.get('profile_id',0))
    if not con.execute('SELECT 1 FROM profiles WHERE id=?',(pid,)).fetchone():
        raise ValueError('Profil inexistant')
    def valid_b64(x,maxbytes=16000):
        if not isinstance(x,str) or not x or len(x)>maxbytes*2:
            raise ValueError('Donnée chiffrée invalide')
        try:buf=base64.b64decode(x,validate=True)
        except Exception as ex:raise ValueError('Base64 invalide') from ex
        if not (8<=len(buf)<=maxbytes):raise ValueError('Taille cryptographique invalide')
        return x
    def owned_machine(v):
        if v in (None,''):return None
        mid=int(v)
        if not con.execute('SELECT id FROM machines WHERE id=? AND profile_id=?',(mid,pid)).fetchone():
            raise ValueError('Machine étrangère au profil')
        return mid
    row=con.execute('SELECT * FROM vault_meta WHERE profile_id=?',(pid,)).fetchone()
    if path=='/api/vault/list':
        return {'profile_id':pid,'meta':dict(row) if row else None,
                'credentials':[dict(c) for c in con.execute('SELECT * FROM vault_credentials WHERE profile_id=? ORDER BY id DESC',(pid,))]}
    if path=='/api/vault/init':
        if row:raise ValueError('Coffre déjà initialisé')
        salt=valid_b64(obj.get('salt'));iv=valid_b64(obj.get('verify_iv'));cipher=valid_b64(obj.get('verify_cipher'))
        if len(base64.b64decode(salt))!=16 or len(base64.b64decode(iv))!=12:
            raise ValueError('Paramètres cryptographiques invalides')
        con.execute('INSERT INTO vault_meta VALUES (?,?,?,?)',(pid,salt,iv,cipher))
        return {'created':True}
    if path=='/api/vault/save':
        if not row:raise ValueError('Déverrouiller ou initialiser le coffre')
        mid=owned_machine(obj.get('machine_id'))
        iv=valid_b64(obj.get('iv'));cipher=valid_b64(obj.get('ciphertext'))
        if len(base64.b64decode(iv))!=12:raise ValueError('IV AES-GCM invalide')
        id_=int(obj.get('id') or 0)
        if id_:
            result=con.execute('UPDATE vault_credentials SET machine_id=?,iv=?,ciphertext=?,updated_at=? WHERE id=? AND profile_id=?',
              (mid,iv,cipher,stamp(),id_,pid))
            if not result.rowcount:raise ValueError('Credential absent de ce lab')
        else:
            id_=con.execute('INSERT INTO vault_credentials(profile_id,machine_id,iv,ciphertext,created_at,updated_at) VALUES (?,?,?,?,?,?)',
              (pid,mid,iv,cipher,stamp(),stamp())).lastrowid
        return {'saved':True,'id':id_}
    if path=='/api/vault/delete':
        id_=int(obj.get('id',0))
        if not con.execute('DELETE FROM vault_credentials WHERE id=? AND profile_id=?',(id_,pid)).rowcount:
            raise ValueError('Credential inconnu')
        return {'deleted':True}
    if path=='/api/vault/reset':
        # Explicit destructive operation; phrase validation happens in client.
        con.execute('DELETE FROM vault_credentials WHERE profile_id=?',(pid,))
        con.execute('DELETE FROM vault_meta WHERE profile_id=?',(pid,))
        return {'reset':True}
    raise ValueError('Route coffre inexistante')

def list_snapshots():
    folder=DATA/'snapshots'
    if not folder.exists():return []
    return [{'name':p.name,'bytes':p.stat().st_size} for p in sorted(folder.glob('safe-*.sqlite3'),reverse=True)[:30] if p.is_file()]

def create_snapshot():
    folder=DATA/'snapshots';folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    import uuid
    name='safe-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]+'.sqlite3'
    dest=folder/name
    src=connect()
    try:
        out=sqlite3.connect(dest)
        try:src.backup(out)
        finally:out.close()
    finally:src.close()
    os.chmod(dest,0o600)
    return name

def restore_snapshot(name):
    if not re.fullmatch(r'safe-[0-9TZ]{16}-[a-f0-9]{6}\.sqlite3',name):raise ValueError('Snapshot inconnu')
    file=DATA/'snapshots'/name
    if not file.is_file():raise ValueError('Snapshot absent')
    # Always create a recovery point BEFORE restore; never touches original HTML sources.
    create_snapshot()
    source=sqlite3.connect(f'file:{file}?mode=ro',uri=True)
    target=connect()
    try:source.backup(target)
    finally:source.close();target.close()
    return True

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8766);args=parser.parse_args()
    c=connect();c.close()
    http=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    print(f'DESK Avatar v2 · Exam Safe http://127.0.0.1:{http.server_port} (Ctrl+C pour quitter)',flush=True)
    print('Aucun diagnostic, subprocess, scan, exploitation ou accès cloud intégré.',flush=True)
    try:http.serve_forever()
    except KeyboardInterrupt:pass
    finally:http.server_close()
if __name__=='__main__':main()
