'use strict';
const assert=require('assert'),catalog=require('../assets/catalog.json'),G=require('../assets/avatar-guides.js');
const F=require('fs'),VM=require('vm');
const c={localStorage:{getItem:()=>null,setItem:()=>{}},console,AvatarGuide:G};VM.createContext(c);VM.runInContext(F.readFileSync('assets/methodology.js','utf8')+'\nthis.method=AvatarMethod;',c);const M=c.method;
assert.strictEqual(catalog.entries.length,3091);
let windows=0,linux=0,metadata=0;for(const e of catalog.entries){const d=G.describe(e);assert(d.goal&&d.when&&d.prereq&&d.interpret&&d.next&&d.alternatives,e.id);assert(G.group(e));assert(G.platform(e));metadata++;if(e.category==='Privilege Escalation'){const p=G.platform(e);if(p==='Windows')windows++;else if(p==='Linux')linux++;else throw Error('PrivEsc sans OS: '+e.id);}}
assert.strictEqual(windows,42);assert.strictEqual(linux,34);
const cfg={toolroot:'/home/kali/Desktop/script'};
assert(G.resolvePaths('scp ~/Desktop/script/windows/powershell/powersploit/Privesc/PowerUp.ps1',cfg).includes('/home/kali/Desktop/script/PowerSploit/Privesc/PowerUp.ps1'));
assert(G.resolvePaths('{{tool.linpeas}}',cfg)==='/home/kali/Desktop/script/linux/enumeration/linpeas.sh');
assert.strictEqual(G.examples(cfg).length,15);
assert(G.pathsHtml(cfg).includes('PowerSploit'));
for(const id of ['d07:pre2','d07:pre43','d07:pre46'])assert(M.stageOf(catalog.entries.find(e=>e.id===id)));
assert(M.ordered(catalog.entries).length===3091);
console.log('PASS 3091 guides documentaires; PrivEsc 42 Windows + 34 Linux; paths Kali et transferts en lecture seule');
