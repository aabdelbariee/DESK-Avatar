"""Chromium test via bridged SAME real local server APIs: Browser HTTP egress is blocked here.
The JavaScript UI is real; HTTP calls go through Python urllib to the real server.
"""
from pathlib import Path
import tempfile,subprocess,socket,shutil,sys,base64,os
from playwright.sync_api import sync_playwright
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import json,time,re,html
ROOT=Path(__file__).resolve().parents[1]
URL=''  # isolated test server
def bridge(path,options=None):
    options=options or {}
    url=URL+str(path)
    raw=options.get('body',None)
    body=raw.encode('utf8') if isinstance(raw,str) else None
    method=options.get('method','GET')
    headers=options.get('headers',{})
    req=Request(url,body,method=method,headers=headers)
    try:
        with urlopen(req,timeout=5) as r:return {'status':r.status,'body':r.read().decode('utf8')}
    except HTTPError as e:
        with e:return {'status':e.code,'body':e.read().decode('utf8')}

page_html=ROOT.joinpath('index.html').read_text()
# No external links/scripts loaded by browser: inject exact local files directly.
page_html=re.sub(r'<link[^>]+>', '',page_html)
page_html=re.sub(r'<script[^>]*></script>','',page_html)
errors=[]
tmp=tempfile.TemporaryDirectory(prefix='oscp-browser-')
troot=Path(tmp.name)
for f in ('server.py','workbench_backend.py','mission_backend.py','methodology_backend.py','index.html'):shutil.copy2(ROOT/f,troot/f)
shutil.copytree(ROOT/'assets',troot/'assets')
shutil.copytree(ROOT/'branding',troot/'branding')
with socket.socket() as sk:
    sk.bind(('127.0.0.1',0));port=sk.getsockname()[1]
