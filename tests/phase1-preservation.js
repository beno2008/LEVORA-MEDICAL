const fs=require('fs'),vm=require('vm');
function appScript(file){const h=fs.readFileSync(file,'utf8');return h.match(/<script>([\s\S]*?)<\/script>/)[1].replace(/boot\(\);\s*$/,'')}
const oldSrc=appScript(__dirname+'/../previous-versions/levora-before-phase1-ai-repair.html');
const newSrc=appScript(__dirname+'/../levora.html');
const store={};
function context(src){
 const els={};const c={console,Date,Math,JSON,String,Number,Array,Object,Set,Map,RegExp,Error,Promise,setTimeout,clearTimeout,setInterval:()=>{},addEventListener:()=>{},scrollTo:()=>{},matchMedia:()=>({matches:false}),navigator:{onLine:true},indexedDB:{},AbortController,Blob:function(){},URL:{createObjectURL:()=>''},localStorage:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=String(v),removeItem:k=>delete store[k]},document:{getElementById:i=>els[i]||(els[i]={innerHTML:'',value:'',checked:false}),querySelectorAll:()=>[],querySelector:()=>null,createElement:()=>({click(){},remove(){}}),body:{appendChild(){}}}};c.globalThis=c;vm.createContext(c);vm.runInContext(src,c);c.putState=()=>{};c.bk=async()=>{};c.bkRaw=async()=>{};c.bkMerge=async()=>{};return c;
}
let fail=0;const T=(n,c,x='')=>{console.log((c?'PASS ':'FAIL ')+n+(c?'':(' — '+JSON.stringify(x))));if(!c)fail++};
const a=context(oldSrc);vm.runInContext('load();fin();',a);
vm.runInContext(`S.name='PRESERVE_ME';S.tx.push({id:'p_tx',l:'preserve tx',x:7,st:'claimed',k:'preserve:test',at:'2026-12-22 12:00'});S.qz.push({id:'p_q',s:'his',t:'preserve quiz',sc:3,n:4,k:'check',at:'2026-12-22 12:00',lid:'his2',b:[{q:'saved?',o:['a','b','c','d'],a:0,ex:'e',mx:'m'}],an:[1]});lec('his2').f=[{n:'keep.txt',z:100,c:500,t:'preserved lecture text '.repeat(25),bad:[]}];S.ach.push({id:'p_a',k:'custom-preserve',l:'custom achievement',at:'2026-12-22 12:00'});S.boss.push({id:'p_b',t:'boss preserve',d:'n',sc:2,n:3,x:0,at:'2026-12-22 12:00'});sv();`,a);
const before=vm.runInContext(`({name:S.name,xp:xp(),v:S.v,tx:S.tx.map(x=>x.id),qz:S.qz.map(x=>x.id),ach:S.ach.map(x=>x.id),boss:S.boss.map(x=>x.id),lectures:S.lectures.map(x=>x.id),file:lec('his2').f[0].t,quizBank:S.qz.find(x=>x.id=='p_q').b[0].q})`,a);
const b=context(newSrc);vm.runInContext('load();fin();',b);
const after=vm.runInContext(`({name:S.name,xp:xp(),v:S.v,tx:S.tx.map(x=>x.id),qz:S.qz.map(x=>x.id),ach:S.ach.map(x=>x.id),boss:S.boss.map(x=>x.id),lectures:S.lectures.map(x=>x.id),file:lec('his2').f[0].t,quizBank:S.qz.find(x=>x.id=='p_q').b[0].q})`,b);
T('pre-Phase-1 state loads unchanged in Phase-1 build',JSON.stringify(before)===JSON.stringify(after),{before,after});
T('persistent schema remains v3',after.v===3,after.v);
T('custom XP/quiz/boss/achievement/lecture text preserved',after.xp===before.xp&&after.tx.includes('p_tx')&&after.qz.includes('p_q')&&after.boss.includes('p_b')&&after.ach.includes('p_a')&&after.file.startsWith('preserved')&&after.quizBank==='saved?',after);
T('new build accepts preserved save as valid',vm.runInContext("ok(S)===''",b));
process.exitCode=fail?1:0;
