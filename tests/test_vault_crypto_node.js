// Real AES-256-GCM/PBKDF2 using Node WebCrypto + real local Python backend.
// No shell commands from catalogue are run. Harmless synthetic secret only.
'use strict';
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const V=require('../assets/vault.js');
const origin=process.env.AVATAR_TEST_URL;
if(!origin)throw Error('AVATAR_TEST_URL missing');
const native=globalThis.fetch;
globalThis.fetch=(path,options)=>native(origin+path,options);
globalThis.document={getElementById:()=>null};
globalThis.addEventListener=()=>{};
(async()=>{
 const res=await fetch('/api/bootstrap');const data=await res.json(),p=data.active;
 const pass='long harmless test phrase '+Date.now();
 await V.sync(p);await V.unlock(pass);
 const secret='p@ss test $`x!';
 await V.save({label:'synthetic',user:'test-user',domain:'lab.example',service:'winrm',secret,type:'password',machine_id:null});
 const active=V.activeCredential();assert.equal(active.secret,secret);assert.equal(active.user,'test-user');
 const exported=await (await fetch('/api/export')).text();assert(!exported.includes(secret));assert(!exported.includes('vault_credentials'));
 const dbResponse=await (await fetch('/api/vault/list',{method:'POST',headers:{'Content-Type':'application/json','X-Exam-Safe':'local'},body:JSON.stringify({profile_id:p})})).text();
 assert(!dbResponse.includes(secret));assert(!dbResponse.includes('test-user'));
 V.lock();assert.equal(V.activeCredential(),null);
 await assert.rejects(V.unlock('incorrect phrase 12345'),/incorrecte/);
 await V.unlock(pass);const creds=V.available();assert.equal(creds.length,1);V.select(creds[0].id);assert.equal(V.activeCredential().secret,secret);
 // Profile B cannot access profile A ciphertext through scoped endpoint.
 const b=await (await fetch('/api/profile/save',{method:'POST',headers:{'Content-Type':'application/json','X-Exam-Safe':'local'},body:JSON.stringify({name:'Other Lab',config:{ip:'192.0.2.40'}})})).json();
 await V.sync(b.id);assert.equal(V.activeCredential(),null);assert.equal(V.available().length,0);
 console.log('PASS real WebCrypto + encrypted SQLite + lock/unlock + isolation + export excludes secrets');
})().catch(e=>{console.error(e);process.exitCode=1;});
