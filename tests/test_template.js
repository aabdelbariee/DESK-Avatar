// Pure JavaScript smoke tests, no browser, no remote networking.
const fs=require('fs'), vm=require('vm'), assert=require('assert');
const source=fs.readFileSync(__dirname+'/../assets/app.js','utf8').replace(/init\(\)\.catch\([\s\S]*$/,'');
const ctx=vm.createContext({console,localStorage:{getItem:()=>null,setItem:()=>{}},document:{querySelector:()=>null}});
vm.runInContext(source,ctx);
vm.runInContext("state={profiles:[{id:1,name:'Return',config:{ip:'10.129.95.241',kali:'192.168.45.208',domain:'return.local',user:'bob'}},{id:2,name:'Sauna',config:{ip:'10.129.95.180',kali:'10.10.16.25',domain:'egotistical-bank.local',user:'fred'}}],active:1,edits:{},notes:[]}",ctx);
let a=vm.runInContext("interp('nmap -sV -sC $ip')",ctx);assert.equal(a.result,'nmap -sV -sC 10.129.95.241');assert.equal(a.ready,true);
a=vm.runInContext("interp('impacket-GetUserSPNs \\\"$domain/$user:$password\\\"')",ctx);assert.equal(a.ready,false);assert(a.missing.join().includes('password'));
vm.runInContext('state.active=2',ctx);a=vm.runInContext("interp('nmap -sV -sC {{ip}}')",ctx);assert.equal(a.result,'nmap -sV -sC 10.129.95.180');
vm.runInContext("state.profiles[1].config.ip=''",ctx);a=vm.runInContext("interp('nmap $TARGET')",ctx);assert.equal(a.ready,false);
assert.equal(vm.runInContext("restricted('sqlmap -u http://127.0.0.1')",ctx),true);
assert.equal(vm.runInContext("restricted('nmap -sV 127.0.0.1')",ctx),false);
// Protection contre les IP codées en dur dans des exports de vieux labs.
vm.runInContext("state.active=1",ctx);
let fixed=vm.runInContext("interp(\"export IP='10.10.10.10'\\nnmap -sV -sC $IP\")",ctx);
assert.equal(fixed.ready,true);
assert(fixed.result.includes("export IP='10.129.95.241'"));

console.log('PASS: interpolation, missing secrets, isolated profiles, OSCP copy guard');
