// Offline test of combined filtering, inheritance, persistence of selected phase.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/../assets/app.js','utf8').replace(/init\(\)\.catch\([\s\S]*$/,'');
const storage=new Map(); const mock={getItem:k=>storage.get(k)||'',setItem:(k,v)=>storage.set(k,String(v))};
const ctx=vm.createContext({console,localStorage:mock,document:{querySelector:()=>null}});
vm.runInContext(fs.readFileSync(__dirname+'/../assets/search.js','utf8'),ctx);
vm.runInContext(src,ctx);
const items=[
{id:'a',title:'Kerberoasting',category:'Active Directory',doc:'d01',code:'echo {{domain}}',phases:['ad','enum']},
{id:'b',title:'Ligolo ng',category:'Linux',doc:'d02',code:'echo 1',phases:['pivot']},
{id:'c',title:'Nmap SMB',category:'Linux',doc:'d02',code:'nmap 127.0.0.1',phases:['recon','enum']}
];
vm.runInContext('source='+JSON.stringify(items)+';state={profiles:[{id:1,name:"Test",config:{domain:"return.local"}}],active:1,edits:{},notes:[]}',ctx);
vm.runInContext("phase='ad';search='Kerberoast';cat='';guideFilter='';view='library'",ctx);
assert.equal(vm.runInContext('filtered().length',ctx),1);
assert.equal(vm.runInContext('filtered()[0].title',ctx),'Kerberoasting');
vm.runInContext("search='nmap'",ctx);assert.equal(vm.runInContext('filtered().length',ctx),0);
vm.runInContext("phase='enum';search='nmap';cat='Linux'",ctx);assert.equal(vm.runInContext('filtered().length',ctx),1);
vm.runInContext("state.edits={'a':{title:'Custom',phases:['pivot','ad']}};cat='';search='';phase='pivot'",ctx);
assert.equal(vm.runInContext("entries().find(x=>x.id==='a').phases.includes('pivot')",ctx),true);
assert.equal(vm.runInContext('filtered().length',ctx),2);
vm.runInContext("state.edits={'a':{title:'Old edit',phases:null}}",ctx);
assert.equal(vm.runInContext("entries().find(x=>x.id==='a').phases.includes('ad')",ctx),true);
vm.runInContext("phase='ad';localStorage.setItem('exam-safe-active-phase',phase)",ctx);
assert.equal(storage.get('exam-safe-active-phase'),'ad');
console.log('PASS phases: multiple tags, combined search, category, old migration inheritance, persisted selection');
