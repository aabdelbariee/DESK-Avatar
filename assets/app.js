'use strict';
// Exam Safe only: local requests to the same-origin Python server. Never executes shell commands.
const $=s=>document.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let source=[],docs=[],state={profiles:[],edits:{},notes:[],active:1},view='dashboard',search='',cat='',guideFilter='',visible=30,activeTab='Reconnaissance',editing=null;
let platformFilter='',stepFilter='',focusSub='';
let profileSaveTimer=null;
let hideExactDuplicates=localStorage.getItem('exam-safe-hide-duplicates')==='1';
let favoriteIds=new Set(JSON.parse(localStorage.getItem('exam-safe-favorites')||'[]'));
const PHASES=[
 ['recon','Reconnaissance'],['enum','Énumération'],['initial','Exploitation initiale'],
 ['linux-privesc','Élévation de privilèges Linux'],['windows-privesc','Élévation de privilèges Windows'],
 ['ad','Active Directory'],['pivot','Mouvement latéral et pivoting'],
 ['post','Post-exploitation'],['report','Rapport et documentation']
];
const phaseLabel=id=>PHASES.find(v=>v[0]===id)?.[1]||id;
const restoredPhase=localStorage.getItem('exam-safe-active-phase')||'';
let phase=PHASES.some(x=>x[0]===restoredPhase)?restoredPhase:'';
let phaseOpen=false;
function phaseOf(e){return Array.isArray(e.phases)?e.phases:[];}
function phaseMatch(e){return !phase||phaseOf(e).includes(phase);}
function choosePhase(id){
 if(id&&!PHASES.some(p=>p[0]===id))return;
 phase=id;focusSub='';localStorage.setItem('exam-safe-active-phase',id);phaseOpen=false;visible=30;view='library';render();
}

