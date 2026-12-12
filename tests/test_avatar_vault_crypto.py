"""Real browser-equivalent cryptography against real local server, no target interactions."""
import unittest, tempfile, socket, subprocess, shutil, time, os, sys
from pathlib import Path
from urllib.request import urlopen
ROOT=Path(__file__).resolve().parents[1]
@unittest.skipUnless(shutil.which('node'),'Node absent; test crypto Node non exécuté')
class CryptoReal(unittest.TestCase):
 def test_encryption_and_profile_scoping(self):
  with tempfile.TemporaryDirectory() as tmp:
   temp=Path(tmp)
   for n in ('server.py','workbench_backend.py','mission_backend.py','methodology_backend.py'):shutil.copy2(ROOT/n,temp/n)
   shutil.copytree(ROOT/'assets',temp/'assets')
   with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
   proc=subprocess.Popen([sys.executable,'server.py','--port',str(port)],cwd=temp,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
   try:
    for i in range(100):
     try:
      with urlopen(f'http://127.0.0.1:{port}/api/bootstrap',timeout=.2):break
     except Exception:time.sleep(.03)
    env={**os.environ,'AVATAR_TEST_URL':f'http://127.0.0.1:{port}'}
    done=subprocess.run(['node',str(ROOT/'tests/test_vault_crypto_node.js')],cwd=ROOT,env=env,capture_output=True,text=True,timeout=18)
    self.assertEqual(done.returncode,0,done.stdout+'\n'+done.stderr)
    print(done.stdout.strip())
   finally:
    proc.terminate()
    try:proc.wait(timeout=3)
    except subprocess.TimeoutExpired:proc.kill();proc.wait()
    if proc.stderr:proc.stderr.close()
if __name__=='__main__':unittest.main()
