"""Offline UI smoke tests using the real JS and a bridged real local backend.
Presentation-only regression test; does not execute pentest commands.
"""
import base64, json, os, re, shutil, socket, subprocess, sys, tempfile, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
(ROOT/'rapports').mkdir(exist_ok=True)
errors=[]
with tempfile.TemporaryDirectory(prefix='oscp-theme-') as tmp:
    temp=Path(tmp)
    for fn in ('server.py','workbench_backend.py','mission_backend.py','methodology_backend.py','index.html','mission.html'):
        shutil.copy2(ROOT/fn,temp/fn)
    for dr in ('assets','branding'):
        shutil.copytree(ROOT/dr,temp/dr)
    with socket.socket() as s:
        s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    url='http://127.0.0.1:'+str(port)
    proc=subprocess.Popen([sys.executable,'server.py','--port',str(port)],cwd=temp,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for _ in range(70):
            try:
                with urlopen(url+'/api/bootstrap',timeout=.2):break
            except Exception:time.sleep(.05)
        else:raise AssertionError('Backend did not start')
        # Verify the newly whitelisted local stylesheet and branding assets are reachable.
        for path in ('/assets/cyberpunk.css','/branding/neon-monk.png','/branding/neon-monk-favicon.png'):
            with urlopen(url+path,timeout=2) as r:assert r.status==200 and r.read()
        def bridge(path,options=None):
            opt=options or {}
            raw=opt.get('body');body=raw.encode() if isinstance(raw,str) else None
            req=Request(url+str(path),data=body,method=opt.get('method','GET'),headers=opt.get('headers') or {})
            try:
                with urlopen(req,timeout=5) as resp:
                    return {'status':resp.status,'body':resp.read().decode()}
            except HTTPError as e:
                with e:return {'status':e.code,'body':e.read().decode()}
        def new_page(browser,name,width=1440,height=900):
            page=browser.new_page(viewport={'width':width,'height':height})
            page.on('pageerror',lambda e:errors.append(f'{name}: {e}'))
            page.expose_function('httpBridge',bridge)
            html=(ROOT/name).read_text(encoding='utf8')
            html=re.sub(r'<link[^>]+>', '',html)
            html=re.sub(r'<script[^>]*></script>', '',html)
            page.set_content(html,wait_until='load')
            icon='data:image/png;base64,'+base64.b64encode((ROOT/'branding/neon-monk.png').read_bytes()).decode()
            page.locator('.logo-avatar,.mission-avatar').evaluate_all('(els,src)=>els.forEach(el=>el.src=src)',icon)
            jsfiles=['search.js','vault.js','avatar-guides.js','app.js','vault_ui.js','studio.js','methodology.js'] if name=='index.html' else ['search.js','mission.js']
            cssfiles=['style.css','studio.css','cyberpunk.css','avatar-dynamic.css','methodology.css','avatar-guides.css'] if name=='index.html' else ['mission.css','cyberpunk.css']
            page.add_style_tag(content='\n'.join((ROOT/'assets'/f).read_text() for f in cssfiles))
            page.evaluate("const mem=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>mem.get(k)??null,setItem:(k,v)=>mem.set(k,String(v)),removeItem:k=>mem.delete(k)}});")
            page.evaluate('''window.fetch=async (route,opt={})=>{let r=await window.httpBridge(route,opt);return new Response(r.body,{status:r.status,headers:{'Content-Type':'application/json'}})};
            Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async x=>{window.__copy=x}}});''')
            for f in jsfiles:page.add_script_tag(content=(ROOT/'assets'/f).read_text())
            page.wait_for_timeout(500)
            return page
        with sync_playwright() as play:
            browser=play.chromium.launch(headless=True,executable_path=shutil.which('chromium') or None,args=['--no-sandbox'])
            page=new_page(browser,'index.html')
            assert page.locator('.sidebar').is_visible()
            assert page.locator('.logo-avatar').get_attribute('src').startswith('data:image')
            assert page.locator('#countAll').inner_text().strip()
            assert page.evaluate("getComputedStyle(document.querySelector('.panel')).borderTopColor")!='rgb(35, 98, 139)'
            page.screenshot(path=os.environ.get('OSCP_CYBER_DESKTOP',str(ROOT/'rapports/capture_desktop.png')),full_page=True)
            # Phase and advanced search functional.
            page.locator('#phaseToggle').click()
            assert page.locator('#phaseMenu').is_visible()
            page.locator('#phaseToggle').click()
            page.locator('[data-view="library"]').click()
            page.locator('#topSearch').fill('SeBackupPrivilege')
            page.wait_for_timeout(260)
            assert page.locator('.entry').count()>0
            page.locator('#topSearch').fill('')
            page.locator('[data-view="studio"]').click()
            page.wait_for_timeout(150)
            assert page.locator('#studioTabs button').count()==8
            page.screenshot(path=str(ROOT/'rapports/capture_atelier.png'),full_page=True)
            # Modal and cancel is still wired.
            page.locator('#newEntryBtn').click()
            assert page.locator('#editorOverlay').is_visible()
            page.locator('#cancelEditor').click()
            assert not page.locator('#editorOverlay').is_visible()
            # 420px mobile: no horizontal overflow.
            page.set_viewport_size({'width':420,'height':900})
            page.wait_for_timeout(120)
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 2'), 'Mobile overflow'
            page.screenshot(path=str(ROOT/'rapports/capture_mobile.png'),full_page=True)
            # Mission page JS and layout.
            m=new_page(browser,'mission.html')
            assert m.locator('.mission-avatar').is_visible()
            assert m.locator('.navlink').count()>=14
            assert m.locator('#content').inner_text().strip()
            # Regression: user-defined observation type no longer collides with table discriminator.
            m.locator('[data-view="machines"]').click()
            m.wait_for_timeout(150)
            m.locator('[data-add="machines"]').click()
            m.locator('input[name="alias"]').fill('AVATRA_UI_TEST')
            m.locator('input[name="ip"]').fill('192.0.2.40')
            m.locator('#dataForm button[type="submit"]').click()
            m.wait_for_timeout(1000)
            m.locator('#content').get_by_text('AVATRA_UI_TEST',exact=False).first.wait_for(state='visible',timeout=5000)
            assert 'AVATRA_UI_TEST' in m.locator('#content').inner_text()
            m.locator('[data-add="observations"]').click()
            m.locator('select[name="kind"]').select_option('Nmap')
            m.locator('input[name="title"]').fill('Observation UI corrigée')
            m.locator('textarea[name="detail"]').fill('Note de lab simulée, sans scan')
            m.locator('#dataForm button[type="submit"]').click()
            m.get_by_text('Observation UI corrigée',exact=False).first.wait_for(state='visible',timeout=12000)
            assert 'Observation UI corrigée' in m.locator('#content').inner_text(), 'Observation creation failed'
            saved=json.loads(bridge('/api/mission/state')['body'])['observations']
            assert saved and saved[0]['kind']=='Nmap', 'Observation type was not persisted'
            m.screenshot(path=str(ROOT/'rapports/capture_mission.png'),full_page=True)
            # Validate all new assets have no external network dependency.
            for file in ('index.html','mission.html','assets/cyberpunk.css'):
                s=(ROOT/file).read_text()
                assert not re.search(r'https?://',s), 'External URL in '+file
            assert not errors,errors
            browser.close()
            print('PASS cyberpunk UI: backend assets, sidebar, phase menu, search, studio, modal/cancel, mobile width, mission.')
    finally:
        proc.terminate()
        try:proc.wait(timeout=3)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()
        if proc.stderr:proc.stderr.close()
