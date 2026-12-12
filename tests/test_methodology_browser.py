"""Browser interactions for local checklists/outline, uses real local server via permitted test bridge.
No target network calls, no pentest tool execution.
"""
import json, os, re, shutil, socket, subprocess, sys, tempfile, time, base64
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='avatar-method-ui-') as tmp:
    temp=Path(tmp)
    for f in ('server.py','workbench_backend.py','mission_backend.py','methodology_backend.py','index.html','mission.html'):
        shutil.copy2(ROOT/f,temp/f)
    for dr in ('assets','branding'):shutil.copytree(ROOT/dr,temp/dr)
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    root=f'http://127.0.0.1:{port}'
    proc=subprocess.Popen([sys.executable,'server.py','--port',str(port)],cwd=temp,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        for _ in range(90):
            try:
                with urlopen(root+'/api/bootstrap',timeout=.2):break
            except Exception:time.sleep(.05)
        else:raise RuntimeError('Local server failed to start')
        def bridge(path,opt=None):
            opt=opt or {}
            body=opt.get('body');raw=body.encode() if isinstance(body,str) else None
            req=Request(root+str(path),data=raw,method=opt.get('method','GET'),headers=opt.get('headers') or {})
            try:
                with urlopen(req,timeout=5) as r:return {'status':r.status,'body':r.read().decode()}
            except HTTPError as ex:
                with ex:return {'status':ex.code,'body':ex.read().decode()}
        errors=[]
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True,executable_path=shutil.which('chromium') or None,args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':1460,'height':950})
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.expose_function('httpBridge',bridge)
            html=(ROOT/'index.html').read_text()
            html=re.sub(r'<link[^>]+>', '',html)
            html=re.sub(r'<script[^>]*></script>', '',html)
            page.set_content(html,wait_until='load')
            icon='data:image/png;base64,'+base64.b64encode((ROOT/'branding/neon-monk.png').read_bytes()).decode()
            page.locator('.logo-avatar').evaluate('(el,src)=>{el.src=src}',icon)
            cssfiles=['style.css','studio.css','cyberpunk.css','avatar-dynamic.css','methodology.css','avatar-guides.css']
            page.add_style_tag(content='\n'.join((ROOT/'assets'/f).read_text() for f in cssfiles))
            page.evaluate("""const mem=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>mem.get(k)??null,setItem:(k,v)=>mem.set(k,String(v)),removeItem:k=>mem.delete(k)}});
             window.fetch=async (route,opt={})=>{let r=await window.httpBridge(route,opt);return new Response(r.body,{status:r.status,headers:{'Content-Type':'application/json'}})};
             Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async x=>window.__copy=x}});""")
            for f in ('search.js','vault.js','avatar-guides.js','app.js','vault_ui.js','studio.js','methodology.js'):
                page.add_script_tag(content=(ROOT/'assets'/f).read_text())
            print('INIT_WAIT',flush=True);page.wait_for_function("document.querySelector('#countAll')?.textContent.includes('091')",timeout=10000);print('INIT_OK',flush=True)
            # Regression: credential selection must rerender the dashboard without a ReferenceError.
            page.evaluate("document.dispatchEvent(new CustomEvent('avatar:credential-change'))")
            assert not errors, 'Credential refresh JS failed: '+str(errors)
            assert 'Chemins Kali' in page.locator('#toolPathsContent').text_content()
            assert 'PowerSploit' in page.locator('#toolPathsContent').text_content()
            page.locator('[data-field="ip"]').fill('192.0.2.51')
            page.locator('[data-field="user"]').fill('labuser')
            page.locator('#toolPathsContent details').last.locator('summary').click()
            page.locator('[data-path-copy="1"]').click()
            page.wait_for_function("window.__copy?.includes('192.0.2.51')")
            assert '/home/kali/Desktop/script/windows/enumeration/winPEASx64.exe' in page.evaluate('window.__copy')
            # The path is prepared only; no SSH or SCP process is launched by Avatar.
            print('LIBRARY',flush=True);page.locator('[data-view="library"]').click()
            page.wait_for_function("document.querySelectorAll('.entry').length>0 && document.querySelectorAll('.av-outline-sub').length>0")
            assert page.locator('[data-stage-heading]').count()>=1
            assert page.locator('[data-sub-heading]').count()>=1
            assert page.locator('#methodMachine').is_visible();print('OUTLINE_OK',flush=True)
            # Mixed PrivEsc category is split into explicit Windows/Linux partitions.
            page.locator('#categoryFilter').select_option('Privilege Escalation')
            page.locator('#platformFilter').select_option('Windows')
            assert '42 fiche(s)' in page.locator('#resultCount').inner_text()
            page.locator('#platformFilter').select_option('Linux')
            assert '34 fiche(s)' in page.locator('#resultCount').inner_text()
            page.locator('#clearFilter').click()
            page.wait_for_function("document.querySelectorAll('.entry').length>0")

            # One checklist's status is persisted, and a next-step hint is present.
            cid=page.locator('[data-method-card]').first.get_attribute('data-method-card')
            page.locator(f'[data-method-toggle="{cid}"]').click()
            step=page.locator(f'[data-method-check="{cid}"]').first
            assert step.is_visible()
            first=step.get_attribute('data-step')
            print('CHECK_START',flush=True);step.select_option('done');print('CHECK_DONE',flush=True)
            page.wait_for_timeout(190)
            state=bridge('/api/method/state')['body']
            assert any(r['item_id']==cid and r['step_id']==first and r['status']=='done' for r in json.loads(state)['statuses'])
            assert page.locator('[data-method-next]').first.inner_text().startswith('Prochaine')
            if os.environ.get('AVATAR_METHOD_SCREENSHOT'):
                page.screenshot(path=os.environ['AVATAR_METHOD_SCREENSHOT'],full_page=False)
            # Outline uses an anchor within the same library without page navigation.
            print('OUTLINE_CLICK',flush=True);page.locator('[data-outline-sub]').last.click(timeout=5000);print('OUTLINE_CLICKED',flush=True)
            page.wait_for_timeout(200)
            assert page.locator('#library').is_visible()
            assert page.locator('[data-sub-heading]').count()>=1
            # Method stage can be overridden by the existing editor and stored on disk.
            print('EDIT_START',flush=True);edit_id=page.locator('#library [data-edit]').first.get_attribute('data-edit');page.locator('#library [data-edit]').first.click(timeout=5000)
            assert page.locator('#editStage').is_visible()
            page.locator('#editStage').select_option('report')
            page.locator('#editPrereq').fill('Test préalable documenté uniquement pour ce lab')
            page.locator('#editForm button[type="submit"]').click()
            page.wait_for_timeout(250)
            assert json.loads(bridge('/api/method/state')['body'])['stages'].get(edit_id)=='report'
            assert json.loads(bridge('/api/method/state')['body'])['contexts'][edit_id]['prereq']=='Test préalable documenté uniquement pour ce lab'
            # Lab B cannot read the checklist statuses from Lab A.
            page.locator('[data-view="dashboard"]').click();print('PROFILE_START',flush=True);page.locator('#newProfile').click(timeout=5000)
            page.locator('#profileName').fill('LAB-B-ISOLATION')
            page.locator('#createProfile').click()
            page.wait_for_timeout(250)
            assert json.loads(bridge('/api/method/state')['body'])['statuses']==[]
            page.locator('[data-view="library"]').click()
            assert page.locator('[data-method-card]').count()>0
            # No overflow at smaller viewport; Outline collapsible.
            page.set_viewport_size({'width':420,'height':850})
            page.wait_for_timeout(200)
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 2'), 'Horizontal overflow'
            page.locator('#outlineToggle').click()
            assert 'hidden' in page.locator('#methodOutline').get_attribute('class') or page.locator('#methodOutline').get_attribute('class').find('collapsed')!=-1
            assert not errors,errors
            browser.close()
        print('METHOD UI PASS: checklist SQLite, next suggestion, Outline subsections, stage override, profiles, mobile')
    finally:
        proc.terminate()
        try:proc.wait(timeout=3)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()
        if proc.stderr:proc.stderr.close()
