"""DESK Avatra v2: real HTTP/SQLite smoke test, no pentest commands executed."""
import json, socket, subprocess, sys, tempfile, shutil, time, unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT=Path(__file__).resolve().parents[1]

class FinalHTTPTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='desk-avatra-e2e-')
        self.root=Path(self.tmp.name)
        for f in ('server.py','mission_backend.py','workbench_backend.py','methodology_backend.py'):
            shutil.copy2(ROOT/f,self.root/f)
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0)); self.port=sock.getsockname()[1]
        self.base=f'http://127.0.0.1:{self.port}'
        self.start()
    def start(self):
        self.proc=subprocess.Popen([sys.executable,'server.py','--port',str(self.port)],cwd=self.root,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        for _ in range(65):
            try:
                self.call('bootstrap');return
            except Exception: time.sleep(.05)
        raise RuntimeError('Server not ready')
    def stop(self):
        self.proc.terminate()
        try:self.proc.wait(timeout=4)
        except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait()
        self.proc.stderr.close()
    def tearDown(self):
        self.stop();self.tmp.cleanup()
    def call(self,route,body=None):
        hdr={'Content-Type':'application/json','X-Exam-Safe':'local'} if body is not None else {}
        req=Request(self.base+'/api/'+route,headers=hdr,data=json.dumps(body).encode() if body is not None else None,method='POST' if body is not None else 'GET')
        with urlopen(req,timeout=4) as r:return json.loads(r.read())
    def test_profile_item_observation_restart_report_and_restore(self):
        orig=self.call('bootstrap')
        pid=self.call('profile/save',{'name':'HTB Return recette','config':{'ip':'10.129.95.241','domain':'return.local','kali':'10.10.16.25'}})['id']
        self.call('profile/activate',{'id':pid})
        self.call('item/save',{'id':'local:avatra-test','title':'Commande de contrôle','category':'OSCP','subcategory':'Test','code':'nmap -sV -sC {{ip}}','description':'Manuelle','phases':['recon']})
        self.call('notes/save',{'profile_id':pid,'item_id':'local:avatra-test','text':'Note de test'})
        mid=self.call('mission/save',{'kind':'machines','alias':'Return','ip':'10.129.95.241','status':'recon'})['id']
        self.call('mission/save',{'entity':'observations','machine_id':str(mid),'kind':'Nmap','title':'Observation de test','detail':'Résultat fourni par utilisateur'})
        self.call('mission/save',{'kind':'attempts','machine_id':str(mid),'technique':'Vérification documentaire','status':'done','duration':'3','notes':'Test local'})
        snap=self.call('mission/snapshot/create',{})['created']
        exported=self.call('export');self.assertEqual(exported['schema'],'OSCP_EXAM_SAFE_V1')
        self.assertIn('full_snapshot',exported)
        # Full process termination + restart (not just refreshing a browser)
        self.stop();self.start()
        bootstrap=self.call('bootstrap')
        self.assertEqual(bootstrap['active'],pid)
        self.assertEqual(bootstrap['edits']['local:avatra-test']['code'],'nmap -sV -sC {{ip}}')
        self.assertEqual(bootstrap['profiles'][-1]['config']['domain'],'return.local')
        self.assertTrue(any(n['text']=='Note de test' for n in bootstrap['notes']))
        mission=self.call('mission/state');self.assertTrue(any(o['title']=='Observation de test' for o in mission['observations']))
        md=Request(self.base+'/api/mission/report')
        with urlopen(md,timeout=4) as r:report=r.read().decode()
        self.assertIn('Observation de test',report)
        self.assertTrue(any(x['name']==snap for x in self.call('mission/snapshots')['snapshots']))
        # Check modified state rolls back from backup (preserve SQLite contents)
        self.call('mission/delete',{'kind':'observations','id':mission['observations'][0]['id']})
        self.assertFalse(self.call('mission/state')['observations'])
        self.call('mission/snapshot/restore',{'name':snap})
        self.assertTrue(self.call('mission/state')['observations'])
        # Other lab does not inherit test lab data
        self.call('profile/activate',{'id':orig['active']})
        self.assertFalse(self.call('mission/state')['observations'])
    def test_no_execute_or_private_files_accessible(self):
        for route in ('/api/tools/check','/api/execute','/.local_data/exam_safe.sqlite3','/server.py'):
            try:
                urlopen(self.base+route,timeout=4)
                self.fail('Unexpected accessible route '+route)
            except HTTPError as e:
                try: self.assertIn(e.code,(400,403,404))
                finally: e.close()

if __name__=='__main__':unittest.main()
