'use strict';
/* No secrets appear in DOM or ordinary JSON export. All commands are copy-only. */
(() => {
  const el=id=>document.getElementById(id);
  const V=()=>window.AvatarVault;
  let editingId=0, machineId=null, model=[];
  const quote=x=>"'"+String(x??'').replaceAll("'",String.raw`'\''`)+"'";
  const strictHash=h=>/^([a-f\d]{32}:)?[a-f\d]{32}$/i.test(h);
  const allowedForMachine=r=>r.data.machine_id===null||r.data.machine_id===machineId;
  function target(){return V().activeCredential()?.host||profile()?.config?.ip||'';}
  function cmdList(){
    const c=V().activeCredential(),host=target();
    if(!c||!host)return [];
    const user=quote(c.user),ip=quote(host),domain=c.domain?c.domain+'/':'';
    const hash=c.type==='ntlm';
    const secret=c.secret;
    const isHashValid=hash&&strictHash(secret);
    const ps=hash?(isHashValid?`-H ${quote(secret.split(':').pop())}`:null):`-p ${quote(secret)}`;
    const nxService=/winrm/i.test(c.service)?'winrm':/ldap/i.test(c.service)?'ldap':'smb';
    const commands=[];
    if(ps){commands.push(['Evil-WinRM',`evil-winrm-py -i ${ip} -u ${user} ${ps}`]);
      commands.push(['NetExec',`nxc ${nxService} ${ip} -u ${user} ${ps}`]);}
    const userAtHost=quote(domain+c.user+'@'+host);
    if(hash&&isHashValid){const spec=secret.includes(':')?secret:':'+secret;
      commands.push(['Impacket PsExec',`impacket-psexec -hashes ${quote(spec)} ${userAtHost}`]);
      commands.push(['Impacket secretsdump',`impacket-secretsdump -hashes ${quote(spec)} ${userAtHost}`]);}
    else if(!hash&&!/[:@]/.test(secret)){
      const authTarget=quote(domain+c.user+':'+secret+'@'+host);
      commands.push(['Impacket PsExec',`impacket-psexec ${authTarget}`]);
      commands.push(['Impacket secretsdump',`impacket-secretsdump ${authTarget}`]);}
    return commands;
  }
  function viewCommands(){const place=el('vaultCommands');if(!place)return;
    const c=V().activeCredential(),commands=cmdList();
    if(!c){place.textContent='Déverrouille et sélectionne un identifiant de ce lab.';return;}
    if(!commands.length){place.textContent='IP manquante, ou hash NTLM mal formé. Vérifie les paramètres du lab.';return;}
    place.innerHTML=commands.map(([name,cmd],i)=>{
      const redacted='Commande préparée pour '+(c.user||'utilisateur')+' @ '+target()+' — secret masqué ; cliquer Copier';
      return `<div class="vault-command"><div><strong>${esc(name)}</strong><code>${esc(redacted)}</code></div><button type="button" class="tinybtn" data-vault-copy="${i}">Copier</button></div>`;
    }).join('');
    if(c.type==='ntlm'&&!strictHash(c.secret)){place.textContent='Hash NTLM invalide (32 caractères hexadécimaux, ou LM:NT).';}
  }
  async function machines(){if(!state.profiles?.length)return;
    try{const ws=await api('workspace/get',{profile_id:state.active});model=ws.machines||[];
      const s=el('vaultMachine');if(!s)return;
      s.innerHTML='<option value="">Profil entier</option>'+model.map(m=>`<option value="${m.id}">${esc(m.alias)} · ${esc(m.ip)}</option>`).join('');
      machineId=null;s.value='';V().setMachine(null);V().updateScreen?.();viewCommands();}
    catch(e){toast('Machines du coffre : '+e.message);}
  }
  function filteredList(){return V().available().filter(allowedForMachine);}
  function viewOptions(){const select=el('vaultSelect');if(!select)return;
    const options=filteredList();
    if(V().activeCredential()&&!options.some(x=>x.id===Number(select.value))){V().select(null);}
    select.innerHTML='<option value="">Aucun identifiant sélectionné</option>'+options.map(r=>`<option value="${r.id}">${esc((r.data.label||r.data.user)+' · '+r.data.service)}</option>`).join('');
    const activeRow=options.find(x=>x.data===V().activeCredential());if(activeRow)select.value=String(activeRow.id);
  }
  function openForm(id){const row=V().available().find(r=>r.id===id);editingId=id||0;
    const d=row?.data||{};
    el('credentialHeading').textContent=row?'Modifier un identifiant':'Ajouter un identifiant';
    for(const [key,field] of [['Label','label'],['User','user'],['Domain','domain'],['Service','service'],['Host','host'],['Secret','secret']])el('cred'+key).value=d[field]||'';
    el('credType').value=d.type||'password';el('credentialOverlay').hidden=false;
  }
  const close=()=>{el('credentialOverlay').hidden=true;el('credSecret').value='';editingId=0;};
  async function onClick(e){const b=e.target.closest('button');if(!b)return;
    try{
      if(b.id==='vaultUnlock'){await V().unlock(el('vaultPass').value);el('vaultPass').value='';viewOptions();viewCommands();toast('Coffre déverrouillé');return;}
      if(b.id==='vaultLock'){V().lock();el('vaultPass').value='';viewCommands();toast('Coffre verrouillé');return;}
      if(b.id==='vaultNew'){openForm(0);return;}
      if(b.id==='vaultEdit'){const item=filteredList().find(r=>r.id===Number(el('vaultSelect').value));if(!item)throw Error('Choisis un identifiant');openForm(item.id);return;}
      if(b.id==='vaultDelete'){const id=Number(el('vaultSelect').value);if(!id)throw Error('Choisis un identifiant');if(!confirm('Supprimer cet identifiant chiffré du lab ?'))return;await V().remove(id);viewOptions();viewCommands();toast('Identifiant supprimé');return;}
      if(b.id==='credentialClose'||b.id==='credentialCancel'){close();return;}
      if(b.dataset.vaultCopy!==undefined){const item=cmdList()[Number(b.dataset.vaultCopy)];if(!item)return;
        if(restricted(item[1]))throw Error('Outil restreint Exam Safe');
        // Browser clipboard only, explicit user click. Never execute any command.
        await navigator.clipboard.writeText(item[1]);toast('Commande copiée — attention au presse-papiers et à l’historique shell');return;}
    }catch(err){toast('Coffre : '+err.message);}
  }
  async function onSubmit(e){if(e.target.id!=='credentialForm')return;e.preventDefault();
    try{const data={machine_id:machineId,label:el('credLabel').value,user:el('credUser').value,domain:el('credDomain').value,service:el('credService').value,host:el('credHost').value||(model.find(m=>m.id===machineId)?.ip||''),type:el('credType').value,secret:el('credSecret').value};
      await V().save(data,editingId);close();viewOptions();viewCommands();toast('Identifiant chiffré et enregistré dans SQLite');}
    catch(err){toast('Coffre : '+err.message);}
  }
  function onChange(e){if(e.target.id==='vaultSelect'){V().select(e.target.value||null);viewCommands();}
    if(e.target.id==='vaultMachine'){machineId=e.target.value?Number(e.target.value):null;V().setMachine(machineId);viewOptions();viewCommands();}}
  // Events are registered once; vault never runs in a background process.
  document.addEventListener('click',onClick);
  document.addEventListener('submit',onSubmit);
  document.addEventListener('change',onChange);
  document.addEventListener('avatar:config-change',viewCommands);
  window.addEventListener('avatar:credential-change',viewCommands);
  window.AvatarVaultUI={onProfileChange:async()=>{await machines();viewOptions();viewCommands();}};
  window.addEventListener('load',()=>machines());
})();
