"""UI test in Chromium with in-memory mocked API; no file/HTTP browser navigation.
Backend persistence is tested separately in test_phases.py.
"""
import json,re
from pathlib import Path
from playwright.sync_api import sync_playwright
SRC=Path(__file__).resolve().parents[1]
html=(SRC/'index.html').read_text()
html=re.sub(r'<link rel="stylesheet" href="/assets/style.css">','',html)
html=re.sub(r'<script src="/assets/app.js" defer></script>','',html)
catalog=json.loads((SRC/'assets/catalog.json').read_text())
mock="""
const mockData=JSON.parse(MOCK_JSON);
const mockState={profiles:[{id:1,name:'Lab de test',config:{ip:'10.129.95.241',kali:'10.10.16.25',domain:'return.local',dc:'',user:'bob',http:'80',https:'443',lport:'4444',interface:'tun0'}}],active:1,edits:{},notes:[]};
const localMemory=new Map();
Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>localMemory.get(k)||null,setItem:(k,v)=>localMemory.set(k,String(v))}});
window.fetch=async function(path,options){
 let obj=options?.body?JSON.parse(options.body):null;
 if(path==='/assets/catalog.json')return new Response(JSON.stringify(mockData),{status:200,headers:{'Content-Type':'application/json'}});
 if(path==='/api/bootstrap')return new Response(JSON.stringify(mockState),{status:200,headers:{'Content-Type':'application/json'}});
 if(path==='/api/item/save'){mockState.edits[obj.id]={...obj,revision:1};return new Response(JSON.stringify({saved:true}),{status:200});}
 if(path==='/api/notes/save'){mockState.notes.push({profile_id:obj.profile_id,item_id:obj.item_id,text:obj.text});return new Response(JSON.stringify({saved:true}),{status:200});}
 if(path==='/api/item/reset'){delete mockState.edits[obj.id];return new Response(JSON.stringify({reset:true}),{status:200});}
 if(path==='/api/export')return new Response(JSON.stringify(mockState),{status:200});
 return new Response(JSON.stringify({error:'Route not mocked'}),{status:404});
};
""".replace('MOCK_JSON',json.dumps(json.dumps(catalog,ensure_ascii=False)))
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1536,'height':960})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html)
 page.add_style_tag(content=(SRC/'assets/style.css').read_text())
 page.add_script_tag(content=mock)
 page.add_script_tag(content=(SRC/'assets/app.js').read_text())
 page.wait_for_function("document.querySelector('#countAll').textContent.includes('091')")
 page.locator('#phaseToggle').click();assert page.locator('#phaseMenu [data-phase="ad"]').is_visible()
 page.locator('#phaseMenu [data-phase="ad"]').click()
 assert 'Active Directory' in page.locator('#phaseToggle').inner_text()
 page.locator('#topSearch').fill('Kerberoast')
 assert '0 fiche(s)' not in page.locator('#resultCount').inner_text(),page.locator('#resultCount').inner_text()
 page.locator('#phaseToggle').click();page.locator('#phaseMenu [data-phase="pivot"]').click()
 page.locator('#topSearch').fill('Ligolo')
 assert '0 fiche(s)' not in page.locator('#resultCount').inner_text()
 page.locator('#newEntryLibrary').click()
 page.locator('#editTitle').fill('AD + Pivot édition')
 page.locator('#editCategory').fill('Active Directory')
 page.locator('#editCode').fill('echo {{domain}}')
 page.locator('#editPhases [data-phase-check="ad"]').check()
 page.locator('#editForm button[type="submit"]').click()
 page.wait_for_function("document.querySelector('#editorOverlay').hidden")
 page.locator('#topSearch').fill('AD + Pivot édition')
 assert page.locator('#resultList .entry').count()==1
 page.locator('#resultList [data-edit]').first.click()
 assert page.locator('#editPhases [data-phase-check="ad"]').is_checked()
 assert page.locator('#editPhases [data-phase-check="pivot"]').is_checked()
 page.locator('#cancelEditor').click()
 page.locator('#phaseToggle').click();page.locator('#phaseMenu [data-phase="ad"]').click()
 assert page.locator('#resultList .entry').count()==1
 page.locator('#topSearch').fill('Kerberoast')
 page.screenshot(path='/mnt/data/OSCP_Exam_Safe_Phases_Desktop.png',full_page=False)
 page.set_viewport_size({'width':390,'height':844})
 page.screenshot(path='/mnt/data/OSCP_Exam_Safe_Phases_Mobile.png',full_page=True)
 assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'),'Horizontal overflow on mobile'
 assert not errors,errors
 browser.close()
print('PASS Chromium mock API: phases, combined search, multi-edit, instant update, mobile; no HTTP navigation')
