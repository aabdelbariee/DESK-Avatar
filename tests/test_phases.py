"""Phase filtering / migration: no offensive execution or network to external destinations."""
import json,os,socket,sqlite3,subprocess,sys,tempfile,time,unittest,urllib.error,urllib.request,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class PhaseAPITests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.t=tempfile.TemporaryDirectory();cls.root=Path(cls.t.name)
  shutil.copy(ROOT/'server.py',cls.root/'server.py');shutil.copy(ROOT/'workbench_backend.py',cls.root/'workbench_backend.py');shutil.copy(ROOT/'mission_backend.py',cls.root/'mission_backend.py');shutil.copy(ROOT/'methodology_backend.py',cls.root/'methodology_backend.py');shutil.copy(ROOT/'index.html',cls.root/'index.html')
  shutil.copytree(ROOT/'assets',cls.root/'assets')
  (cls.root/'guides').mkdir()
  # Exercise migration from the existing v1 schema (without phases).
  (cls.root/'.local_data').mkdir()
  con=sqlite3.connect(cls.root/'.local_data/exam_safe.sqlite3')
  con.execute('CREATE TABLE edits (id TEXT PRIMARY KEY,title TEXT NOT NULL,category TEXT NOT NULL,subcategory TEXT NOT NULL,code TEXT NOT NULL,description TEXT NOT NULL,revision INTEGER NOT NULL DEFAULT 1,updated_at TEXT NOT NULL)')
  con.execute("INSERT INTO edits VALUES ('d01:pre1','Older','Web','Recon','curl {{ip}}','',2,'yesterday')")
  con.commit();con.close()
  with socket.socket() as sk:
   sk.bind(('127.0.0.1',0));cls.port=sk.getsockname()[1]
  cls.url=f'http://127.0.0.1:{cls.port}'
  cls.proc=subprocess.Popen([sys.executable,'server.py','--port',str(cls.port)],cwd=cls.root,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
  for _ in range(100):
   try:
    urllib.request.urlopen(cls.url+'/api/bootstrap',timeout=.2).close();break
   except Exception:time.sleep(.04)
  else:raise RuntimeError('Local server failed')
 @classmethod
 def tearDownClass(cls):
  cls.proc.terminate();cls.proc.wait(timeout=4);cls.proc.stderr.close();cls.t.cleanup()
 def api(self,path,body=None):
  opts={'headers':{'X-Exam-Safe':'local','Content-Type':'application/json'}}
  if body is not None:opts['data']=json.dumps(body).encode()
  req=urllib.request.Request(self.url+path,**opts)
  try:
   with urllib.request.urlopen(req,timeout=4) as r:return r.status,json.loads(r.read())
  except urllib.error.HTTPError as e:
   try: return e.code,json.loads(e.read())
   finally: e.close()
 def test_migration_keeps_old_edit(self):
  data=self.api('/api/bootstrap')[1]
  self.assertEqual(data['edits']['d01:pre1']['title'],'Older')
  self.assertIsNone(data['edits']['d01:pre1']['phases'])
  con=sqlite3.connect(self.root/'.local_data/exam_safe.sqlite3')
  self.assertIn('phases',[r[1] for r in con.execute('PRAGMA table_info(edits)')]);con.close()
 def test_phase_multiselect_persistence_and_export(self):
  payload={'id':'local:multi-phase','title':'AD + Pivot','category':'Active Directory','subcategory':'Lab','code':'echo {{domain}}','description':'Tests','phases':['ad','pivot']}
  self.assertEqual(self.api('/api/item/save',payload)[0],200)
  self.assertEqual(self.api('/api/bootstrap')[1]['edits'][payload['id']]['phases'],['ad','pivot'])
  export=self.api('/api/export')[1]
  self.assertEqual(export['edits'][payload['id']]['phases'],['ad','pivot'])
  self.assertEqual(self.api('/api/import',export)[0],200)
  self.assertEqual(self.api('/api/bootstrap')[1]['edits'][payload['id']]['phases'],['ad','pivot'])
  self.assertEqual(self.api('/api/item/reset',{'id':payload['id']})[0],200)
  self.assertNotIn(payload['id'],self.api('/api/bootstrap')[1]['edits'])
 def test_invalid_phases_rejected(self):
  for value in [['invented'],['ad','ad'],['ad',123], 'ad']:
   self.assertEqual(self.api('/api/item/save',{'id':'local:fail','title':'x','code':'echo x','phases':value})[0],400)
 def test_all_originals_not_served_and_no_execute_endpoint(self):
  self.assertEqual(self.api('/api/tools/check',{'names':['nmap']})[0],400)
  for path in ('/server.py','/originaux/index.html','/.local_data/exam_safe.sqlite3'):
   req=urllib.request.Request(self.url+path)
   with self.assertRaises(urllib.error.HTTPError) as e:urllib.request.urlopen(req,timeout=3)
   try: self.assertEqual(e.exception.code,404)
   finally: e.exception.close()
if __name__=='__main__':unittest.main()
