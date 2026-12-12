"""Tests designed to run BEFORE the examination. Nothing offensive is executed."""
import json,os,socket,subprocess,sys,tempfile,time,unittest,urllib.error,urllib.request,shutil,ast
from pathlib import Path
SRC=Path(__file__).resolve().parents[1]

class ExamSafeTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.t=tempfile.TemporaryDirectory();cls.r=Path(cls.t.name)
  shutil.copy(SRC/'server.py',cls.r/'server.py')
  shutil.copy(SRC/'workbench_backend.py',cls.r/'workbench_backend.py')
  shutil.copy(SRC/'mission_backend.py',cls.r/'mission_backend.py')
  shutil.copy(SRC/'methodology_backend.py',cls.r/'methodology_backend.py')
  shutil.copy(SRC/'index.html',cls.r/'index.html')
  shutil.copytree(SRC/'assets',cls.r/'assets')
  (cls.r/'guides').mkdir()
  port_sock=socket.socket();port_sock.bind(('127.0.0.1',0));cls.port=port_sock.getsockname()[1];port_sock.close()
  cls.url='http://127.0.0.1:'+str(cls.port)
  cls.proc=subprocess.Popen([sys.executable,'server.py','--port',str(cls.port)],cwd=cls.r,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
  for _ in range(120):
   try:
    urllib.request.urlopen(cls.url+'/api/bootstrap',timeout=.2).close();break
   except Exception:time.sleep(.05)
  else:raise RuntimeError('Server did not start')
 @classmethod
 def tearDownClass(cls):
  cls.proc.terminate();cls.proc.wait(timeout=3)
  cls.proc.stderr.close();cls.t.cleanup()
 def req(self,path,body=None,header=True,host=None):
  h={'Host':host or '127.0.0.1:'+str(self.port)}
  if body is not None:
   h['Content-Type']='application/json'
   if header:h['X-Exam-Safe']='local'
  req=urllib.request.Request(self.url+path,data=json.dumps(body).encode() if body is not None else None,headers=h,method='POST' if body is not None else 'GET')
  try:
   with urllib.request.urlopen(req,timeout=3) as resp:
    data=resp.read();return resp.status,json.loads(data) if resp.headers.get_content_type()=='application/json' else data.decode(errors='replace')
  except urllib.error.HTTPError as e:
   try: return e.code,e.read().decode(errors='replace')
   finally: e.close()
 def test_01_local_only_and_private_denial(self):
  self.assertEqual(self.req('/originaux/index.html')[0],404)
  self.assertEqual(self.req('/server.py')[0],404)
  self.assertEqual(self.req('/AUDIT_KALI.sh')[0],404)
  self.assertEqual(self.req('/api/tools/check',{'names':['nmap']})[0],400)
  self.assertEqual(self.req('/api/profile/save',{'name':'Rejected'},header=False)[0],403)
  self.assertEqual(self.req('/api/bootstrap',host='evil.example')[0],403)
 def test_02_profiles_isolated_and_persistent(self):
  a=self.req('/api/profile/save',{'name':'Sauna','config':{'ip':'10.129.95.180','domain':'egotistical-bank.local'}})[1]['id']
  b=self.req('/api/profile/save',{'name':'Return','config':{'ip':'10.129.95.241','domain':'return.local'}})[1]['id']
  self.req('/api/notes/save',{'profile_id':a,'item_id':'LAB-NOTES','text':'sauna notes'})
  self.req('/api/notes/save',{'profile_id':b,'item_id':'LAB-NOTES','text':'return notes'})
  self.req('/api/profile/activate',{'id':b})
  data=self.req('/api/bootstrap')[1]
  self.assertEqual(data['active'],b)
  self.assertEqual(next(p for p in data['profiles'] if p['id']==a)['config']['ip'],'10.129.95.180')
  self.assertEqual(next(p for p in data['profiles'] if p['id']==b)['config']['ip'],'10.129.95.241')
  self.assertNotEqual(*(n['text'] for n in data['notes']))
  con=__import__('sqlite3').connect(self.r/'.local_data/exam_safe.sqlite3')
  self.assertEqual(con.execute('SELECT COUNT(*) FROM notes').fetchone()[0],2);con.close()
 def test_03_edit_persist_reset_and_export(self):
  item={'id':'local:examtest','title':'Nmap test','category':'Linux','subcategory':'Recon','description':'manual','code':'nmap -sV {{ip}}'}
  self.assertEqual(self.req('/api/item/save',item)[0],200)
  self.assertEqual(self.req('/api/bootstrap')[1]['edits'][item['id']]['code'],item['code'])
  exp=self.req('/api/export')[1]
  self.assertEqual(exp['schema'],'OSCP_EXAM_SAFE_V1')
  self.assertNotIn('password',json.dumps(exp).lower())
  self.assertEqual(self.req('/api/item/reset',{'id':item['id']})[0],200)
  self.assertNotIn(item['id'],self.req('/api/bootstrap')[1]['edits'])
  self.assertEqual(self.req('/api/import',exp)[0],200)
  self.assertIn(item['id'],self.req('/api/bootstrap')[1]['edits'])
 def test_04_validation(self):
  self.assertEqual(self.req('/api/profile/save',{'name':'unsafe','config':{'ip':'$(curl attacker)'}})[0],400)
  self.assertEqual(self.req('/api/item/save',{'id':'../evil'})[0],400)
 def test_05_zero_command_execution_api(self):
  tree=ast.parse((SRC/'server.py').read_text())
  imported={x.names[0].name for x in ast.walk(tree) if isinstance(x,ast.Import)}
  self.assertFalse({'subprocess','requests','httpx','socket','webbrowser','asyncio'} & imported)
  self.assertNotIn('os.system(', (SRC/'server.py').read_text())
  self.assertNotIn('subprocess.run(', (SRC/'server.py').read_text())

if __name__=='__main__':unittest.main(verbosity=2)
