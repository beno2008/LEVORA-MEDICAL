const path=require('path');
const handler=require(path.join(__dirname,'../api/levora-ai.js'));

function resObj(){return {statusCode:0,headers:{},body:'',setHeader(k,v){this.headers[k.toLowerCase()]=v},end(v){this.body=v||''}}}
async function call(req){const res=resObj();await handler(req,res);return {status:res.statusCode,headers:res.headers,body:JSON.parse(res.body||'{}')}}
let seq=0;
function questions(n=2){return Array.from({length:n},(_,i)=>({q:`Generated question ${++seq}?`,o:['one','two','three','four'],a:i%4,ex:'شرح',mx:'خطأ'}))}

(async()=>{
 let fail=0;const T=(n,c)=>{console.log((c?'PASS ':'FAIL ')+n);if(!c)fail++};
 process.env.ANTHROPIC_API_KEY='TEST_SECRET_DO_NOT_SHIP';
 let captured=null;
 global.fetch=async(url,opt)=>{captured={url,opt,body:JSON.parse(opt.body)};return {ok:true,status:200,json:async()=>({stop_reason:'end_turn',content:[{type:'text',text:JSON.stringify(questions(2))}],usage:{input_tokens:100,output_tokens:200}})}};
 const r=await call({method:'POST',headers:{origin:'https://levora.example','host':'levora.example','x-forwarded-for':'1.2.3.4'},body:{prompt:'Write exactly 2 English MCQs. <lecture>Muscle text</lecture>'}});
 T('backend returns parsed questions',r.status===200&&Array.isArray(r.body.result)&&r.body.result.length===2);
 T('backend sends credential server-side only',captured.opt.headers.authorization==='Bearer TEST_SECRET_DO_NOT_SHIP'&&!JSON.stringify(r.body).includes('TEST_SECRET_DO_NOT_SHIP'));
 T('backend uses current API version',captured.opt.headers['anthropic-version']==='2026-10-21');
 T('backend requests JSON-schema structured output',captured.body.output_config.format.type==='json_schema'&&captured.body.output_config.format.schema.type==='array');
 T('backend defaults to Sonnet 5.6',captured.body.model==='claude-sonnet-5-6');
 const x=await call({method:'POST',headers:{origin:'https://evil.example','host':'levora.example','x-forwarded-for':'1.2.3.5'},body:{prompt:'x'}});
 T('cross-origin request rejected',x.status===403);
 delete process.env.ANTHROPIC_API_KEY;
 const m=await call({method:'POST',headers:{origin:'https://levora.example','host':'levora.example','x-forwarded-for':'1.2.3.6'},body:{prompt:'x'}});
 T('missing API key fails closed with useful message',m.status===503&&/ANTHROPIC_API_KEY/.test(m.body.error));
 process.exitCode=fail?1:0;
})().catch(e=>{console.error(e);process.exit(1)});
