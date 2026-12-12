"""Test facultatif Chromium sur Mac/Kali, avec connexion HTTP directe.
Non exécuté dans l'environnement d'audit : Chromium y bloque 127.0.0.1.
Ne lance aucun outil de pentest.
"""
from pathlib import Path
import subprocess,socket,sys,time,urllib.request
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with socket.socket() as s:
 s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
p=subprocess.Popen([sys.executable,'server.py','--port',str(port)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
try:
 for _ in range(50):
  try:urllib.request.urlopen(f'http://127.0.0.1:{port}/api/bootstrap',timeout=.4).close();break
  except Exception:time.sleep(.1)
 else:raise RuntimeError('Serveur non disponible')
 with sync_playwright() as b:
  browser=b.chromium.launch(headless=True)
  page=browser.new_page()
  errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
  page.goto(f'http://127.0.0.1:{port}/',wait_until='domcontentloaded',timeout=15000)
  page.wait_for_timeout(500)
  assert page.locator('#countAll').inner_text().strip()
  assert not errors,errors
  print('PASS : vrai Chromium et serveur local; pas de JS errors.')
  browser.close()
finally:
 p.terminate();p.wait(timeout=3);p.stderr.close()
