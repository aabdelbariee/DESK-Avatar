import unittest, tempfile, sys, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import sqlite3, methodology_backend as meth, server
class GuideTests(unittest.TestCase):
    def setUp(self):
        self.ctx=tempfile.TemporaryDirectory()
        self.old=(server.DATA, server.DB)
        server.DATA=Path(self.ctx.name)/'storage'
        server.DB=server.DATA/'exam_safe.sqlite3'
        self.con=server.connect()
    def tearDown(self):
        self.con.close();server.DATA,server.DB=self.old;self.ctx.cleanup()
    def test_guide_persistence_and_full_backup(self):
        fields={'item_id':'d07:pre6','when':'Après observation','prereq':'Droits connus','interpret':'Consigner le retour','next':'Examiner les ACL','alternatives':'Vérification native','goal':'Lire le contexte'}
        meth.act(self.con,'/api/method/guide',fields);self.con.commit()
        self.assertEqual(meth.state(self.con)['contexts']['d07:pre6']['when'],'Après observation')
        from workbench_backend import snapshot_data,load_snapshot
        snap=snapshot_data(self.con)
        self.assertIn('technique_guides',snap['tables'])
        meth.act(self.con,'/api/method/guide',{'item_id':'d07:pre6'})
        self.assertNotIn('d07:pre6',meth.state(self.con)['contexts'])
        load_snapshot(self.con,snap)
        self.assertEqual(meth.state(self.con)['contexts']['d07:pre6']['prereq'],'Droits connus')
    def test_profile_toolroot_validation(self):
        cfg=server.validate_config({'toolroot':'/home/kali/Desktop/script'})
        self.assertEqual(cfg['toolroot'],'/home/kali/Desktop/script')
        with self.assertRaises(ValueError):server.validate_config({'toolroot':'../unsafe folder;command'})
    def test_reject_invalid_context(self):
        with self.assertRaises(ValueError):meth.act(self.con,'/api/method/guide',{'item_id':'d07:pre1','when':'X'*2501})
        with self.assertRaises(ValueError):meth.act(self.con,'/api/method/guide',{'item_id':'bad/path','when':'hi'})
if __name__=='__main__':unittest.main()
