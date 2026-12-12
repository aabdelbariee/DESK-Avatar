'use strict';
/* Browser-side AES-GCM vault. Server stores only ciphertext; key remains in memory. */
(function(root){
  const api=(path,body)=>fetch('/api/vault/'+path,{method:'POST',headers:{'Content-Type':'application/json','X-Exam-Safe':'local'},body:JSON.stringify(body)})
    .then(async r=>{let j=await r.json();if(!r.ok)throw Error(j.error||'Coffre indisponible');return j;});
  const enc=new TextEncoder(),dec=new TextDecoder();
  const b64=bytes=>btoa(String.fromCharCode(...bytes));
  const un64=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
  let pid=null,key=null,items=[],active=null,meta=null,selectedId=null,currentMachine=null;
  const aad=p=>enc.encode('DESK-AVATAR-VAULT-V1:'+p);
  async function derive(pass,salt){const source=await crypto.subtle.importKey('raw',enc.encode(pass),'PBKDF2',false,['deriveKey']);
    return crypto.subtle.deriveKey({name:'PBKDF2',salt:un64(salt),iterations:320000,hash:'SHA-256'},source,{name:'AES-GCM',length:256},false,['encrypt','decrypt']);}
  async function encrypt(payload){const iv=crypto.getRandomValues(new Uint8Array(12));const cipher=await crypto.subtle.encrypt({name:'AES-GCM',iv,additionalData:aad(pid)},key,enc.encode(JSON.stringify(payload)));
    return {iv:b64(iv),ciphertext:b64(new Uint8Array(cipher))};}
  async function decrypt(row){const plain=await crypto.subtle.decrypt({name:'AES-GCM',iv:un64(row.iv),additionalData:aad(pid)},key,un64(row.ciphertext));return JSON.parse(dec.decode(plain));}
  function lock(){key=null;items=[];active=null;selectedId=null;updateScreen();}
  async function sync(p){if(pid!==p){lock();pid=p;currentMachine=null;}const data=await api('list',{profile_id:p});meta=data.meta;
    if(key){try{items=await Promise.all(data.credentials.map(async r=>({...r,data:await decrypt(r)})));}catch(e){lock();}}
    if(key&&selectedId){const found=items.find(x=>x.id===selectedId);active=(found&&(found.data.machine_id===null||found.data.machine_id===currentMachine))?found.data:null;if(!active)selectedId=null;}
    updateScreen();return data;}
  async function unlock(pass){if(!pid)throw Error('Sélectionne un profil');if(!pass||pass.length<12)throw Error('Phrase maîtresse : au moins 12 caractères');
    if(!meta){const salt=b64(crypto.getRandomValues(new Uint8Array(16)));key=await derive(pass,salt);const pair=await encrypt({marker:'DESK-AVATAR-VAULT-V1',profile_id:pid});
      await api('init',{profile_id:pid,salt,verify_iv:pair.iv,verify_cipher:pair.ciphertext});}
    else {const possible=await derive(pass,meta.salt),before=key;key=possible;
      try{const verify=await decrypt({iv:meta.verify_iv,ciphertext:meta.verify_cipher});
        if(verify.marker!=='DESK-AVATAR-VAULT-V1'||verify.profile_id!==pid)throw Error('Vérification impossible');}
      catch(e){key=before;throw Error('Phrase maîtresse incorrecte ou coffre corrompu');}}
    await sync(pid);return true;
  }
  function activeCredential(){return active;}
  function visible(){return !!key;}
  async function save(payload,id=0){if(!key)throw Error('Déverrouille le coffre');
    const targetId=payload.machine_id?Number(payload.machine_id):null;
    const clean={label:String(payload.label||'').slice(0,100),user:String(payload.user||'').slice(0,255),domain:String(payload.domain||'').slice(0,255),service:String(payload.service||'').slice(0,100),host:String(payload.host||'').slice(0,255),type:payload.type==='ntlm'?'ntlm':'password',secret:String(payload.secret||''),machine_id:targetId};
    if(!clean.user||!clean.secret)throw Error('Utilisateur et secret requis');
    const cipher=await encrypt(clean);const saved=await api('save',{profile_id:pid,id,machine_id:targetId,...cipher});await sync(pid);select(saved.id);return saved;
  }
  async function remove(id){if(!key)throw Error('Coffre verrouillé');await api('delete',{profile_id:pid,id});await sync(pid);if(selectedId===id)select(null);}
  function select(id){selectedId=id===null?null:Number(id);const found=items.find(x=>x.id===selectedId);active=(found&&(found.data.machine_id===null||found.data.machine_id===currentMachine))?found.data:null;updateScreen();root.dispatchEvent?.(new Event('avatar:credential-change'));}
  function available(){return items.slice();}
  function setMachine(id){currentMachine=id?Number(id):null;selectedId=null;active=null;updateScreen();root.dispatchEvent?.(new Event('avatar:credential-change'));}
  function updateScreen(){
    const info=document.getElementById('vaultState');if(info)info.textContent=key?'Déverrouillé en mémoire (AES-256-GCM)':'Verrouillé — aucun secret affiché';
    const unlockBox=document.getElementById('vaultUnlockBox');if(unlockBox)unlockBox.hidden=!!key;
    const controls=document.getElementById('vaultControls');if(controls)controls.hidden=!key;
    const selectEl=document.getElementById('vaultSelect');if(selectEl){selectEl.innerHTML='<option value="">Aucun identifiant sélectionné</option>'+items.map(r=>{
      const d=r.data;return '<option value="'+r.id+'" '+(selectedId===r.id?'selected':'')+'>'+escapeHTML((d.label||d.user)+' · '+(d.service||'')+' · '+(d.machine_id||'profil'))+'</option>';}).join('');}
    const count=document.getElementById('vaultCount');if(count)count.textContent=key?items.length+' identifiant(s) déchiffré(s) dans la session':'Secrets chiffrés sur disque';
  }
  const escapeHTML=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const vault={sync,unlock,lock,save,remove,select,activeCredential,available,visible,getProfile:()=>pid,setMachine};
  if(typeof module!=='undefined'&&module.exports)module.exports=vault;
  root.AvatarVault=vault;
})(typeof window!=='undefined'?window:globalThis);
