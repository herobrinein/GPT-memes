import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import { Miniflare, convertV4MiniflareOptions } from 'miniflare';

const catalog=JSON.parse(await readFile('src/catalog.json','utf8'));
const catalogVersion=JSON.parse(await readFile('package.json','utf8')).version;
const requests=[];
const fixturesFlag=process.argv.indexOf('--fixtures');
const fixturesDirectory=fixturesFlag<0 ? null : process.argv[fixturesFlag+1];
const mf=new Miniflare(convertV4MiniflareOptions({
  name:'chat-memes-images', modules:true, compatibilityDate:'2026-10-14',
  scriptPath:fileURLToPath(new URL('../dist/worker.mjs',import.meta.url)),
  outboundService:async request=>{
    const api=new URL(request.url).hostname==='api.github.com';
    const url=new URL(request.url);
    const item=catalog.find(r=>r.id+'.png'===url.pathname.split('/').at(-1));
    assert.ok(item);
    const [,owner,repo,ref]=new URL(item.imageUrl).pathname.split('/');
    if(api){
      assert.equal(request.headers.get('Accept'),'application/vnd.github.raw+json');
      assert.equal(request.url,`https://api.github.com/repos/${owner}/${repo}/contents/stickers/${item.id}.png?ref=${ref}`);
    } else {
      assert.ok([item.imageUrl,`https://raw.githubusercontent.com/${owner}/${repo}/main/stickers/${item.id}.png?v=${item.sha256}`].includes(request.url));
    }
    assert.equal(request.headers.get('Authorization'),null);
    assert.equal(request.headers.get('Cookie'),null);
    const id=new URL(request.url).pathname.split('/').at(-1).replace(/\.png$/,'');
    requests.push(id);
    if(id==='happy-heart' && requests.length===1) return new Response(null,{status:302,headers:{Location:'https://example.invalid/redirect-must-not-be-followed'}});
    if(id==='working-test' && !new URL(request.url).search) return new Response(null,{status:503});
    if(id==='thanks-gift' && !api) return new Response(null,{status:503});
    if(!api && new URL(request.url).search) {
      assert.match(request.url,/\/main\/stickers\//);
      assert.equal(new URL(request.url).searchParams.get('v'),catalog.find(r=>r.id===id).sha256);
    }
    const raw=fixturesDirectory ? await readFile(join(fixturesDirectory,id+'.png')) :
      Buffer.from(await (await fetch(request.url,{redirect:'manual',credentials:'omit',headers:{Accept:request.headers.get('Accept'),'User-Agent':'chat-memes-test'}})).arrayBuffer());
    return new Response(raw,{headers:{'Content-Type':api?'application/vnd.github.raw+json; charset=utf-8':'image/png'}});
  },
}));
let sequence=0;
async function rpc(method,params={},protocol='2026-07-28') {
  const response=await mf.dispatchFetch('https://fixture.invalid/mcp',{
    method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json, text/event-stream','MCP-Protocol-Version':protocol},
    body:JSON.stringify({jsonrpc:'2.0',id:++sequence,method,params}),
  });
  assert.equal(response.status,200);
  const envelope=await response.json();
  assert.equal(envelope.error,undefined);
  return envelope.result;
}
try {
  const init=await rpc('initialize',{protocolVersion:'2025-11-25',capabilities:{},clientInfo:{name:'verification',version:'1'}},'2025-11-25');
  assert.equal(init.serverInfo.version,catalogVersion);
  const tools=(await rpc('tools/list')).tools;
  assert.equal(tools.length,2);
  assert.ok(tools.every(t=>t.securitySchemes?.[0]?.type==='noauth'));
  assert.equal(tools.find(t=>t.name==='show_gpt_sticker').inputSchema.properties.id.enum.length,catalog.length);
  const angry=await rpc('tools/call',{name:'list_gpt_stickers',arguments:{mood:'angry'}});
  assert.deepEqual(angry.structuredContent.stickers.map(x=>x.id),catalog.filter(r=>r.mood==='angry').map(r=>r.id));
  const sad=await rpc('tools/call',{name:'list_gpt_stickers',arguments:{mood:'sad'}});
  assert.deepEqual(sad.structuredContent.stickers.map(x=>x.id),catalog.filter(r=>r.mood==='sad').map(r=>r.id));
  const resource=(await rpc('resources/read',{uri:'ui://chat-memes/gpt-sticker-github-v1.html'})).contents[0];
  assert.equal(resource.mimeType,'text/html;profile=mcp-app');
  const denied=await rpc('tools/call',{name:'show_gpt_sticker',arguments:{id:'happy-heart'}});
  assert.equal(denied.isError,true);
  assert.equal(denied._meta?.sticker,undefined);
  const verified=[];
  for(const {id} of catalog) {
    const result=await rpc('tools/call',{name:'show_gpt_sticker',arguments:{id}});
    assert.equal(result.isError,undefined);
    assert.ok(result._meta.sticker.dataUrl.length<600000);
    const raw=Buffer.from(result._meta.sticker.dataUrl.split(',',2)[1],'base64');
    const digest=createHash('sha256').update(raw).digest('hex');
    assert.equal(digest,catalog.find(entry=>entry.id===id).sha256);
    assert.equal(result.structuredContent.rendererVersion,catalogVersion);
    verified.push({id,bytes:raw.length,sha256:digest});
  }
  assert.deepEqual(requests,['happy-heart',...catalog.flatMap(r=>r.id==='working-test'?[r.id,r.id]:r.id==='thanks-gift'?[r.id,r.id,r.id]:[r.id])]);
  const report={version:catalogVersion,actualWorkersRuntimeVerified:true,anonymousProtocolVerified:true,
    approvedPngsVerified:verified,fallbackVerified:true,redirectNotFollowed:true,outboundCredentialsAbsent:true,
    githubResponseFixtureUsed:!!fixturesDirectory,productionDeploymentVerified:false,chatClientVerified:false};
  await writeFile('workers-runtime-verification.json',JSON.stringify(report,null,2)+'\n');
  console.log('Verified '+verified.length+' PNGs, MCP schema, fallback sources and redirect handling.');
} finally {await mf.dispose();}
