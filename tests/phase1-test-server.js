'use strict';
const http=require('http'),fs=require('fs'),path=require('path');
process.env.ANTHROPIC_API_KEY='BROWSER_TEST_SECRET';
process.env.LEVORA_AI_MODEL='claude-sonnet-5-6';
const handler=require('../api/levora-ai.js');
let seq=0;
const realFetch=global.fetch;
global.fetch=async(url,opt)=>{
  if(String(url).startsWith('https://api.anthropic.com/')){
    const b=JSON.parse(opt.body),prompt=b.messages[0].content,m=prompt.match(/Write exactly (\d+) English MCQs/),n=m?+m[1]:1;
    const qs=Array.from({length:n},(_,i)=>{const z=++seq;return{q:`Browser generated ${z}: Which statement follows from the lecture excerpt?`,o:[`supported ${z} A`,`supported ${z} B`,`supported ${z} C`,`supported ${z} D`],a:i%4,ex:'شرح عربي من النص',mx:'خطأ شائع'};});
    return {ok:true,status:200,json:async()=>({stop_reason:'end_turn',content:[{type:'text',text:JSON.stringify(qs)}],usage:{input_tokens:200,output_tokens:300}})};
  }
  return realFetch(url,opt);
};
const root=path.resolve(__dirname,'..');
const files={
 '/':path.join(root,'pwa/index.html'),'/index.html':path.join(root,'pwa/index.html'),'/artifact.html':path.join(root,'levora.html'),'/old.html':path.join(root,'previous-versions/levora-before-phase1-ai-repair.html'),
 '/manifest.json':path.join(root,'pwa/manifest.json'),'/sw.js':path.join(root,'pwa/sw.js'),'/icon-192.png':path.join(root,'pwa/icon-192.png'),'/icon-512.png':path.join(root,'pwa/icon-512.png'),'/icon-maskable-512.png':path.join(root,'pwa/icon-maskable-512.png')
};
function type(f){return f.endsWith('.html')?'text/html; charset=utf-8':f.endsWith('.js')?'application/javascript':f.endsWith('.json')?'application/json':f.endsWith('.png')?'image/png':'application/octet-stream'}
const srv=http.createServer((req,res)=>{
 if(req.url==='/api/levora-ai'){
   let raw='';req.on('data',d=>raw+=d);req.on('end',()=>{try{req.body=raw?JSON.parse(raw):null}catch(e){req.body=null}handler(req,res)});return;
 }
 const f=files[req.url.split('?')[0]];if(!f){res.statusCode=404;return res.end('not found')}
 res.statusCode=200;res.setHeader('content-type',type(f));res.end(fs.readFileSync(f));
});
const port=Number(process.argv[2]||8877);srv.listen(port,'127.0.0.1',()=>console.log('READY '+port));
process.on('SIGTERM',()=>srv.close(()=>process.exit(0)));
