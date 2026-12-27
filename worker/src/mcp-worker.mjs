import { WebStandardStreamableHTTPServerTransport } from '@modelcontextprotocol/sdk/server/webStandardStreamableHttp.js';
import { createServer, RENDERER_VERSION, KNOWN_RESOURCE_URIS, SERVER_INFO } from './core.mjs';
import { nativeResult } from './native-results.mjs';

const cors = {
  'Access-Control-Allow-Origin':'*',
  'Access-Control-Allow-Methods':'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers':'Content-Type, Accept, MCP-Protocol-Version, MCP-Session-Id',
};

export async function handleMcp(request, fetcher = globalThis.fetch) {
  if (request.method === 'OPTIONS') return new Response(null, {status:204, headers:cors});
  if (!['GET','POST'].includes(request.method)) return new Response('Method not allowed', {status:405, headers:{...cors, Allow:'GET, POST, OPTIONS'}});
  let method;
  let resourceUri;
  let nativeProtocol = false;
  if (request.method === 'POST') {
    let message;
    try { message = await request.clone().json(); } catch {}
    nativeProtocol = (message?.params?._meta?.['io.modelcontextprotocol/protocolVersion'] ?? request.headers.get('MCP-Protocol-Version')) === '2026-07-28';
    if (['initialize','server/discover','tools/list','tools/call','prompts/list','resources/list','resources/templates/list','resources/read'].includes(message?.method)) method = message.method;
    if (KNOWN_RESOURCE_URIS.includes(message?.params?.uri)) resourceUri = message.params.uri;
    if (message?.method === 'server/discover') {
      if (message.jsonrpc !== '2.0' || !['string','number'].includes(typeof message.id)) {
        return Response.json({jsonrpc:'2.0', id:null, error:{code:-32600, message:'Invalid Request'}}, {status:400, headers:cors});
      }
      return Response.json({jsonrpc:'2.0', id:message.id, result:nativeResult({
        supportedVersions:['2026-07-28'], capabilities:{tools:{}, resources:{}},
      }, message.method, SERVER_INFO)}, {headers:cors});
    }
    const headers = new Headers(request.headers);
    if (!headers.get('Accept')?.includes('text/event-stream')) headers.set('Accept', 'application/json, text/event-stream');
    if (nativeProtocol) headers.set('MCP-Protocol-Version', '2025-11-25');
    request = new Request(request, {headers});
  }
  const server = createServer(fetcher);
  const transport = new WebStandardStreamableHTTPServerTransport({sessionIdGenerator:undefined, enableJsonResponse:true});
  await server.connect(transport);
  try {
    let response = await transport.handleRequest(request);
    let envelope;
    if (response.headers.get('Content-Type')?.includes('application/json')) {
      try { envelope = await response.clone().json(); } catch {}
    }
    if (envelope?.result && typeof envelope.result === 'object') {
      if (method === 'tools/list') {
        // MCP SDK's portable ToolConfig carries this extension in _meta.
        // Publish the host's root security declaration as well.
        envelope.result.tools = envelope.result.tools.map(tool => ({
          ...tool, securitySchemes:[{type:'noauth'}],
          _meta:{...tool._meta, securitySchemes:[{type:'noauth'}]},
        }));
      }
      if (nativeProtocol) envelope.result = nativeResult(envelope.result, method, SERVER_INFO);
      const headers = new Headers(response.headers);
      headers.delete('Content-Length');
      for (const [key, value] of Object.entries(cors)) headers.set(key, value);
      response = Response.json(envelope, {status:response.status, headers});
    } else {
      const headers = new Headers(response.headers);
      for (const [key, value] of Object.entries(cors)) headers.set(key, value);
      response = new Response(response.body, {status:response.status, headers});
    }
    if (method) console.info(JSON.stringify({event:'chat-memes-images-rpc', rendererVersion:RENDERER_VERSION,
      method, resourceUri, status:response.status, resultType:envelope?.result?.resultType}));
    return response;
  } finally {
    await server.close();
  }
}
