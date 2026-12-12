'use strict';
/* Shared offline, deterministic catalogue index. No network calls, AI, or shell execution. */
(function(root){
  const normalize=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  const alias={
    exploit:['exploitation','acces initial','initial access','evil winrm','evil-winrm','psexec','secretsdump','netexec','nxc'],
    exploitation:['exploit','evil-winrm','psexec','acces initial'],
    evilwinrm:['evil-winrm-py','evil-winrm','winrm','5985'],
    winrm:['evil-winrm-py','evil-winrm','5985','5986'],
    smb:['445','smbclient','netexec','nxc','crackmapexec'],
    ldap:['389','636','ldapsearch','windapsearch','active directory'],
    kerberoast:['kerberoasting','getuserspns','impacket-getuserspns'],
    pivot:['pivoting','chisel','ligolo','tunnel','ssh'],
    privesc:['privilege escalation','privilege escalation linux','winpeas','linpeas','sebackupprivilege'],
    nmap:['reconnaissance','scan ports'],
    impacket:['impacket-psexec','impacket-secretsdump','impacket-getnpusers'],
    credentials:['identifiants','mots de passe','hash ntlm','winrm','nxc'],
    enumeration:['enumeration','enum4linux','nmap','ldap','smb']
  };
  const extra=e=>{
    const c=normalize([e.title,e.code,e.subcategory,e.category,e.section,e.tags?.join(' ')].join(' '));
    let out='';
    if(/evil winrm|evilwinrm/.test(c))out+=' exploit exploitation initial access winrm '; 
    if(/impacket psexec|psexec/.test(c))out+=' exploit exploitation lateral movement '; 
    if(/netexec|nxc|crackmapexec/.test(c))out+=' exploit exploitation enumeration smb winrm '; 
    if(/secretsdump/.test(c))out+=' exploit exploitation credential dump active directory ';
    return out;
  };
  const memo=new Map();
  const doc=e=>{
    const cached=memo.get(e.id);
    if(cached&&cached.code===e.code&&cached.title===e.title&&cached.description===e.description&&cached.phases===JSON.stringify(e.phases))return cached.value;
    const value=normalize([e.title,e.category,e.subcategory,e.section,e.description,e.code,e.source,e.doc, ...(e.tags||[]),...(e.phases||[])].join(' '))+extra(e);
    if(memo.size>6000)memo.clear();
    memo.set(e.id,{code:e.code,title:e.title,description:e.description,phases:JSON.stringify(e.phases),value});return value;
  };
  function search(entries,q){
    const terms=normalize(q).split(' ').filter(Boolean);
    if(!terms.length)return entries.slice();
    return entries.map((e,index)=>{
      const hay=doc(e),head=normalize([e.title,e.tags?.join(' '),e.subcategory].join(' '));
      let score=0;
      for(const term of terms){
        const alts=[term,...(alias[term]||[]).map(normalize)];
        const hit=alts.some(t=>hay.includes(t));
        if(!hit)return null;
        score+=head.includes(term)?12:hay.includes(term)?5:2;
        if(normalize(e.title).startsWith(term))score+=12;
        if(term==='exploit'&&/evil[ -]winrm|psexec/.test(normalize(e.title)))score+=30;
      }
      return {e,index,score};
    }).filter(Boolean).sort((a,b)=>b.score-a.score||a.index-b.index).map(x=>x.e);
  }
  const api={normalize,search};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  root.AvatarSearch=api;
})(typeof window!=='undefined'?window:globalThis);
