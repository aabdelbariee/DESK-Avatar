'use strict';
/* Manual-only navigation & checklists. Static classification, no scanning, AI or execution. */
const AvatarMethod=(()=>{
 const STAGES=[
  ['discover','01 · Identification','Déterminer la cible, le domaine, le contrôleur et les éléments connus','IP, domaine ou nom hôte consignés'],
  ['network','02 · Services et protocoles','Vérifier manuellement DNS, SMB, LDAP, Kerberos, HTTP et autres services','Résultats de reconnaissance autorisée'],
  ['identities','03 · Comptes et permissions','Recenser utilisateurs, groupes, ACL et contexte de sécurité','Accès et permissions effectivement observés'],
  ['credentials','04 · Identifiants disponibles','Documenter les identifiants déjà obtenus et leurs périmètres','Identifiants autorisés et profil actif'],
  ['misconfig','05 · Mauvaises configurations','Examiner les indices et les mauvaises configurations potentielles','Indices matériels, sans conclure à une vulnérabilité'],
  ['validate','06 · Vérifications manuelles','Confirmer les prérequis et préparer la vérification autorisée','Cible, outil, syntaxe et portée du lab confirmés'],
  ['privesc','07 · Élévation de privilèges','Revoir les prérequis d’élévation et les droits accessibles','Accès initial réellement confirmé'],
  ['lateral','08 · Mouvement latéral et pivot','Documenter accès inter-machines et chemins réseau','Machines et routes identifiées manuellement'],
  ['report','09 · Preuves et documentation','Archiver les observations, résultats et preuves','Observations vérifiées et notes du lab']
 ];
 const LOOKUP=Object.fromEntries(STAGES.map((s,i)=>[s[0],{id:s[0],label:s[1],goal:s[2],prereq:s[3],order:i}]));
 const STAGE_RE=[
  ['report',/(rapport|write.?up|preuve|proof|document|timeline|capture|evidence|submit|report)/i],
  ['lateral',/(pivot|ligolo|chisel|proxychains|tunnel|lateral|port.forward|ssh.?forward|socks|psexec|wmiexec|secretsdump)/i],
  ['privesc',/(privilege|privesc|escalat|sebackup|seimpersonate|suid|sudo|token|ld_preload|winpeas|linpeas|unquoted|service.permission)/i],
  ['credentials',/(password|hash|credential|mot de passe|pass.?the.?hash|spray|brute|crack|kerberoast|as.?rep|mimikatz)/i],
  ['identities',/(utilisateur|users?\b|groups?\b|groupe|ACL\b|permission|genericall|writedacl|bloodhound|group.member|whoami|identity|identit)/i],
  ['discover',/(rootdse|domain.name|identifier.*domaine|domain.controller|hostname|fingerprint|whois|découverte|discover|nmap.*host)/i],
  ['network',/(dns|ldap|smb|kerberos|ports?|enum4linux|rpc|ftp|nmap|http|ssh|rdp|winrm|service|scan|énumér)/i],
  ['misconfig',/(vulnerab|misconfig|exposé|exposed|weak|writable|configuration|audit|detect|check)/i],
  ['validate',/(exploit|sqli|inject|upload|shell|reverse|rce|execution|exécution)/i]
 ];
 let remote={profile_id:0,statuses:[],stages:{},machines:[],contexts:{}},byStep=new Map(),machine='',open=new Set(),collapsed=localStorage.getItem('avatar-method-outline')==='hidden';
 const safe=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const key=(id,step)=>`${machine}|${id}|${step}`;
 function stageOf(e){
  const forced=remote.stages[e.id];if(forced&&LOOKUP[forced])return forced;
  const title=String(e.title||'');
  if(e.category==='Privilege Escalation'){
   if(/contexte|winpeas|linpeas|privesccheck|powerup|pspy/i.test(title))return 'discover';
   if(/credentials|identifiants|password|autologon|history|dpapi/i.test(title))return 'credentials';
   if(/groupes|permission|acl|user/i.test(title))return 'identities';
   if(/services|registry|tâche|task|kernel|correctifs|sudo|suid|capabilit/i.test(title))return 'misconfig';
   if(/preuve finale|périmètre root/i.test(title))return 'report';
   return 'privesc';
  }
  const section=String(e.subcategory||e.section||'');
  const ph=Array.isArray(e.phases)?e.phases:[];
  // Prefer precise technique titles over broad imported categories/phase tags.
  for(const [id,r] of STAGE_RE)if(r.test(title))return id;
  if(/arp|icmp|routing|route table|tcp|udp|ip addr|netstat|ss -/i.test(title))return 'network';
  if(/analyse|analyse de risque|configuration|versions|patch|droit|authentification/i.test(title))return 'misconfig';
  if(/enum|recon|discovery|scan|service/i.test(title))return 'network';
  // Legacy phase metadata is indicative and may be inaccurate for older guides.
  if(ph.includes('report'))return 'report';
  if(ph.includes('pivot'))return 'lateral';
  if(ph.includes('recon'))return 'discover';
  if(ph.includes('enum'))return 'network';
  if(ph.includes('initial'))return 'validate';
  if(ph.includes('windows-privesc')||ph.includes('linux-privesc'))return 'privesc';
  if(ph.includes('post'))return 'privesc';
  if(ph.includes('ad'))return 'identities';
  for(const [id,r] of STAGE_RE)if(r.test(section))return id;
  return 'validate';
 }
 function ordered(items){return [...items].sort((a,b)=>LOOKUP[stageOf(a)].order-LOOKUP[stageOf(b)].order||String(typeof AvatarGuide!=='undefined'?AvatarGuide.group(a):(a.subcategory||a.section||'')).localeCompare(String(typeof AvatarGuide!=='undefined'?AvatarGuide.group(b):(b.subcategory||b.section||'')),'fr')||String(a.title||'').localeCompare(String(b.title||''),'fr'));}
 function checklist(e){
  const stage=LOOKUP[stageOf(e)];
  const steps=[
   ['scope','Définir la machine ciblée, le périmètre autorisé et la phase'],
   ['observe','Consigner le service, la permission ou l’indice réellement observé'],
   ['prereq','Vérifier les prérequis : '+stage.prereq],
   ['context','Identifier le shell, les droits disponibles et le système d’exécution'],
   ['variables','Vérifier les variables, chemins, outils et arguments avant de copier'],
  ];
  const text=(e.title+' '+e.category+' '+e.subcategory).toLowerCase();
  if(/ldap|kerberos|domain|active directory|bloodhound|smb|ad /i.test(text))steps.push(['ad','Confirmer domaine, DC, authentification et droits AD disponibles']);
  if(/nmap|scan|port|dns|http|web|ftp|ssh/i.test(text))steps.push(['services','Revoir les ports, protocoles et versions relevés manuellement']);
  if(/winpeas|linpeas|suid|sudo|privesc|privilege|permission/i.test(text))steps.push(['priv','Vérifier propriétaire, ACL, service, privilèges et conditions locales']);
  if(/pivot|ligolo|chisel|tunnel|route/i.test(text))steps.push(['network','Confirmer les interfaces et sous-réseaux du lab avant le pivot']);
  // Static checklists for common service families; selection is based on fiche labels only.
  // They are prompts for manual verification, never automatic findings or instructions to attack.
  const specialized=[
   [/\bnmap\b|scan ports|découverte d.hôtes/i,[['nmap_scope','Choisir ports, protocole et périmètre selon le lab'],['nmap_record','Enregistrer les résultats de découverte et vérifier les services détectés']]],
   [/\bldap\b|rootdse|active directory/i,[['ldap_context','Confirmer le naming context, le FQDN du DC et le type de bind permis'],['ldap_rights','Séparer résultats anonymes et authentifiés dans les notes']]],
   [/\bsmb\b|partage|smbclient|netexec/i,[['smb_access','Vérifier l’accès au service et les permissions sur chaque partage'],['smb_auth','Confirmer la méthode d’authentification et les restrictions du compte']]],
   [/kerberos|kerberoast|as.rep|\bspn\b/i,[['kerb_name','Vérifier DNS, realm, résolution du KDC et cohérence de l’heure'],['kerb_scope','Distinguer présence d’un SPN, droit du compte et technique réellement applicable']]],
   [/bloodhound|genericall|writedacl|writeowner|acl|permission/i,[['ad_edge','Identifier l’objet source, l’objet cible et le droit précis'],['ad_precond','Confirmer les prérequis et les effets possibles avant toute modification']]],
   [/winpeas|sebackup|seimpersonate|\bwindows\b|service permission/i,[['win_context','Consigner version Windows, groupe, token et privilèges actuels'],['win_evidence','Vérifier les droits de service/fichier séparément des suggestions d’outil']]],
   [/linpeas|suid|sudo|ld_preload|pythonpath|\blinux\b/i,[['linux_context','Consigner identité, groupes, sudo, SUID et contexte du processus'],['linux_perms','Contrôler propriétaire, permissions et répertoires avant hypothèse PrivEsc']]],
   [/http|web|wordpress|sqli|injection|ssti|ssrf|idor/i,[['web_scope','Identifier hôte, chemin, méthode HTTP et authentification'],['web_evidence','Comparer les réponses et consigner les variations observées sans conclusion automatique']]],
   [/pivot|ligolo|chisel|tunnel|proxychains|port.forward/i,[['pivot_routes','Noter les interfaces, routes et hôtes accessibles côté attaquant et relais'],['pivot_manual','Vérifier manuellement la cohérence des chemins avant toute utilisation de tunnel']]],
  ];
  for(const [re,more] of specialized)if(re.test(text))for(const step of more)if(!steps.some(s=>s[0]===step[0]))steps.push(step);
  steps.push(['manual','Effectuer uniquement la vérification manuelle autorisée, si pertinente'],
             ['notes','Consigner l’issue, les erreurs, les preuves et la prochaine décision']);
  return steps;
 }
 function getStatus(id,step){return byStep.get(key(id,step))||'todo';}
 function progress(e){const list=checklist(e);const done=list.filter(s=>getStatus(e.id,s[0])==='done').length;
  const na=list.filter(s=>getStatus(e.id,s[0])==='na').length;const applicable=list.length-na;
  return {done,na,total:list.length,applicable,percent:applicable?Math.round(done/applicable*100):100};}
 function card(e){const p=progress(e),expanded=open.has(e.id),stage=LOOKUP[stageOf(e)];
  return `<div class="av-method-card" data-method-card="${safe(e.id)}">
   <div class="av-method-line"><span title="Classement indicatif, éditable dans la fiche">${safe(stage.label)} · Prérequis : ${safe(stage.prereq)}</span><button class="tinybtn" data-method-toggle="${safe(e.id)}" aria-expanded="${expanded}">${expanded?'Masquer':'Checklist'} · ${p.done}/${p.applicable}</button></div>
   <div class="av-method-track"><span style="width:${p.percent}%"></span></div>
   <div class="av-method-steps" ${expanded?'':'hidden'}>${expanded?stepsMarkup(e):''}</div></div>`;
 }
 function stepsMarkup(e){return `<p class="av-method-sub">${safe(LOOKUP[stageOf(e)].goal)} · étapes confirmées manuellement uniquement.</p>`+
  checklist(e).map(([id,label])=>{const v=getStatus(e.id,id);return `<div class="av-method-step"><label>${safe(label)}</label><select aria-label="Statut : ${safe(label)}" data-method-check="${safe(e.id)}" data-step="${id}"><option value="todo" ${v==='todo'?'selected':''}>À faire</option><option value="done" ${v==='done'?'selected':''}>Terminé</option><option value="na" ${v==='na'?'selected':''}>Non applicable</option></select></div>`;}).join('')+
  `<div class="av-method-next" data-method-next="${safe(e.id)}">${next(e)}</div><button class="tinybtn" data-method-reset="${safe(e.id)}">Réinitialiser cette checklist</button>`;
 }
 function next(e){const step=checklist(e).find(([s])=>getStatus(e.id,s)==='todo');return step?'Prochaine vérification à envisager : '+safe(step[1]):'Toutes les étapes ont reçu un statut ; vérifier les preuves avant de passer à la suite.';}
 function context(){const field=document.getElementById('methodBar');if(!field)return;
  const options=[['','Tout le profil'],...remote.machines.map(m=>[m.key,m.name+(m.ip?' · '+m.ip:'')])];
  if(machine&&!options.some(x=>x[0]===machine))machine='';
  field.innerHTML=`<label>Checklists pour <select id="methodMachine">${options.map(([k,n])=>`<option value="${safe(k)}" ${k===machine?'selected':''}>${safe(n)}</option>`).join('')}</select></label>
   <span class="av-method-note">États enregistrés dans SQLite · ${machine?'machine spécifique':'profil entier'}</span>
   <button class="btn mini" id="methodRefresh">↻ Actualiser les machines</button>
   <button class="btn mini" id="outlineToggle" aria-expanded="${!collapsed}">☷ ${collapsed?'Afficher':'Masquer'} Outline</button>`;
 }
 function subKey(stage,sub){let h=2166136261;for(const c of stage+'|'+sub){h^=c.charCodeAt(0);h=Math.imul(h,16777619);}return stage+'-'+(h>>>0).toString(36);}
 function subHeading(stage,sub,count){return `<h3 class="av-sub-heading" id="method-sub-${subKey(stage,sub)}" data-sub-heading="${subKey(stage,sub)}" tabindex="-1">${safe(sub)} <small>· ${count} fiches</small></h3>`;}
 function makeOutline(items){const target=document.getElementById('methodOutline');if(!target)return;
  target.classList.toggle('collapsed',collapsed);
  if(collapsed){target.innerHTML='';return;}
  const groups=new Map();for(const e of items){const id=stageOf(e);if(!groups.has(id))groups.set(id,[]);groups.get(id).push(e);}
  target.innerHTML=`<header><strong>OUTLINE · MÉTHODOLOGIE</strong><small>Sommaire fixe · ${items.length} fiches</small></header><nav aria-label="Sommaire des étapes">`+
  STAGES.filter(s=>groups.has(s[0])).map(s=>{const group=groups.get(s[0]);let done=0,applicable=0;for(const e of group){const p=progress(e);done+=p.done;applicable+=p.applicable;}
   const subgroups=new Map();for(const e of group){const sub=String(typeof AvatarGuide!=='undefined'?AvatarGuide.group(e):(e.subcategory||e.section||'Sans sous-section'));if(!subgroups.has(sub))subgroups.set(sub,[]);subgroups.get(sub).push(e);}
   return `<button class="av-outline-link" data-outline-stage="${s[0]}"><span>${safe(s[1])}</span><small>${group.length} fiches · ${done}/${applicable} étapes</small></button>`+
   [...subgroups].map(([sub,arr])=>`<button class="av-outline-sub" data-outline-sub="${subKey(s[0],sub)}" title="${safe(sub)}">${safe(sub)} <small>${arr.length}</small></button>`).join('');
  }).join('')+`</nav><p>Les catégories sont indicatives ; l'étape d'une fiche peut être corrigée dans Modifier.</p>`;
  observe();
 }
 let observer=null;
 function observe(){if(observer){observer.disconnect();observer=null;}
  if(typeof IntersectionObserver==='undefined')return;
  const headings=[...document.querySelectorAll('[data-stage-heading],[data-sub-heading]')];
  const highlight=()=>{
   let current=headings[0];for(const heading of headings){if(heading.getBoundingClientRect().top<210)current=heading;else break;}
   if(!current)return;
   const stage=current.dataset.stageHeading||String(current.dataset.subHeading||'').split('-')[0];
   document.querySelectorAll('[data-outline-stage]').forEach(b=>b.classList.toggle('active',b.dataset.outlineStage===stage));
   document.querySelectorAll('[data-outline-sub]').forEach(b=>b.classList.toggle('active',!!current.dataset.subHeading&&b.dataset.outlineSub===current.dataset.subHeading));
  };
  observer=new IntersectionObserver(highlight,{rootMargin:'-90px 0px -70% 0px',threshold:0});
  headings.forEach(el=>observer.observe(el));highlight();
 }
 function groupHeading(id,count){return `<div class="av-stage-heading" id="method-stage-${id}" data-stage-heading="${id}" tabindex="-1"><span>${safe(LOOKUP[id].label)}</span><small>${count} fiches · ${safe(LOOKUP[id].goal)}</small></div>`;}
 async function sync(){const s=await api('method/state');remote=s;
  byStep=new Map(remote.statuses.map(r=>[`${r.machine_key}|${r.item_id}|${r.step_id}`,r.status]));
  const saved=localStorage.getItem('avatar-method-machine-'+state.active)||'';
  machine=remote.machines.some(m=>m.key===saved)?saved:'';
 }
 async function changed(e){const el=e.target;
  if(el.id==='methodMachine'){machine=el.value;localStorage.setItem('avatar-method-machine-'+state.active,machine);if(view==='library'||view==='favorites')renderLibrary();return true;}
  if(el.dataset.methodCheck!==undefined){const id=el.dataset.methodCheck,step=el.dataset.step,status=el.value;
   if(!['todo','done','na'].includes(status))return true;
   const old=getStatus(id,step);byStep.set(key(id,step),status);
   try{await api('method/check',{item_id:id,machine_key:machine,step_id:step,status});const e=entries().find(x=>x.id===id);if(e){const cardEl=[...document.querySelectorAll('[data-method-card]')].find(el=>el.dataset.methodCard===id);if(cardEl)cardEl.outerHTML=card(e);}}
   catch(err){byStep.set(key(id,step),old);toast('Checklist non enregistrée : '+err.message);}
   makeOutline(filtered());return true;
  }
  return false;
 }
 async function click(btn){
  if(btn.id==='methodRefresh'){await sync();if(view==='library'||view==='favorites')renderLibrary();return true;}
  if(btn.id==='outlineToggle'){collapsed=!collapsed;localStorage.setItem('avatar-method-outline',collapsed?'hidden':'visible');if(view==='library'||view==='favorites')renderLibrary();return true;}
  if(btn.dataset.methodToggle!==undefined){const id=btn.dataset.methodToggle;open.has(id)?open.delete(id):open.add(id);const e=entries().find(x=>x.id===id);if(e){const cardEl=[...document.querySelectorAll('[data-method-card]')].find(el=>el.dataset.methodCard===id);if(cardEl)cardEl.outerHTML=card(e);}return true;}
  if(btn.dataset.methodReset!==undefined){const id=btn.dataset.methodReset;if(!confirm('Réinitialiser les étapes de cette fiche, pour cette machine ?'))return true;
   await api('method/reset',{item_id:id,machine_key:machine});for(const s of checklist(entries().find(x=>x.id===id)))byStep.delete(key(id,s[0]));const e=entries().find(x=>x.id===id);if(e){const box=[...document.querySelectorAll('[data-method-card]')].find(el=>el.dataset.methodCard===id);if(box)box.outerHTML=card(e);}
   makeOutline(filtered());return true;
  }
  if(btn.dataset.outlineSub!==undefined){
   const id=btn.dataset.outlineSub,arr=ordered(filtered());
   const e=arr.find(x=>subKey(stageOf(x),String(typeof AvatarGuide!=='undefined'?AvatarGuide.group(x):(x.subcategory||x.section||'Sans sous-section')))===id);
   if(!e)return true;
   // Navigate by filtering instead of rendering 3000 DOM cards; preserves responsiveness.
   stepFilter=stageOf(e);focusSub=typeof AvatarGuide!=='undefined'?AvatarGuide.group(e):(e.subcategory||e.section||'Sans sous-section');visible=30;renderLibrary();
   document.getElementById('method-sub-'+id)?.scrollIntoView({behavior:'smooth',block:'start'});
   return true;
  }
  if(btn.dataset.outlineStage!==undefined){
   const stage=btn.dataset.outlineStage;if(!ordered(filtered()).some(x=>stageOf(x)===stage))return true;
   stepFilter=stage;focusSub='';visible=30;renderLibrary();
   document.getElementById('method-stage-'+stage)?.scrollIntoView({behavior:'smooth',block:'start'});
   return true;
  }
  return false;
 }
 function guideOverride(id){return (remote.contexts||{})[id]||{};}
 function currentStage(id){return remote.stages[id]||'';}
 function stageOptions(selected){return [['','Attribution automatique (indicative)'],...STAGES.map(s=>[s[0],s[1]])].map(([id,title])=>`<option value="${id}" ${id===selected?'selected':''}>${safe(title)}</option>`).join('');}
 async function saveStage(id){await api('method/stage',{item_id:id,stage_id:document.getElementById('editStage').value});await sync();}
 return {STAGES,stageOf,ordered,card,groupHeading,subHeading,subKey,checklist,progress,context,makeOutline,sync,changed,click,currentStage,stageOptions,saveStage,guideOverride};
})();
