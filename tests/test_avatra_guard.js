'use strict';
// Tests the same first-party, real JS functions used by the UI. No external/network calls.
const assert=require('assert'),fs=require('fs'),vm=require('vm'),path=require('path');
const root=path.resolve(__dirname,'..');
const main=fs.readFileSync(path.join(root,'assets/app.js'),'utf8').replace(/init\(\)\.catch\([\s\S]*$/,'');
const ctx=vm.createContext({console,localStorage:{getItem:()=>null,setItem:()=>{}},document:{querySelector:()=>null}});
vm.runInContext(main,ctx);
const mission=fs.readFileSync(path.join(root,'assets/mission.js'),'utf8');
const danger=mission.match(/function danger\(cmd\)\{[^\n]+\}/)?.[0];
assert(danger,'Mission guard not found');
const m=vm.createContext({});vm.runInContext(danger,m);
const blocked=[
 'sqlmap -u http://example.test',
 'sudo sqlmap --help',
 'python3 -m sqlmap -u http://example.test',
 'python3 /usr/share/sqlmap/sqlmap.py -u http://example.test',
 '/usr/bin/sqlmap --help',
 'sudo env sqlninja -m t',
 'gvm-cli --help',
 'nessuscli --version',
 'echo before && browser_autopwn',
];
for(const s of blocked){
 assert(vm.runInContext(`restricted(${JSON.stringify(s)})`,ctx),`Main allowed: ${s}`);
 assert(vm.runInContext(`danger(${JSON.stringify(s)})`,m),`Mission allowed: ${s}`);
}
for(const s of ['nmap -sC -sV {{ip}}','impacket-GetUserSPNs -h','curl -I http://example.test','bloodhound-ce-python --help']){
 assert(!vm.runInContext(`restricted(${JSON.stringify(s)})`,ctx),`Main false positive: ${s}`);
 assert(!vm.runInContext(`danger(${JSON.stringify(s)})`,m),`Mission false positive: ${s}`);
}
vm.runInContext("state={profiles:[{id:1,name:'Return',config:{ip:'10.129.95.241',domain:'return.local',kali:'10.10.16.25'}},{id:2,name:'Sauna',config:{ip:'10.129.95.180',domain:'egotistical-bank.local',kali:'192.0.2.15'}}],active:1,notes:[],edits:{}}",ctx);
assert.equal(vm.runInContext("interp('nmap -sV -sC {{ip}}')",ctx).result,'nmap -sV -sC 10.129.95.241');
vm.runInContext('state.active=2',ctx);
assert.equal(vm.runInContext("interp('nmap -sV -sC $TARGET')",ctx).result,'nmap -sV -sC 10.129.95.180');
vm.runInContext("state.profiles[1].config.ip=''",ctx);
assert.equal(vm.runInContext("interp('nmap $ip')",ctx).ready,false);
console.log('PASS: DESK Avatra v2 compliance guards and profile/variable regression');
