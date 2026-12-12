"""Recette complémentaire : véritable API HTTP + SQLite isolés en répertoire temporaire.
Aucune commande de pentest n'est exécutée.
"""
import json, socket, subprocess, sys, tempfile, time, unittest, urllib.request, urllib.error, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Recette(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.t=tempfile.TemporaryDirectory();cls.r=Path(cls.t.name)
  for n in ('server.py','mission_backend.py','workbench_backend.py','methodology_backend.py','index.html','mission.html'):
   shutil.copy(ROOT/n,cls.r/n)
  shutil.copytree(ROOT/'assets',cls.r/'assets')
  s=socket.socket();s.bind(('127.0.0.1',0));cls.port=s.getsockname()[1];s.close()
  cls.base=f'http://127.0.0.1:{cls.port}'
  cls.proc=subprocess.Popen([sys.executable,'server.py','--port',str(cls.port)],cwd=cls.r,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
  for _ in range(80):
   try:urllib.request.urlopen(cls.base+'/api/bootstrap',timeout=.25).close();break
   except Exception:time.sleep(.04)
  else:raise RuntimeError('Backend non démarré')
 @classmethod
 def tearDownClass(cls):
  cls.proc.terminate();cls.proc.wait(timeout=3);cls.proc.stderr.close();cls.t.cleanup()
 def request(self,path,body=None):
  h={'Content-Type':'application/json','X-Exam-Safe':'local'}
  req=urllib.request.Request(self.base+path,data=json.dumps(body).encode() if body is not None else None,headers=h,method='POST' if body is not None else 'GET')
  try:
   with urllib.request.urlopen(req,timeout=3) as r:
    b=r.read();return r.status,json.loads(b) if r.headers.get_content_type()=='application/json' else b
  except urllib.error.HTTPError as e:
   try: return e.code,e.read().decode()
   finally: e.close()
 def post(self,path,data):
  st,r=self.request(path,data);self.assertEqual(st,200,f'{path}: {r}');return r
 def test_a_delete_profile_cleans_legacy_and_workbench(self):
  pid=self.post('/api/profile/save',{'name':'Victim','config':{'ip':'192.0.2.15'}})['id']
  self.post('/api/profile/activate',{'id':pid})
  self.post('/api/mission/save',{'kind':'machines','alias':'OLD-SECRET-LAB','ip':'192.0.2.11'})
  m=self.post('/api/workspace/machine/save',{'profile_id':pid,'alias':'old-wb','ip':'192.0.2.22'})['id']
  self.post('/api/workspace/record/save',{'profile_id':pid,'machine_id':m,'kind':'note','title':'old-record','content':'should disappear'})
  self.post('/api/profile/delete',{'id':pid})
  new=self.post('/api/profile/save',{'name':'CleanLab','config':{}})['id']
  self.assertEqual(new,pid,'Le test doit reproduire la réutilisation du même identifiant SQLite')
  self.post('/api/profile/activate',{'id':new})
  self.assertEqual(self.request('/api/mission/state')[1]['machines'],[])
  self.assertEqual(self.post('/api/workspace/get',{'profile_id':new})['records'],[])
  self.assertEqual(self.post('/api/workspace/get',{'profile_id':new})['machines'],[])
 def test_b_full_export_import_restores_all_workspaces(self):
  active=self.request('/api/bootstrap')[1]['active']
  ma=self.post('/api/mission/save',{'kind':'machines','alias':'PRESERVE-MISSION','ip':'192.0.2.50'})['id']
  self.post('/api/mission/save',{'kind':'observations','machine_id':str(ma),'title':'TCP 22','detail':'observation manuelle'})
  w=self.post('/api/workspace/machine/save',{'profile_id':active,'alias':'PRESERVE-WB','ip':'192.0.2.60'})['id']
  self.post('/api/workspace/record/save',{'profile_id':active,'machine_id':w,'kind':'proof','title':'preuve capture','content':'capture locale'})
  exported=self.request('/api/export')[1]
  self.assertEqual(exported['schema'],'OSCP_EXAM_SAFE_V1')
  self.assertIn('full_snapshot',exported)
  self.post('/api/mission/delete',{'kind':'machines','id':ma})
  self.post('/api/workspace/machine/delete',{'profile_id':active,'id':w})
  self.post('/api/import',exported)
  self.assertTrue(any(x['alias']=='PRESERVE-MISSION' for x in self.request('/api/mission/state')[1]['machines']))
  self.assertTrue(any(x['alias']=='PRESERVE-WB' for x in self.post('/api/workspace/get',{'profile_id':active})['machines']))
  self.assertTrue(any(x['title']=='preuve capture' for x in self.post('/api/workspace/get',{'profile_id':active})['records']))
 def test_c_invalid_endpoints_and_invalid_import(self):
  for path in ('/api/tools/check','/api/execute','/server.py','/originaux/index.html','/.local_data/exam_safe.sqlite3'):
   self.assertIn(self.request(path)[0],(400,404),path)
  self.assertEqual(self.request('/api/import',{'schema':'OSCP_EXAM_SAFE_V1','profiles':[]})[0],400)
  self.assertEqual(self.request('/api/import',{'schema':'OSCP_EXAM_SAFE_V1','full_snapshot':{'format':'WRONG'}})[0],400)
if __name__=='__main__':unittest.main(verbosity=2)
