"""Real Chromium UI regression, local server only. No external requests."""
from playwright.sync_api import sync_playwright
import tempfile,socket,subprocess,sys,os,time,urllib.request,shutil
from pathlib import Path
SRC=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
 root=Path(t)
 shutil.copy(SRC/'server.py',root/'server.py');shutil.copy(SRC/'index.html',root/'index.html');shutil.copytree(SRC/'assets',root/'assets');(root/'guides').mkdir()
 with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
 url=f'http://127.0.0.1:{port}'
 proc=subprocess.Popen([sys.executable,'server.py','--port',str(port)],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 try:
  for _ in range(150):
   try:urllib.request.urlopen(url+'/api/bootstrap',timeout=.2).close();break
   except Exception:time.sleep(.03)
  else:raise RuntimeError('Server not ready')
  with sync_playwright() as p:
   browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
   page=browser.new_page(viewport={'width':1500,'height':950},accept_downloads=True)
   requests=[];errors=[]
   page.on('request',lambda r:requests.append(r.url))
   page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(url,wait_until='networkidle')
   assert page.locator('#countAll').inner_text()=='3 091'
   page.locator('#phaseToggle').click()
   assert page.locator('#phaseMenu [data-phase="ad"]').is_visible()
   page.locator('#phaseMenu [data-phase="ad"]').click()
   assert 'Active Directory' in page.locator('#phaseToggle').inner_text()
   assert page.locator('#library').is_visible()
   page.locator('#topSearch').fill('Kerberoast')
   assert '0 fiche(s)' not in page.locator('#resultCount').inner_text(),page.locator('#resultCount').inner_text()
   assert page.locator('#resultList .entry').count()>0
   # Categories and phase are AND, changing phase keeps search.
   page.locator('#phaseToggle').click()
   page.locator('#phaseMenu [data-phase="pivot"]').click()
   assert '0 fiche(s)' in page.locator('#resultCount').inner_text()
   page.locator('#topSearch').fill('Ligolo')
   assert page.locator('#resultList .entry').count()>0
   # Create and save custom multiphase card and check DB persistence after reload.
   page.locator('#newEntryLibrary').click()
   page.locator('#editTitle').fill('Pivoting et AD — test')
   page.locator('#editCategory').fill('Active Directory')
   page.locator('#editCode').fill('echo {{domain}}')
   page.locator('#editPhases [data-phase-check="ad"]').check()
   page.locator('#editPhases [data-phase-check="pivot"]').check()
   page.locator('#editForm button[type="submit"]').click()
   page.wait_for_timeout(300)
   page.locator('#topSearch').fill('Pivoting et AD — test')
   assert page.locator('#resultList .entry').count()==1
   page.reload(wait_until='networkidle')
   assert 'pivoting' in page.locator('#phaseToggle').inner_text().lower()
   # Search resets on reload; phase persists. Newly saved card matches pivot.
   page.locator('#topSearch').fill('Pivoting et AD — test')
   assert page.locator('#resultList .entry').count()==1
   page.locator('#resultList [data-edit]').first.click()
   assert page.locator('#editPhases [data-phase-check="pivot"]').is_checked()
   assert page.locator('#editPhases [data-phase-check="ad"]').is_checked()
   page.locator('#cancelEditor').click()
   # All phases resets filter even if search is still on.
   page.locator('#phaseToggle').click();page.locator('#phaseMenu [data-phase=""]').click()
   assert 'Toutes les phases' in page.locator('#phaseToggle').inner_text()
   page.locator('#topSearch').fill('')
   page.locator('#phaseToggle').click();page.locator('#phaseMenu [data-phase="ad"]').click()
   page.screenshot(path='/mnt/data/OSCP_Exam_Safe_Phases_Desktop.png',full_page=False)
   assert all(u.startswith(url) for u in requests),[u for u in requests if not u.startswith(url)]
   assert not errors,errors
   page.set_viewport_size({'width':390,'height':844});page.reload(wait_until='networkidle')
   page.screenshot(path='/mnt/data/OSCP_Exam_Safe_Phases_Mobile.png',full_page=True)
   assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'),'mobile overflow'
   browser.close()
  print('PASS Chromium: phases, combined search, multiphase edit, persisted after reload, reset, offline, mobile')
 finally:
  proc.terminate();proc.wait(timeout=5);proc.stderr.close()
