"""Vault/storage API verification, no target connections or offensive commands."""
import json, subprocess, tempfile, unittest, os, shutil, socket, time, sys, sqlite3
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parents[1]
class DynamicBackend(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='avatar-vault-')
        self.path=Path(self.temp.name)
        for name in ('server.py','workbench_backend.py','mission_backend.py','methodology_backend.py','index.html','mission.html'):
            shutil.copy2(ROOT/name,self.path/name)
        shutil.copytree(ROOT/'assets',self.path/'assets')
        shutil.copytree(ROOT/'branding',self.path/'branding')
        with socket.socket() as sk:sk.bind(('127.0.0.1',0));self.port=sk.getsockname()[1]
        self.proc=subprocess.Popen([sys.executable,'server.py','--port',str(self.port)],cwd=self.path,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        self.url=f'http://127.0.0.1:{self.port}'
        for i in range(100):
            try:self.get('/api/bootstrap');break
            except Exception:time.sleep(.03)
        else:raise RuntimeError('Serveur indisponible')
    def tearDown(self):
        self.proc.terminate()
        try:self.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait()
        if self.proc.stderr:self.proc.stderr.close()
        self.temp.cleanup()
    def get(self,path):
        with urlopen(self.url+path,timeout=4) as r:return json.loads(r.read())
    def post(self,path,value):
        req=Request(self.url+'/api/'+path,data=json.dumps(value).encode(),method='POST',headers={'Content-Type':'application/json','X-Exam-Safe':'local'})
        try:
            with urlopen(req,timeout=4) as r:return r.status,json.loads(r.read())
        except HTTPError as r:
            with r:return r.code,json.loads(r.read())
    def test_01_vault_scope_encrypted_only(self):
        p=self.get('/api/bootstrap')['active']
        status,val=self.post('vault/init',{'profile_id':p,'salt':'MDEyMzQ1Njc4OUFCQ0RFRg==','verify_iv':'MDEyMzQ1Njc4OUFC','verify_cipher':'c2FtcGxlLXZlcmlmaWVy'})
        self.assertEqual(status,200)
        status,val=self.post('vault/save',{'profile_id':p,'iv':'MDEyMzQ1Njc4OUFC','ciphertext':'ZW5jcnlwdGVkLW9ubHk=','machine_id':None})
        self.assertEqual(status,200);idx=val['id']
        resp=self.post('vault/list',{'profile_id':p})[1]
        self.assertEqual(len(resp['credentials']),1)
        self.assertEqual(resp['credentials'][0]['id'],idx)
        exported=self.get('/api/export')
        self.assertNotIn('vault_credentials',exported['full_snapshot']['tables'])
        self.assertNotIn('vault_meta',exported['full_snapshot']['tables'])
        status,_=self.post('profile/save',{'name':'Lab B','config':{'ip':'192.0.2.20'}})
        # id 2 exists now, cannot use credential id from lab1.
        status,_=self.post('vault/delete',{'profile_id':2,'id':idx})
        self.assertEqual(status,400)
        self.assertEqual(len(self.post('vault/list',{'profile_id':2})[1]['credentials']),0)
        self.assertEqual(self.post('vault/delete',{'profile_id':p,'id':idx})[0],200)
    def test_02_machine_must_belong_to_lab(self):
        p=self.get('/api/bootstrap')['active']
        self.post('profile/save',{'name':'Other','config':{}})
        pid=2
        status,result=self.post('workspace/machine/save',{'profile_id':pid,'alias':'TEST','ip':'192.0.2.1','os':'Linux','status':'recon','domain':''})
        self.assertEqual(status,200)
        self.post('vault/init',{'profile_id':p,'salt':'MDEyMzQ1Njc4OUFCQ0RFRg==','verify_iv':'MDEyMzQ1Njc4OUFC','verify_cipher':'c2FtcGxlLXZlcmlmaWVy'})
        status,_=self.post('vault/save',{'profile_id':p,'machine_id':result['id'],'iv':'MDEyMzQ1Njc4OUFC','ciphertext':'ZW5jcnlwdGVkLW9ubHk='})
        self.assertEqual(status,400)
    def test_03_offline_assets(self):
        for path in ('/assets/search.js','/assets/vault.js','/assets/vault_ui.js','/assets/app.js'):
            with urlopen(self.url+path,timeout=4) as r:self.assertEqual(r.status,200)
        self.assertEqual(self.post('execute',{})[0],400)
if __name__=='__main__':unittest.main()
