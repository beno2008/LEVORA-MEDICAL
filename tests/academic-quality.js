'use strict';
const fs=require('fs'),vm=require('vm');
const html=fs.readFileSync(__dirname+'/../levora.html','utf8');
let src=html.match(/<script>\s*(const K='levora_v1'[\s\S]*?)<\/script>/)[1].replace(/boot\(\);\s*$/,'');
const ctx={console,setTimeout,clearTimeout,Promise,Date,Math,JSON,String,Number,Array,Object,Set,Map,RegExp,Error,AbortController,
 localStorage:{getItem:()=>null,setItem(){},removeItem(){}},document:{getElementById:()=>({innerHTML:'',value:'',checked:false}),querySelectorAll:()=>[],querySelector:()=>null,body:{appendChild(){}},createElement:()=>({})},navigator:{onLine:true},matchMedia:()=>({matches:false}),addEventListener(){},scrollTo(){},setInterval(){},indexedDB:{},Blob:function(){},URL:{createObjectURL:()=>''}};
ctx.globalThis=ctx;vm.createContext(ctx);vm.runInContext(src,ctx);
let fail=0;const T=(name,ok)=>{console.log((ok?'PASS ':'FAIL ')+name);if(!ok)fail++};
T('existing mode mapping: Mini -> Medium',ctx.qDifficulty('mini',{})==='Medium');
T('existing mode mapping: Review -> Medium',ctx.qDifficulty('review',{})==='Medium');
T('existing mode mapping: Hard -> Hard',ctx.qDifficulty('hard',{})==='Hard');
T('existing Boss Normal -> Medium',ctx.qDifficulty('boss',{d:'n'})==='Medium');
T('existing Boss Hard -> Hard',ctx.qDifficulty('boss',{d:'h'})==='Hard');
T('existing Boss Legendary -> Expert',ctx.qDifficulty('boss',{d:'l'})==='Expert');
for(const level of ['Easy','Medium','Hard','Expert']){
  const plan=ctx.cognitivePlan(level,10),set=new Set(plan);
  T(level+' blueprint covers all five cognitive domains',plan.length===10&&['Knowledge/Recall','Conceptual Understanding','Application','Analysis/Relationships','Scientific Reasoning'].every(x=>set.has(x)));
}
const p=ctx.qp('hard',5,'Actin and myosin interact during skeletal muscle contraction.',{},0,ctx.cognitivePlan('Hard',5),['Old question stem']);
T('prompt grounds every answer in lecture excerpt',/Use ONLY the lecture excerpt/.test(p)&&/never introduce outside scientific, clinical, diagnostic, treatment, or numerical facts/.test(p));
T('cognitive targets include operational definitions',/Scientific Reasoning — use evidence/.test(p)&&/Application — apply the excerpt/.test(p));
T('prompt requires plausible challenging distractors',/Distractors must be plausible, relevant/.test(p)&&/obviously irrelevant distractors/.test(p));
T('prompt forbids repeated facts',/Do not test the same fact or learning objective repeatedly/.test(p)&&/Old question stem/.test(p));
T('prompt supports scenario/clinical-style questions only when grounded',/clinical-style scenario ONLY when it can be solved entirely from the excerpt/.test(p));
T('Hard difficulty is cognitive rather than confusing wording',/Difficulty must come from cognition/.test(p)||/multi-step reasoning/.test(p));
T('prompt requires one unambiguous correct answer',/exactly ONE unambiguously correct answer/.test(p));
T('prompt requires explanations for every incorrect option',/why EACH of the three incorrect option texts is wrong/.test(p));
T('prompt preserves scientific accuracy and clarity',/Preserve scientific accuracy/.test(p)&&/Do not sacrifice clarity or accuracy/.test(p));
const valid=[{q:'Which statement is supported?',o:['a','b','c','d'],a:0,ex:'صحيح لأنه مدعوم',mx:'b خطأ؛ c خطأ؛ d خطأ'}];
const emptyEx=[{q:'Which statement is supported?',o:['a','b','c','d'],a:0,ex:'',mx:'wrong'}];
T('normalizer accepts structurally valid explained question',ctx.normQuestions(valid).length===1);
T('normalizer rejects questions missing explanations',ctx.normQuestions(emptyEx).length===0);
process.exitCode=fail?1:0;
