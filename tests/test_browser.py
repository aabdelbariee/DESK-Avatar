import os
from playwright.sync_api import sync_playwright
URL=os.getenv('OSCP_EXAM_SAFE_TEST_URL','http://127.0.0.1:8766')
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROME_PATH') or None)
 page=browser.new_page(viewport={'width':1440,'height':900},accept_downloads=True)
 logs=[];errors=[]
 page.on('console',lambda m:logs.append(m.text) if m.type=='error' else None)
 page.on('pageerror',lambda e:errors.append(str(e)))
 requests=[]
 page.on('request',lambda r:requests.append(r.url))
 page.goto(URL,wait_until='networkidle')
 page.screenshot(path='exam-safe-desktop.png',full_page=True)
 assert page.locator('#countAll').inner_text() == '3 091',page.locator('#countAll').inner_text()
 page.locator('[data-field="ip"]').fill('10.129.95.241')
 assert '10.129.95.241' in page.locator('#quickRows').inner_text()
 page.locator('#saveProfile').click()
 page.wait_for_timeout(200)
 page.reload(wait_until='networkidle')
 assert page.locator('[data-field="ip"]').input_value()=='10.129.95.241'
 # First lab isolation
 page.locator('#newProfile').click();page.locator('#profileName').fill('Sauna');page.locator('#createProfile').click()
 page.wait_for_timeout(200)
 assert page.locator('[data-field="ip"]').input_value()==''
 assert page.locator('#quickRows .warning').count()>0
 page.locator('[data-field="ip"]').fill('10.129.95.180')
 page.locator('#saveProfile').click();page.wait_for_timeout(200)
 assert '10.129.95.180' in page.locator('#quickRows').inner_text()
 page.locator('#profileSelect').select_option(label='Lab vide');page.wait_for_timeout(200)
 assert page.locator('[data-field="ip"]').input_value()=='10.129.95.241'
 # Search, edit and save
 page.locator('#topSearch').fill('SeBackupPrivilege');page.wait_for_timeout(250)
 assert page.locator('#resultCount').inner_text().split()[0]!='0'
 page.locator('[data-edit]').first.click()
 old=page.locator('#editTitle').input_value()
 page.locator('#editTitle').fill('Exam safe editor test')
 page.locator('#editForm button[type="submit"]').click();page.wait_for_timeout(250)
 page.reload(wait_until='networkidle')
 page.locator('#topSearch').fill('Exam safe editor test');page.wait_for_timeout(150)
 assert page.locator('text=Exam safe editor test').count()>0
 # Ensure external network never requested
 assert all(x.startswith(URL) for x in requests),requests
 assert not errors,errors
 assert not logs,logs
 print('PASS browser: live variables, persist, lab isolation, editor, search, no external requests')
 page.set_viewport_size({'width':390,'height':844})
 page.goto(URL,wait_until='networkidle')
 page.screenshot(path='exam-safe-mobile.png',full_page=True)
 assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1')
 print('PASS mobile: no horizontal overflow')
 browser.close()