const FIELDS=[['ip','IP cible / TARGET'],['kali','IP attaquant / KALI'],['domain','Domaine AD'],['dc','DC / Contrôleur'],['user','Utilisateur'],['interface','Interface VPN'],['http','Port HTTP'],['https','Port HTTPS'],['lport','Port reverse'],['toolroot','Racine outils Kali (chemin absolu)']];
const aliases={target:'ip',ip_cible:'ip',ip_kali:'kali',lhost:'kali',rhost:'ip',rhosts:'ip',username:'user',ntlmhash:'hash',ntlm:'hash'};
const keys=new Set([...FIELDS.map(x=>x[0]),'password','hash','toolroot']);
function shellSafeValue(value, prefix){
  // Context-aware shell escaping for substituted data; user remains responsible for shell type.
  let quote='',escaped=false;
  for(const ch of prefix){if(escaped){escaped=false;continue;}if(ch==='\\'&&quote!=="'"){escaped=true;continue;}
    if(ch==="'"&&quote!=='"')quote=quote==="'"?'':"'";
    else if(ch==='"'&&quote!=="'")quote=quote==='"'?'':'"';}
  if(quote==="'")return String(value).replaceAll("'",String.raw`'\''`);
  if(quote==='"')return String(value).replace(/[\\"$`]/g,'\\$&');
  return /^[a-zA-Z0-9_./:@%-]+$/.test(String(value))?String(value):"'"+String(value).replaceAll("'",String.raw`'\''`)+"'";
}
const varRe=/\{\{\s*([a-z_][\w]*)(?:\|\w+)?\s*\}\}|\$\{([a-z_][\w]*)\}|\$([a-z_][\w]*)\b|\b(IP_CIBLE|IP_KALI|TARGET)\b/gi;
function profile(){return state.profiles.find(x=>x.id===state.active)||state.profiles[0];}
function interp(template,opts={}){
 const cfg=profile()?.config||{},cred=(typeof AvatarVault!=='undefined'?AvatarVault.activeCredential():null),missing=new Set(),used=new Set();
 const secretKey=cred?.type==='ntlm'?'hash':'password';
 const original=String(template||'');
 const result=original.replace(varRe,(orig,a,b,c,d,offset)=>{
  const raw=(a||b||c||d).toLowerCase(),k=aliases[raw]||raw;
  if(!keys.has(k))return orig;
  used.add(k);
  let value;
  if(k==='password'||k==='hash'){
    if(!cred||secretKey!==k){missing.add(k+' : identifiant chiffré requis ('+(cred?'type incompatible':'coffre verrouillé')+')');return orig;}
    value=cred.secret;
  }else if(k==='ip'&&cred?.host)value=cred.host;
  else if(k==='user'&&cred?.user)value=cred.user;
  else if(k==='domain'&&cred?.domain)value=cred.domain;
  else value=cfg[k];
  if(value===undefined||value===null||value===''){missing.add(k);return orig;}
  if((k==='password'||k==='hash')&&!opts.reveal)return '[SECRET MASQUÉ]';
  return shellSafeValue(value,original.slice(0,offset));
 });
 const fixed=/^\s*(?:export\s+)?(ip|target|rhost|rhosts|kali|lhost|domain|dc|user)\s*=\s*(['"])([^'"\r\n]*)\2/gim;
 let resolved=result;
 // Legacy fixed assignments: preview/copy adopts the active profile WITHOUT editing source content.
 for(const match of original.matchAll(fixed)){
  const raw=match[1].toLowerCase(),k=aliases[raw]||raw;
  const expected=(k==='ip'&&cred?.host)||(k==='user'&&cred?.user)||(k==='domain'&&cred?.domain)||cfg[k]||'';
  if(!expected){missing.add(k+' : valeur absente pour affectation fixe');continue;}
  // Preserve the original quoting style; refuse embedded quote instead of producing unsafe syntax.
  if(expected.includes(match[2])){missing.add(k+' : guillemet à corriger manuellement');continue;}
  resolved=resolved.replace(match[0],match[0].replace(match[3],expected));
 }
 if(typeof AvatarGuide!=='undefined')resolved=AvatarGuide.resolvePaths(resolved,cfg);
 for(const m of resolved.matchAll(/\{\{\s*([^{}]+)\s*\}\}/g))missing.add(m[1]+' (variable inconnue)');
 return {result:resolved,missing:[...missing],used:[...used],ready:!missing.size};
}
function toast(msg){const t=$('#toast');t.textContent=msg;t.style.display='block';setTimeout(()=>t.style.display='none',2600);}
async function api(path,body){const opts=body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json','X-Exam-Safe':'local'},body:JSON.stringify(body)};
 const r=await fetch('/api/'+path,opts),d=await r.json();if(!r.ok)throw Error(d.error||'Erreur serveur');return d;}
async function refresh(){state=await api('bootstrap');render();}
async function persistProfileDraft(){const p=profile();if(!p)return;await api('profile/save',{id:p.id,name:p.name,config:{...p.config}});const status=$('#profileAutoSave');if(status)status.textContent='Enregistré automatiquement dans SQLite';}
function scheduleProfileSave(){clearTimeout(profileSaveTimer);profileSaveTimer=setTimeout(()=>persistProfileDraft().catch(err=>{const status=$('#profileAutoSave');if(status)status.textContent='Sauvegarde échouée : '+err.message;}),600);}
async function flushProfileDraft(){if(profileSaveTimer){clearTimeout(profileSaveTimer);profileSaveTimer=null;await persistProfileDraft();}}

function entries(){
 const overrides=state.edits||{},origIds=new Set(source.map(e=>e.id));
 const all=source.map(x=>{
  const v=overrides[x.id];return v?{...x,...v,phases:Array.isArray(v.phases)?v.phases:phaseOf(x)}:x;
 });
 Object.entries(overrides).forEach(([id,v])=>{if(!origIds.has(id))all.push({id,...v,phases:Array.isArray(v.phases)?v.phases:[],section:'Notes',source:'Création locale'});});
 return all;
}

function note(itemId){return state.notes.find(n=>n.profile_id===state.active&&n.item_id===itemId)?.text||'';}
// Guard against accidental copying of commands that directly invoke tools forbidden by OSCP rules.
// This is a conservative textual safety filter, not a full semantic classifier.
// Conservative textual guard catches absolute paths, python -m, sudo/env and shell wrappers.
// Not a complete semantic classifier: the user must follow current OffSec restrictions.
const RESTRICTED_LINE=/(?:^|[^a-z0-9_.-])(?:sqlmap(?:\.py)?|sqlninja|db_autopwn|browser_autopwn|nessus(?:cli)?|openvas|gvm-cli|nexpose)(?=$|[^a-z0-9_.-])/im;
function restricted(cmd){return RESTRICTED_LINE.test(String(cmd||''));}
function canCopy(cmd){const o=interp(cmd);if(o.missing.length){toast('Variables manquantes : '+o.missing.join(', '));return false;}return true;}
async function copyCommand(cmd){if(restricted(cmd)){toast('Copie désactivée : outil automatisé restreint par OffSec');return;}const x=interp(cmd,{reveal:true});if(!x.ready){toast('Copie bloquée : '+x.missing.join(', '));return;}
 try{await navigator.clipboard.writeText(x.result);toast('Commande résolue copiée');}catch(e){toast('Copie refusée par le navigateur : sélectionner le texte');}}
function renderPhasePicker(arr){
 const label=phase?phaseLabel(phase):'Toutes les phases';
 $('#phaseToggle').textContent='◫ Phase · '+label+' ▾';
 $('#phaseToggle').classList.toggle('has-phase',!!phase);
 $('#phaseToggle').setAttribute('aria-expanded',String(phaseOpen));
 const menu=$('#phaseMenu');menu.hidden=!phaseOpen;
 const countFor=id=>arr.filter(e=>phaseOf(e).includes(id)).length;
 menu.innerHTML=`<button type="button" class="phase-option ${!phase?'active':''}" data-phase="" aria-pressed="${!phase}">Toutes les phases <small>${arr.length}</small></button>`+
 PHASES.map(([id,title])=>`<button type="button" class="phase-option ${phase===id?'active':''}" data-phase="${id}" aria-pressed="${phase===id}">${esc(title)} <small>${countFor(id)}</small></button>`).join('');
 const banner=$('#phaseCurrent');banner.innerHTML=phase?`<span>Phase :</span><span class="phase-chip">${esc(label)}</span><button type="button" class="tinybtn" data-phase="">Toutes les phases</button>`:'<span>Phase : toutes</span>';
}
function render(){const arr=entries();renderPhasePicker(arr);$('#countAll').textContent=arr.length.toLocaleString('fr-FR');
 const cats=[...new Set(arr.map(e=>e.category).filter(Boolean))].sort();$('#categoriesNav').innerHTML=cats.map(c=>`<button class="nav ${cat===c&&view==='library'?'active':''}" data-category="${esc(c)}">${esc(c)} <span>${arr.filter(x=>x.category===c).length}</span></button>`).join('');
 const stepSel=$('#stepFilter');if(stepSel&&typeof AvatarMethod!=='undefined')stepSel.innerHTML='<option value="">Toutes les étapes</option>'+AvatarMethod.STAGES.map(x=>`<option value="${x[0]}" ${stepFilter===x[0]?'selected':''}>${esc(x[1])}</option>`).join('');
 const pf=$('#platformFilter');if(pf)pf.value=platformFilter;
 const cf=$('#categoryFilter');cf.innerHTML='<option value="">Toutes les catégories</option>'+cats.map(c=>`<option value="${esc(c)}" ${cat===c?'selected':''}>${esc(c)}</option>`).join('');
 const sf=$('#systemFilter');sf.innerHTML='<option value="">Tous les guides</option>'+docs.map(d=>`<option value="${esc(d.id)}" ${guideFilter===d.id?'selected':''}>${esc(d.title)}</option>`).join('');
 $('#dashboard').hidden=view!=='dashboard';$('#library').hidden=!['library','favorites'].includes(view);$('#guides').hidden=view!=='guides';$('#studio').hidden=view!=='studio';$('#breadcrumb').innerHTML=`DESK Avatar v2 <b>›</b> ${esc(({dashboard:'Tableau de bord',library:'Toutes les commandes',favorites:'Favoris',guides:'Guides statiques',studio:'Atelier de mission'})[view]||view)}`;
 document.querySelectorAll('[data-view]').forEach(b=>b.classList.toggle('active',b.dataset.view===view));
 if(view==='dashboard')renderDashboard();else if(view==='guides')renderGuides();else if(view==='studio')window.dispatchEvent(new Event('oscp:render'));else renderLibrary();
}
function renderDashboard(){const p=profile();if(!p)return;$('#profileSelect').innerHTML=state.profiles.map(x=>`<option value="${x.id}" ${x.id===p.id?'selected':''}>${esc(x.name)}</option>`).join('');
 $('#profileFields').innerHTML=FIELDS.map(([key,label])=>`<label>${esc(label)}<input data-field="${key}" value="${esc(p.config[key]||'')}"></label>`).join('');
 $('#labNotes').value=note('LAB-NOTES');renderQuick();if(typeof AvatarGuide!=='undefined')$('#toolPathsContent').innerHTML=AvatarGuide.pathsHtml(p.config);const top=entries().filter(e=>e.code&&phaseMatch(e)).slice(0,4);$('#homeSamples').innerHTML=top.map(e=>shortRow(e)).join('');
}
const QUICK={
 'Reconnaissance':[['Scan ports TCP','nmap -sC -sV -oN scan_initial.txt {{ip}}'],['Tous les ports','nmap -p- -oN ports.txt {{ip}}'],['HTTP headers','curl -I http://{{ip}}:{{http}}/']],
 'Énumération':[['SMB — lister les partages','smbclient -L //{{ip}} -N'],['LDAP — RootDSE','ldapsearch -x -H ldap://{{ip}} -s base defaultNamingContext'],['DNS','dig @{{ip}} {{domain}} ANY']],
 'Exploitation':[['Connexion SSH','ssh {{user}}@{{ip}}'],['Requête HTTP ciblée','curl -i http://{{ip}}:{{http}}/']],
 'Post-exploitation':[['Identité Linux','id && whoami'],['Identité Windows','whoami /all']],
 'Réseau':[['Route Kali','ip route'],['IP interface VPN','ip -4 addr show {{interface}}']]
};
function quickHtml(title,template){const x=interp(template);return `<div class="qrow"><div><div class="qtitle">${esc(title)}</div><code class="qcode">${esc(x.result)}</code>${x.missing.length?`<div class="warning">Variables manquantes : ${esc(x.missing.join(', '))}</div>`:''}</div><button class="tinybtn" data-copy-quick="${esc(title)}" ${x.ready&&!restricted(template)?'':'disabled'}>Copier</button></div>`;}
function renderQuick(){const tabs=Object.keys(QUICK);$('#quickTabs').innerHTML=tabs.map(t=>`<button class="tab ${t===activeTab?'selected':''}" data-tab="${esc(t)}">${esc(t)}</button>`).join('');
 $('#quickRows').innerHTML=QUICK[activeTab].map(([title,cmd])=>quickHtml(title,cmd)).join('');}
function shortRow(e){const res=interp(e.code);return `<div class="qrow"><div><div class="qtitle">${esc(e.title)} <span class="pill">${esc(e.category)}</span></div><code class="qcode">${esc(res.result.slice(0,240))}${res.result.length>240?'…':''}</code>${res.missing.length?`<div class="warning">Variable(s) manquante(s) : ${esc(res.missing.join(', '))}</div>`:''}</div><div class="qactions"><button class="tinybtn" data-copy="${esc(e.id)}" ${res.ready&&!restricted(e.code)?'':'disabled'}>Copier</button><button class="tinybtn" data-edit="${esc(e.id)}">Modifier</button></div></div>`;}
function filtered(){let arr=entries(),q=search.trim();if(phase)arr=arr.filter(phaseMatch);if(cat)arr=arr.filter(e=>e.category===cat);if(guideFilter)arr=arr.filter(e=>e.doc===guideFilter);
 if(typeof AvatarGuide!=='undefined'){if(platformFilter)arr=arr.filter(e=>AvatarGuide.platform(e)===platformFilter);if(stepFilter&&typeof AvatarMethod!=='undefined')arr=arr.filter(e=>AvatarMethod.stageOf(e)===stepFilter);if(focusSub)arr=arr.filter(e=>AvatarGuide.group(e)===focusSub);}
 if(view==='favorites')arr=arr.filter(e=>favoriteIds.has(e.id));
 if(q)arr=AvatarSearch.search(arr,q);
 if(hideExactDuplicates){const seen=new Set();arr=arr.filter(e=>{const code=String(e.code||'').trim().replace(/\s+/g,' ').toLowerCase();if(!code)return true;if(seen.has(code))return false;seen.add(code);return true;});}
 return arr;}
function renderLibrary(){
 const arr=typeof AvatarMethod!=='undefined'?AvatarMethod.ordered(filtered()):filtered();
 $('#listTitle').textContent=view==='favorites'?'Mes favoris':'Toutes les commandes';
 $('#resultCount').textContent=`${arr.length.toLocaleString('fr-FR')} fiche(s) · recherche indexée · ${phase?'phase : '+phaseLabel(phase):'toutes les phases'}`;
 let last='',lastSub='',html='';const shown=arr.slice(0,visible);
 const counts={},subcounts={};for(const e of arr){if(typeof AvatarMethod!=='undefined'){const id=AvatarMethod.stageOf(e),sub=String(typeof AvatarGuide!=='undefined'?AvatarGuide.group(e):(e.subcategory||e.section||'Sans sous-section')),k=AvatarMethod.subKey(id,sub);counts[id]=(counts[id]||0)+1;subcounts[k]=(subcounts[k]||0)+1;}}
 for(const e of shown){
  if(typeof AvatarMethod!=='undefined'){
   const stage=AvatarMethod.stageOf(e);
   if(stage!==last){html+=AvatarMethod.groupHeading(stage,counts[stage]);last=stage;lastSub='';}
   const sub=String(typeof AvatarGuide!=='undefined'?AvatarGuide.group(e):(e.subcategory||e.section||'Sans sous-section')),k=AvatarMethod.subKey(stage,sub);
   if(k!==lastSub){html+=AvatarMethod.subHeading(stage,sub,subcounts[k]);lastSub=k;}
  }
  const x=interp(e.code),desc=String(e.description||'').slice(0,350);
  html+=`<article class="entry" id="fiche-${esc(e.id)}"><div class="entry-top"><div><div class="small">${esc(e.subcategory||e.section||'')} · ${esc(e.source||'Fiche locale')}</div><h3>${esc(e.title)}</h3><span class="pill">${esc(e.category)}</span>${typeof AvatarGuide!=='undefined'?`<span class="av-platform-badge">${esc(AvatarGuide.platform(e))}</span>`:''}<div class="phase-labels">${phaseOf(e).map(id=>`<span class="phase-chip">${esc(phaseLabel(id))}</span>`).join('')}</div><p class="desc">${esc(desc)}</p></div><div class="controls"><button class="tinybtn" data-copy="${esc(e.id)}" ${x.ready&&!restricted(e.code)?'':'disabled'}>Copier</button><button class="tinybtn" data-edit="${esc(e.id)}">Modifier</button><button class="tinybtn" data-fav="${esc(e.id)}">${favoriteIds.has(e.id)?'★':'☆'}</button></div></div><pre>${esc(x.result)}</pre>${x.missing.length?`<div class="warning">Copie bloquée — variable(s) manquante(s) : ${esc(x.missing.join(', '))}</div>`:''}${restricted(e.code)?'<div class="warning">Outil restreint — copie désactivée en mode examen.</div>':''}${typeof AvatarGuide!=='undefined'?AvatarGuide.guideHtml(e,typeof AvatarMethod!=='undefined'?AvatarMethod.stageOf(e):'',typeof AvatarMethod!=='undefined'?AvatarMethod.guideOverride(e.id):{},profile()?.config||{}):''}${typeof AvatarMethod!=='undefined'?AvatarMethod.card(e):''}</article>`;
 }
 $('#resultList').innerHTML=html||'<div class="panel-body">Aucune fiche correspondante.</div>';
 $('#loadMore').hidden=visible>=arr.length;
 if(typeof AvatarMethod!=='undefined'){AvatarMethod.context();AvatarMethod.makeOutline(arr);}
}
function renderGuides(){
 const matches=filtered(),byDoc=new Map();matches.forEach(e=>byDoc.set(e.doc,(byDoc.get(e.doc)||0)+1));
 $('#guideGrid').innerHTML=docs.filter(d=>byDoc.has(d.id)).map(d=>`<article class="guide"><strong>${esc(d.title)}</strong><p>${esc(d.category)} · ${byDoc.get(d.id)} fiches correspondant aux filtres</p><a href="/guides/${esc(d.id)}.html" target="_blank" rel="noopener noreferrer">Ouvrir le document complet (lecture statique)</a></article>`).join('')||'<div class="guide">Aucun guide correspondant à cette phase et à la recherche.</div>';
}
function openEditor(id){const entry=entries().find(x=>x.id===id);editing=id||null;$('#editId').value=id||('local:'+Date.now());$('#editId').dataset.revision=state.edits?.[id]?.revision||0;$('#editHistory').hidden=true;$('#editHeading').textContent=id?'Modifier la fiche':'Créer une fiche';
 const meta=typeof AvatarGuide!=='undefined'&&entry?AvatarGuide.describe(entry,typeof AvatarMethod!=='undefined'?AvatarMethod.guideOverride(id):{}):{};
 for(const [field,key] of [['editWhen','when'],['editGoal','goal'],['editPrereq','prereq'],['editInterpret','interpret'],['editNext','next'],['editAlternatives','alternatives']]){$('#'+field).value=meta[key]||'';}
 $('#editTitle').value=entry?.title||'';$('#editCategory').value=entry?.category||'OSCP';$('#editSubcategory').value=entry?.subcategory||'';$('#editDescription').value=entry?.description||'';$('#editCode').value=entry?.code||'';$('#editNote').value=note(id||'');
 const chosen=entry?phaseOf(entry):(phase?[phase]:[]);
 $('#editPhases').innerHTML=PHASES.map(([code,label])=>`<label><input type="checkbox" data-phase-check="${code}" ${chosen.includes(code)?'checked':''}>${esc(label)}</label>`).join('');
 if(typeof AvatarMethod!=='undefined')$('#editStage').innerHTML=AvatarMethod.stageOptions(AvatarMethod.currentStage(id));
 $('#resetEntry').hidden=!id;$('#editorOverlay').hidden=false;}
function closeEditor(){$('#editorOverlay').hidden=true;}
async function saveProfile(){const p=profile();const config={};document.querySelectorAll('[data-field]').forEach(i=>config[i.dataset.field]=i.value.trim());await api('profile/save',{id:p.id,name:p.name,config});await refresh();toast('Profil enregistré dans SQLite');}
async function onAction(e){const btn=e.target.closest('button');if(!btn)return;
 try{
 if(typeof AvatarMethod!=='undefined' && await AvatarMethod.click(btn))return;
 if(btn.id==='phaseToggle'){phaseOpen=!phaseOpen;renderPhasePicker(entries());return;}
 if(btn.dataset.phase!==undefined){choosePhase(btn.dataset.phase);return;}
 if(phaseOpen&&!btn.closest('#phasePicker')){phaseOpen=false;renderPhasePicker(entries());}
 if(btn.dataset.view){view=btn.dataset.view;cat='';focusSub='';visible=30;if(['library','favorites'].includes(view)&&typeof AvatarMethod!=='undefined')await AvatarMethod.sync();render();return;}
 if(btn.dataset.category!==undefined){cat=btn.dataset.category;focusSub='';stepFilter='';view='library';visible=30;if(typeof AvatarMethod!=='undefined')await AvatarMethod.sync();render();return;}
 if(btn.dataset.tab){activeTab=btn.dataset.tab;renderQuick();return;}
 if(btn.dataset.pathCopy!==undefined){const x=AvatarGuide.examples(profile()?.config||{})[Number(btn.dataset.pathCopy)];if(x)await copyCommand(x[1]);return;}
 if(btn.dataset.copy){const entry=entries().find(x=>x.id===btn.dataset.copy);if(entry)await copyCommand(entry.code);return;}
 if(btn.dataset.copyQuick){const x=QUICK[activeTab].find(v=>v[0]===btn.dataset.copyQuick);if(x)await copyCommand(x[1]);return;}
 if(btn.dataset.edit){openEditor(btn.dataset.edit);return;}
 if(btn.dataset.fav){const id=btn.dataset.fav;if(favoriteIds.has(id))favoriteIds.delete(id);else favoriteIds.add(id);localStorage.setItem('exam-safe-favorites',JSON.stringify([...favoriteIds]));render();return;}
 if(btn.id==='newEntryBtn'||btn.id==='newEntryLibrary'){openEditor(null);return;}
 if(btn.id==='allButton'){view='library';cat='';render();return;}
 if(btn.id==='loadMore'){visible+=30;renderLibrary();return;}
 if(btn.id==='searchAllPhases'){choosePhase('');return;}
 if(btn.id==='clearFilter'){platformFilter='';stepFilter='';focusSub='';phase='';localStorage.setItem('exam-safe-active-phase','');cat='';guideFilter='';$('#topSearch').value='';search='';visible=30;render();return;}
 if(btn.id==='saveProfile'){await saveProfile();return;}
 if(btn.id==='newProfile'){$('#profileName').value='';$('#profileOverlay').hidden=false;return;}
 if(btn.id==='deleteProfile'){if(!confirm('Supprimer ce profil et ses notes ?'))return;await api('profile/delete',{id:state.active});AvatarVault.lock();await refresh();if(typeof AvatarMethod!=='undefined'){await AvatarMethod.sync();render();}await AvatarVault.sync(state.active);await AvatarVaultUI.onProfileChange();return;}
 if(btn.id==='createProfile'){const name=$('#profileName').value.trim();if(!name)return;const out=await api('profile/save',{name,config:{}});await api('profile/activate',{id:out.id});$('#profileOverlay').hidden=true;AvatarVault.lock();await refresh();if(typeof AvatarMethod!=='undefined'){await AvatarMethod.sync();render();}await AvatarVault.sync(state.active);await AvatarVaultUI.onProfileChange();return;}
 if(btn.id==='closeProfile'||btn.id==='cancelProfile'){$('#profileOverlay').hidden=true;return;}
 if(btn.id==='saveLabNotes'){await api('notes/save',{profile_id:state.active,item_id:'LAB-NOTES',text:$('#labNotes').value});await refresh();toast('Notes enregistrées');return;}
 if(btn.id==='closeEditor'||btn.id==='cancelEditor'){closeEditor();return;}
 if(btn.id==='entryHistoryBtn'){
   const id=$('#editId').value,v=await api('item/versions',{id});$('#editHistory').hidden=false;
   $('#editHistory').innerHTML=v.versions.map(x=>`<div class="st-item"><small>${esc(x.updated_at)}</small> · ${x.old?'Version précédente':'Version source'} <button class="st-mini" data-restore-version="${x.id}">Restaurer</button></div>`).join('')||'<p>Aucune version antérieure.</p>';return;
  }
  if(btn.dataset.restoreVersion){if(!confirm('Restaurer cette version dans la base SQLite ?'))return;
   await api('item/restore',{id:$('#editId').value,history_id:Number(btn.dataset.restoreVersion),revision:state.edits?.[$('#editId').value]?.revision});closeEditor();await refresh();toast('Version restaurée');return;}
  if(btn.id==='resetEntry'){if(!confirm('Réinitialiser cette fiche à sa version source ?'))return;const id=$('#editId').value;await api('item/reset',{id});if(typeof AvatarMethod!=='undefined'){await api('method/stage',{item_id:id,stage_id:''});await AvatarMethod.sync();}closeEditor();await refresh();return;}
 if(btn.id==='exportBtn'){const data=await api('export');const a=document.createElement('a');const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.href=url;a.download='DESK_Avatar_v2_sauvegarde.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);toast('Sauvegarde exportée');return;}
 if(btn.id==='importBtn'){$('#importFile').click();return;}
 }catch(err){toast('Erreur : '+err.message);}
}
async function init(){const qp=new URLSearchParams(location.search);if(qp.has('q')){search=qp.get('q')||'';view='library';$('#topSearch').value=search;}const p=qp.get('phase');if(PHASES.some(x=>x[0]===p))phase=p;const [catalog,s]=await Promise.all([fetch('/assets/catalog.json').then(r=>r.json()),api('bootstrap')]);source=catalog.entries;docs=catalog.documents;state=s;
 document.addEventListener('click',onAction);document.addEventListener('click',e=>{if(phaseOpen&&!e.target.closest('#phasePicker')){phaseOpen=false;renderPhasePicker(entries());}});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&phaseOpen){phaseOpen=false;renderPhasePicker(entries());$('#phaseToggle').focus();}});$('#profileSelect').addEventListener('change',async e=>{try{await flushProfileDraft();await api('profile/activate',{id:+e.target.value});AvatarVault.lock();await refresh();if(typeof AvatarMethod!=='undefined'){await AvatarMethod.sync();render();}await AvatarVault.sync(state.active);await AvatarVaultUI.onProfileChange();toast('Profil actif changé — coffre verrouillé');}catch(e){toast(e.message);}});
 $('#topSearch').addEventListener('input',e=>{search=e.target.value;focusSub='';visible=30;if(view==='dashboard')view='library';render();});
 $('#hideDuplicates').checked=hideExactDuplicates;$('#hideDuplicates').addEventListener('change',e=>{hideExactDuplicates=e.target.checked;localStorage.setItem('exam-safe-hide-duplicates',hideExactDuplicates?'1':'0');visible=30;renderLibrary();});
  $('#platformFilter').addEventListener('change',e=>{platformFilter=e.target.value;focusSub='';visible=30;renderLibrary();});$('#stepFilter').addEventListener('change',e=>{stepFilter=e.target.value;focusSub='';visible=30;renderLibrary();});
 $('#categoryFilter').addEventListener('change',e=>{cat=e.target.value;focusSub='';visible=30;renderLibrary();});$('#systemFilter').addEventListener('change',e=>{guideFilter=e.target.value;focusSub='';visible=30;renderLibrary();});
 $('#profileFields').addEventListener('input',e=>{const p=profile();if(!p||!e.target.dataset.field)return;p.config[e.target.dataset.field]=e.target.value.trim();scheduleProfileSave();const status=$('#profileAutoSave');if(status)status.textContent='Enregistrement local en cours…';renderQuick();if(typeof AvatarGuide!=='undefined')$('#toolPathsContent').innerHTML=AvatarGuide.pathsHtml(p.config);$('#homeSamples').innerHTML=entries().filter(e=>e.code&&phaseMatch(e)).slice(0,4).map(shortRow).join('');if(!$('#library').hidden)renderLibrary();if(!$('#studio').hidden)window.dispatchEvent(new Event('oscp:render'));
 document.dispatchEvent(new CustomEvent('avatar:config-change')); });
 $('#editForm').addEventListener('submit',async e=>{e.preventDefault();try{const id=$('#editId').value;const obj={id,title:$('#editTitle').value,category:$('#editCategory').value,subcategory:$('#editSubcategory').value,code:$('#editCode').value,description:$('#editDescription').value,revision:Number($('#editId').dataset.revision)||undefined,phases:[...document.querySelectorAll('#editPhases input:checked')].map(el=>el.dataset.phaseCheck)};await api('item/save',obj);if(typeof AvatarMethod!=='undefined'){await AvatarMethod.saveStage(id);const entrySaved=entries().find(x=>x.id===id)||{id,title:$('#editTitle').value};const defaults=AvatarGuide.describe({...entrySaved,title:$('#editTitle').value,code:$('#editCode').value},{});const updates={item_id:id};for(const [field,key] of [['editWhen','when'],['editGoal','goal'],['editPrereq','prereq'],['editInterpret','interpret'],['editNext','next'],['editAlternatives','alternatives']])updates[key]=$('#'+field).value===defaults[key]?'':$('#'+field).value;await api('method/guide',updates);await AvatarMethod.sync();}await api('notes/save',{profile_id:state.active,item_id:id,text:$('#editNote').value});closeEditor();await refresh();toast('Fiche et notes enregistrées');}catch(err){toast('Erreur : '+err.message);}});
 $('#importFile').addEventListener('change',async e=>{try{const f=e.target.files[0];if(!f)return;if(!confirm('Importer et remplacer tes modifications locales et profils ?'))return;const data=JSON.parse(await f.text());await api('import',data);await refresh();if(typeof AvatarMethod!=='undefined'){await AvatarMethod.sync();render();}toast('Sauvegarde importée');}catch(err){toast(err.message);}finally{e.target.value='';}});
 if(typeof AvatarMethod!=='undefined')await AvatarMethod.sync();
 document.addEventListener('change',e=>{if(typeof AvatarMethod!=='undefined')AvatarMethod.changed(e).catch(err=>toast('Erreur checklist : '+err.message));});
 await AvatarVault.sync(state.active);
 await AvatarVaultUI.onProfileChange();
 document.addEventListener('avatar:credential-change',()=>{if(view==='dashboard'){renderQuick();if(typeof AvatarGuide!=='undefined')$('#toolPathsContent').innerHTML=AvatarGuide.pathsHtml(profile()?.config||{});$('#homeSamples').innerHTML=entries().filter(e=>e.code&&phaseMatch(e)).slice(0,4).map(shortRow).join('');}else if(view==='library'||view==='favorites')renderLibrary();else if(view==='studio')window.dispatchEvent(new Event('oscp:render'));});
 render();
}
init().catch(err=>{document.body.textContent='Erreur de chargement local : '+err.message;});