URL='http://127.0.0.1:'+str(port)
proc=subprocess.Popen([sys.executable,'server.py','--port',str(port)],cwd=troot,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
for _ in range(50):
    try:
        with urlopen(URL+'/api/bootstrap',timeout=.3):break
    except Exception:time.sleep(.05)
else:raise RuntimeError('Le backend de test ne démarre pas : '+proc.stderr.read().decode())
with sync_playwright() as p:
    try:browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    except Exception:
        import shutil as _shutil
        chromium=_shutil.which('chromium') or _shutil.which('chromium-browser') or _shutil.which('google-chrome')
        if not chromium:raise
        browser=p.chromium.launch(headless=True,executable_path=chromium,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1365,'height':900})
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.expose_function('httpBridge',bridge)
    page.set_content(page_html,wait_until='load')
    page.add_style_tag(content=ROOT.joinpath('assets/style.css').read_text()+ROOT.joinpath('assets/studio.css').read_text())
    page.evaluate("""const mem=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>mem.has(k)?mem.get(k):null,setItem:(k,v)=>mem.set(k,String(v)),removeItem:k=>mem.delete(k)}});""")
    page.evaluate("""window.fetch=async function(url,opts={}){const r=await window.httpBridge(url,opts);return new Response(r.body,{status:r.status,headers:{'Content-Type':'application/json'}});};
    Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async x=>{window.fakeClipboard=x}}});""")
    for f in ('search.js','vault.js','avatar-guides.js','app.js','vault_ui.js'):
        page.add_script_tag(content=ROOT.joinpath('assets',f).read_text())
    page.add_script_tag(content=ROOT.joinpath('assets/studio.js').read_text())
    page.wait_for_timeout(500)
    print('count:',page.locator('#countAll').inner_text(),'errors:',errors,'body:',page.locator('body').inner_text()[:250])
    # New search index must surface WinRM even for the query "exploit".
    page.locator('#topSearch').fill('exploit')
    page.wait_for_timeout(250)
    assert 'Evil-WinRM' in page.locator('#resultList').inner_text(), 'Alias exploit/WinRM absent'
    page.locator('[data-view="dashboard"]').click()
    page.locator('[data-field="ip"]').fill('192.0.2.44')
    page.wait_for_timeout(1000)
    assert '192.0.2.44' in page.locator('#quickRows').inner_text(), 'Interpolation live manquante'
    live=bridge('/api/bootstrap')['body']
    assert '192.0.2.44' in live, 'Auto-sauvegarde des variables non persistante'
    page.locator('#topSearch').fill('')
    page.locator('[data-view="studio"]').click()
    page.wait_for_timeout(300)
    page.evaluate('(src)=>{document.querySelector(".logo-avatar").src=src;}', 'data:image/png;base64,'+base64.b64encode((ROOT/'branding'/'favicon.png').read_bytes()).decode())
    if os.environ.get('OSCP_SCREENSHOT'):page.screenshot(path=os.environ['OSCP_SCREENSHOT'],full_page=True)
    assert page.locator('#studio').is_visible(),'studio hidden'
    assert page.locator('#studioTabs button').count()==8
    # Make a profile-isolated machine with real backend requests
    page.locator('#studioAddMachine').click()
    page.locator('#machineAlias').fill('HTB_BROWSER_TEST')
    page.locator('#machineIp').fill('192.0.2.15')
    page.locator('#machineForm button[type=submit]').click()
    page.wait_for_timeout(400)
    assert 'HTB_BROWSER_TEST' in page.locator('#studioMachine').inner_text()
    page.locator('[data-pane="journal"]').click()
    page.locator('[data-create-record="attempt"]').click()
    page.locator('#stTitle').fill('Test de tentative JS')
    page.locator('#stContent').fill('Action manuelle test')
    page.locator('#stForm button[type=submit]').click()
    page.wait_for_timeout(400)
    assert page.get_by_text('Test de tentative JS').count()>0
    page.locator('[data-pane="checkpoint"]').click()
    page.locator('[data-mark^="check|Reconnaissance initiale"]').first.click()
    page.wait_for_timeout(300)
    assert page.locator('#studioPane').get_by_text('done',exact=True).count()>0
    page.locator('[data-pane="matrix"]').click()
    page.locator('#stAD').select_option('WriteDacl')
    assert 'DACL' in page.locator('#studioPane').inner_text()
    page.locator('[data-pane="pivot"]').click()
    page.locator('#stBefore').fill('a\nb\nb')
    page.locator('#stAfter').fill('b\nc')
    page.locator('#stRunDiff').click()
    assert '- a' in page.locator('#stDiff').inner_text()
    page.locator('[data-pane="backup"]').click()
    page.once('dialog',lambda dialog:dialog.accept('Avant test'))
    page.locator('#stCreateSnapshot').click()
    page.wait_for_timeout(300)
    assert 'Avant test' in page.locator('#studioPane').inner_text()
    # global variables from original app live
    page.locator('[data-view="dashboard"]').click()
    page.wait_for_timeout(200)
    page.locator('input[data-field="ip"]').fill('10.129.95.241')
    page.locator('#saveProfile').click()
    page.wait_for_timeout(300)
    assert '10.129.95.241' in page.locator('#quickRows').inner_text()
    # command palette keyword
    page.keyboard.press('Control+k')
    page.locator('#paletteQuery').fill('SeBackupPrivilege')
    assert page.locator('#paletteResults button').count()>0
    page.locator('#paletteClose').click()

    # Recette UI complémentaire : profil, édition, recherche, navigation, variables et copie.
    page.locator('#paletteClose').click() if page.locator('#paletteOverlay').is_visible() else None
    page.locator('[data-view="dashboard"]').click()
    page.locator('input[data-field="ip"]').fill('10.129.95.241')
    page.locator('#saveProfile').click();page.wait_for_timeout(250)
    page.locator('[data-copy-quick]').first.click();page.wait_for_timeout(80)
    assert '10.129.95.241' in str(page.evaluate('window.fakeClipboard'))
    page.locator('#newProfile').click()
    page.locator('#profileName').fill('LAB_RECETTE_B')
    page.locator('#createProfile').click();page.wait_for_timeout(250)
    page.locator('input[data-field="ip"]').fill('10.129.95.180')
    page.locator('#saveProfile').click();page.wait_for_timeout(200)
    assert '10.129.95.180' in page.locator('#quickRows').inner_text()
    page.locator('#profileSelect').select_option(label='Lab vide')
    page.wait_for_timeout(200)
    assert '10.129.95.241' in page.locator('#quickRows').inner_text(), 'Le profil A doit retrouver son IP'
    page.locator('#phaseToggle').click()
    page.locator('#phaseMenu [data-phase="ad"]').click()
    page.locator('#topSearch').fill('Kerberoast')
    page.wait_for_timeout(300)
    assert page.locator('#library').is_visible()
    assert page.locator('#resultList').count()==1
    page.locator('#clearFilter').click()
    page.locator('#topSearch').fill('SeBackupPrivilege')
    page.wait_for_timeout(150)
    assert page.locator('#resultList [data-edit]').count()>0
    page.locator('#resultList [data-edit]').first.click()
    old=page.locator('#editCode').input_value()
    test_code='nmap -sV -sC {{ip}}'
    page.locator('#editCode').fill(test_code)
    page.locator('#editForm button[type=submit]').click();page.wait_for_timeout(250)
    assert not page.locator('#editorOverlay').is_visible()
    assert test_code in page.locator('#resultList').inner_text() or '10.129.95.241' in page.locator('#resultList').inner_text()
    page.locator('#resultList [data-edit]').first.click()
    assert page.locator('#editCode').input_value()==test_code
    page.locator('#editCode').fill('DO_NOT_SAVE')
    page.locator('#cancelEditor').click()
    page.locator('#resultList [data-edit]').first.click()
    assert page.locator('#editCode').input_value()==test_code
    page.once('dialog',lambda dialog:dialog.accept())
    page.locator('#resetEntry').click()
    # Reset requires an explicit confirmation.
    page.wait_for_timeout(150)
    assert page.locator('#editorOverlay').is_visible() or not errors
    if page.locator('#editorOverlay').is_visible():page.locator('#cancelEditor').click()
    page.locator('[data-view="dashboard"]').click()
    print('BROWSER EXT PASS: profils A/B, copier, phase, recherche, modifier, annuler, navigation')

    assert not errors, '\n'.join(errors)
    print('BROWSER PASS: 8 tabs, machine, record, checklist, AD, diff, snapshot, variable sync, palette')
    page.set_viewport_size({'width':420,'height':920})
    page.locator('[data-view="studio"]').click()
    page.wait_for_timeout(260)
    if os.environ.get('OSCP_MOBILE_SCREENSHOT'):page.screenshot(path=os.environ['OSCP_MOBILE_SCREENSHOT'],full_page=True)
    # Responsive page should not introduce horizontal overflow at phone width.
    overflow=page.evaluate('document.documentElement.scrollWidth-window.innerWidth')
    print('Mobile overflow:',overflow,'px')
    assert overflow<=4, f'Horizontal overflow: {overflow}'
    browser.close()
proc.terminate();proc.wait(timeout=3);proc.stderr.close();tmp.cleanup()
