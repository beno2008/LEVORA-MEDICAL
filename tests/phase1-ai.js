const fs = require('fs');
const vm = require('vm');

const html = fs.readFileSync(__dirname + '/../levora.html', 'utf8');
let src = html.match(/<script>([\s\S]*?)<\/script>/)[1].replace(/boot\(\);\s*$/, '');

function qset(prompt, label, state) {
  const m = prompt.match(/Write exactly (\d+) English MCQs/);
  const n = m ? Number(m[1]) : 1;
  const lecture = (prompt.match(/<lecture>\s*([\s\S]*?)\s*<\/lecture>/) || [,'lecture'])[1];
  const topic = (lecture.match(/[A-Za-z]{5,}/) || ['lecture'])[0];
  return Array.from({length:n}, (_,i) => {
    const id = ++state.seq;
    return {q:`${label}-${id}: Which statement about ${topic} is supported by the excerpt?`,o:[`${topic} statement ${id}A`,`${topic} statement ${id}B`,`${topic} statement ${id}C`,`${topic} statement ${id}D`],a:i%4,ex:'شرح عربي مبني على النص',mx:'توضيح الخطأ الشائع'};
  });
}

function baseContext() {
  const store = {}, els = {};
  const ctx = {
    console, setTimeout, clearTimeout, Promise, Date, Math, JSON, String, Number, Array, Object, Set, Map, RegExp, Error,
    AbortController,
    localStorage:{getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=String(v)},removeItem:k=>{delete store[k]}},
    document:{getElementById:i=>els[i]||(els[i]={innerHTML:'',value:'',checked:false}),querySelectorAll:()=>[],querySelector:()=>null,body:{appendChild(){}} ,createElement:()=>({click(){},remove(){}})},
    navigator:{onLine:true}, matchMedia:()=>({matches:false}), addEventListener:()=>{}, scrollTo:()=>{}, setInterval:()=>{},
    indexedDB:{}, Blob:function(){}, URL:{createObjectURL:()=>''}
  };
  ctx.globalThis = ctx;
  return ctx;
}

async function setup(mode) {
  const ctx = baseContext();
  const state = {seq:0,jsonCalls:0,textCalls:0,fetchCalls:0};
  if (mode === 'artifact') {
    const sm = async prompt => { state.textCalls++; return {text:JSON.stringify(qset(prompt,'artifact',state))}; };
    sm.json = async prompt => { state.jsonCalls++; throw new Error('simulated sample.json format failure'); };
    ctx.claude = {use: async name => name==='sample'?sm:null};
  } else {
    ctx.fetch = async (url, opts) => {
      state.fetchCalls++;
      if (url !== '/api/levora-ai') throw new Error('wrong endpoint '+url);
      if (opts.credentials !== 'same-origin') throw new Error('credentials mode changed');
      const body = JSON.parse(opts.body);
      return {ok:true,status:200,json:async()=>({result:qset(body.prompt,'standalone',state),provider:'anthropic',model:'test-model'})};
    };
  }
  vm.createContext(ctx); vm.runInContext(src, ctx);
  ctx.putState=()=>{}; ctx.bk=async()=>{}; ctx.bkRaw=async()=>{}; ctx.bkMerge=async()=>{};
  vm.runInContext('S=mig(seed());fin();',ctx);
  vm.runInContext(`lec('his2').f=[{n:'muscle.txt',z:1000,c:3000,t:'Skeletal muscle fibers contract using actin and myosin. Sarcomeres contain organized contractile proteins. '.repeat(25),bad:[]}];lec('emb4').f=[{n:'twin.txt',z:1000,c:3000,t:'Twin pregnancy may be monozygotic or dizygotic. Timing of embryo splitting affects chorionicity. '.repeat(25),bad:[]}];`,ctx);
  return {ctx,state};
}

async function oneMode(mode) {
  const {ctx,state}=await setup(mode); const out=[];
  async function test(name, expr, kind, lids, opt) {
    ctx.view = kind==='review'?'rev':kind==='boss'?'boss':'arena';
    await ctx.runGen(kind,lids,opt||{});
    const got = vm.runInContext(expr,ctx); out.push([name,got]);
  }
  await test('Mini Quiz exact 10','Q&&Q.kind==="mini"&&Q.qs.length===10','mini',['his2'],{z:false});
  await test('Hard Mode exact 20','Q&&Q.kind==="hard"&&Q.qs.length===20','hard',['his2'],{z:false});
  await test('Review exact 10','Q&&Q.kind==="review"&&Q.qs.length===10','review',['his2'],{});
  await test('Boss Normal exact 20','Q&&Q.kind==="boss"&&Q.d==="n"&&Q.qs.length===20','boss',['his2','emb4'],{d:'n'});
  await test('Boss Hard exact 30','Q&&Q.d==="h"&&Q.qs.length===30','boss',['his2','emb4'],{d:'h'});
  await test('Boss Legendary exact 40','Q&&Q.d==="l"&&Q.qs.length===40','boss',['his2','emb4'],{d:'l'});
  out.push(['generation alone does not change XP/transactions',vm.runInContext('xp()===884&&S.tx.length===9',ctx)]);
  out.push(['all generated questions validate',vm.runInContext('Q.qs.every(q=>q.o.length===4&&Number.isInteger(q.a)&&q.a>=0&&q.a<4)',ctx)]);
  if(mode==='artifact') out.push(['Artifact keeps sample.json and uses text fallback on failure',state.jsonCalls>0&&state.textCalls>0&&state.fetchCalls===0]);
  else out.push(['Standalone uses secure same-origin backend only',state.fetchCalls>0]);
  return {out,state};
}

(async()=>{
  let failed=0;
  for(const mode of ['artifact','standalone']){
    const r=await oneMode(mode); console.log(`=== ${mode.toUpperCase()} PROVIDER SIMULATION ===`);
    for(const [n,ok] of r.out){console.log((ok?'PASS ':'FAIL ')+n);if(!ok)failed++;}
    console.log('provider calls',JSON.stringify(r.state));
  }
  process.exitCode=failed?1:0;
})().catch(e=>{console.error(e);process.exit(1)});
