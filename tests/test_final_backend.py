import sys,unittest,tempfile,sqlite3,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from workbench_backend import init_db,process,workspace,snapshot_data,export_report

class Workbench(unittest.TestCase):
    def setUp(self):
        self.c=sqlite3.connect(':memory:');self.c.row_factory=sqlite3.Row
        self.c.executescript('''CREATE TABLE profiles(id INTEGER PRIMARY KEY,name TEXT,config TEXT);CREATE TABLE settings(key TEXT,value TEXT);CREATE TABLE edits(id TEXT,title TEXT,category TEXT,subcategory TEXT,code TEXT,description TEXT,revision INTEGER,updated_at TEXT,phases TEXT);CREATE TABLE notes(profile_id INTEGER,item_id TEXT,text TEXT,updated_at TEXT);CREATE TABLE history(id INTEGER PRIMARY KEY,item_id TEXT,old TEXT,new TEXT,updated_at TEXT);''')
        init_db(self.c)
        self.c.executemany('INSERT INTO profiles(id,name,config) VALUES (?,?,?)',[(1,'Sauna','{}'),(2,'Return','{}')])
        self.c.execute('INSERT INTO settings VALUES (?,?)',('active','1'));self.c.commit()
    def tearDown(self):self.c.close()
    def call(self,method,**args):
        o=process(self.c,'/api/workspace/'+method,args);self.c.commit();return o
    def test_profile_isolation(self):
        a=self.call('machine/save',profile_id=1,alias='sauna',ip='10.129.95.180')
        b=self.call('machine/save',profile_id=2,alias='return',ip='10.129.95.241')
        self.assertEqual(len(workspace(self.c,1)['machines']),1)
        self.assertEqual(workspace(self.c,1)['machines'][0]['ip'],'10.129.95.180')
        self.assertEqual(workspace(self.c,2)['machines'][0]['ip'],'10.129.95.241')
        with self.assertRaises(ValueError):self.call('record/save',profile_id=1,machine_id=b['id'],kind='note',title='bad',content='bad')
    def test_record_revision_restore(self):
        rid=self.call('record/save',profile_id=1,kind='attempt',title='LDAP',content='test',status='failed')['id']
        self.call('record/save',profile_id=1,id=rid,revision=1,kind='attempt',title='LDAP',content='new text',status='done')
        with self.assertRaisesRegex(ValueError,'Conflit'):self.call('record/save',profile_id=1,id=rid,revision=1,kind='attempt',title='LDAP',content='stale')
        self.call('record/restore',profile_id=1,id=rid)
        self.assertEqual(workspace(self.c,1)['records'][0]['content'],'test')
        self.call('record/delete',profile_id=1,id=rid)
        self.call('record/restore',profile_id=1,id=rid)
        self.assertEqual(workspace(self.c,1)['records'][0]['title'],'LDAP')
    def test_snapshot_restoration(self):
        m=self.call('machine/save',profile_id=1,alias='a',ip='10.1.1.2')['id']
        snap=self.call('snapshot/create',label='before')['id']
        self.call('machine/save',profile_id=1,id=m,alias='different',ip='10.1.1.3')
        self.call('snapshot/restore',id=snap)
        self.assertEqual(workspace(self.c,1)['machines'][0]['ip'],'10.1.1.2')
        self.assertEqual(workspace(self.c,2)['machines'],[])
        self.assertGreaterEqual(len(workspace(self.c,1)['snapshots']),2)
    def test_workflow_and_report(self):
        m=self.call('machine/save',profile_id=1,alias='dc',ip='192.0.2.5')['id']
        self.call('record/save',profile_id=1,machine_id=m,kind='proof',title='IP visible',content='checked',status='done')
        txt=export_report(self.c,1)
        self.assertIn('192.0.2.5',txt);self.assertIn('IP visible',txt)
        self.assertNotIn('10.129.95.241',txt)
    def test_guardrails(self):
        with self.assertRaises(ValueError):self.call('record/save',profile_id=1,kind='exploit',title='Nope')
        with self.assertRaises(ValueError):self.call('pref/save',profile_id=1,key='auto_shell',value='on')
        with self.assertRaises(ValueError):self.call('machine/save',profile_id=1,alias='x',ip='8.8.8.8;evil')
        with self.assertRaises(ValueError):self.call('snapshot/restore',id=1000)

if __name__=='__main__':unittest.main()
