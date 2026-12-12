'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const catalog=JSON.parse(fs.readFileSync('assets/catalog.json','utf8'));
const context={localStorage:{getItem:()=>null,setItem:()=>{}},console};
vm.createContext(context);
vm.runInContext(fs.readFileSync('assets/methodology.js','utf8')+'\nthis.M=AvatarMethod;',context);
const M=context.M;
assert.strictEqual(catalog.entries.length,3091);
const tally={};
for(const e of catalog.entries){
 const stage=M.stageOf(e);
 assert(M.STAGES.some(x=>x[0]===stage),'Étape inconnue '+e.id);
 tally[stage]=(tally[stage]||0)+1;
 const steps=M.checklist(e);const ids=steps.map(x=>x[0]);
 assert(ids.length>=7,'Checklist incomplète : '+e.id);
 assert.strictEqual(new Set(ids).size,ids.length,'IDs de checklist dupliqués : '+e.id);
 for(const [id,label] of steps)assert(label&&id,'Étape vide');
}
const sorted=M.ordered(catalog.entries),order=Object.fromEntries(M.STAGES.map((s,i)=>[s[0],i]));
for(let i=1;i<sorted.length;i++)assert(order[M.stageOf(sorted[i])]>=order[M.stageOf(sorted[i-1])]);
console.log('PASS méthodologie : 3091 fiches indexées, étapes classées, checklists cohérentes, total=',JSON.stringify(tally));
