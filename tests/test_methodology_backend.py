"""Regression tests for manual per-technique checklists; no offensive command execution."""
import sys,tempfile,unittest,json,sqlite3
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import methodology_backend as m
from workbench_backend import init_db,snapshot_data,load_snapshot
from mission_backend import initialize as mission_init

class MethodologyTests(unittest.TestCase):
    def setUp(self):
        self.c=sqlite3.connect(':memory:');self.c.row_factory=sqlite3.Row
        self.c.executescript('CREATE TABLE profiles(id INTEGER PRIMARY KEY,name TEXT,config TEXT);CREATE TABLE settings(key TEXT,value TEXT);CREATE TABLE edits(id TEXT,title TEXT,category TEXT,subcategory TEXT,code TEXT,description TEXT,revision INTEGER,updated_at TEXT,phases TEXT);CREATE TABLE notes(profile_id INTEGER,item_id TEXT,text TEXT,updated_at TEXT);CREATE TABLE history(id INTEGER PRIMARY KEY,item_id TEXT,old TEXT,new TEXT,updated_at TEXT);')
        self.c.executemany('INSERT INTO profiles VALUES(?,?,?)',[(1,'Lab A','{}'),(2,'Lab B','{}')])
        self.c.execute('INSERT INTO settings VALUES (?,?)',('active','1'))
        mission_init(self.c);init_db(self.c);m.initialize(self.c);self.c.commit()
    def tearDown(self):self.c.close()
    def call(self,path,**kwargs):
        r=m.act(self.c,'/api/method/'+path,kwargs);self.c.commit();return r
    def test_01_profile_and_machine_isolation(self):
        a=self.c.execute("INSERT INTO mission_machines(profile_id,updated_at,alias) VALUES (1,'now','A')").lastrowid
        b=self.c.execute("INSERT INTO mission_machines(profile_id,updated_at,alias) VALUES (2,'now','B')").lastrowid
        self.call('check',item_id='d01:pre1',step_id='scope',machine_key='mission:'+str(a),status='done')
        with self.assertRaisesRegex(ValueError,'Machine hors'):self.call('check',item_id='d01:pre2',step_id='scope',machine_key='mission:'+str(b),status='done')
        self.c.execute("UPDATE settings SET value='2' WHERE key='active'")
        self.assertEqual(m.state(self.c)['statuses'],[])
        self.c.execute("UPDATE settings SET value='1' WHERE key='active'")
        self.assertEqual(m.state(self.c)['statuses'][0]['status'],'done')
    def test_02_profile_level_and_non_applicable(self):
        self.call('check',item_id='d01:pre1',step_id='scope',machine_key='',status='na')
        self.call('check',item_id='d01:pre1',step_id='observe',machine_key='',status='done')
        d=m.state(self.c)
        self.assertEqual({r['status'] for r in d['statuses']},{'done','na'})
        self.call('reset',item_id='d01:pre1',machine_key='')
        self.assertEqual(m.state(self.c)['statuses'],[])
    def test_03_validations(self):
        for key,value in [('status','unknown'),('step_id','invalid space'),('machine_key','not:1')]:
            payload={'item_id':'d01:pre1','step_id':'scope','machine_key':'','status':'done'};payload[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):m.act(self.c,'/api/method/check',payload)
    def test_04_override_and_full_snapshot(self):
        self.call('stage',item_id='d01:pre1',stage_id='network')
        self.call('check',item_id='d01:pre1',step_id='scope',machine_key='',status='done')
        snap=snapshot_data(self.c)
        self.assertIn('technique_checklists',snap['tables'])
        self.assertIn('technique_stage_overrides',snap['tables'])
        self.call('reset',item_id='d01:pre1',machine_key='')
        load_snapshot(self.c,snap)
        d=m.state(self.c)
        self.assertEqual(d['stages']['d01:pre1'],'network')
        self.assertEqual(d['statuses'][0]['status'],'done')
    def test_05_stage_clear_and_validation(self):
        self.call('stage',item_id='d01:pre1',stage_id='report')
        self.call('stage',item_id='d01:pre1',stage_id='')
        self.assertNotIn('d01:pre1',m.state(self.c)['stages'])
        with self.assertRaises(ValueError):self.call('stage',item_id='d01:pre1',stage_id='auto-exploit')

if __name__=='__main__':unittest.main()
