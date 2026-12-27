// Read-only production smoke test with no user content or login.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
const catalog=JSON.parse(await readFile('src/catalog.json','utf8'));
const {version}=JSON.parse(await readFile('package.json','utf8'));
const origin=process.env.MCP_ORIGIN || 'https://chat-memes-images.herobrinechnishere.workers.dev';
let sequence=0;
async function rpc(method,params={}){
 const response=await fetch(origin+'/mcp',{method:'POST',redirect:'error',credentials:'omit',signal:AbortSignal.timeout(20000),
  headers:{'Content-Type':'application/json','Accept':'application/json, text/event-stream','MCP-Protocol-Version':'2026-07-28'},
  body:JSON.stringify({jsonrpc:'2.0',id:++sequence,method,params})});
 assert.equal(response.status,200);
 const json=await response.json();
 assert(!json.error && !json.result?.isError,method+' '+(params.arguments?.id??'')+' failed');
 return json.result;
}
const status=await (await fetch(origin+'/health',{signal:AbortSignal.timeout(12000)})).json();
console.log(status);
assert.equal(status.rendererVersion,version);
assert.equal(status.stickers,catalog.length);
const tools=(await rpc('tools/list')).tools;
const show=tools.find(t=>t.name==='show_gpt_sticker');
const list=(await rpc('tools/call',{name:'list_gpt_stickers',arguments:{}})).structuredContent.stickers;
const ids=catalog.map(r=>r.id).sort();
assert.deepEqual(show.inputSchema.properties.id.enum.sort(),ids);
assert.deepEqual(list.map(x=>x.id).sort(),ids);
const res=(await rpc('resources/read',{uri:show._meta.ui.resourceUri})).contents[0];
assert.match(res.text,/<img id="sticker"/);
assert.equal(res.mimeType,'text/html;profile=mcp-app');
for(const {id,sha256} of catalog){
 const result=await rpc('tools/call',{name:'show_gpt_sticker',arguments:{id}});
 assert.equal(result.structuredContent.id,id);
 assert.equal(result.structuredContent.rendererVersion,version);
 assert.equal(result.structuredContent.deliveryStatus,'prepared');
 const img=result._meta.sticker.dataUrl;
 assert.ok(img.startsWith('data:image/png;base64,')&&img.length<600000);
 assert.equal(createHash('sha256').update(Buffer.from(img.split(',')[1],'base64')).digest('hex'),sha256,id);
 console.log('verified',id);
}
console.log('Verified '+ids.length+' live images, tool schemas and HTML. Client display not tested.');
