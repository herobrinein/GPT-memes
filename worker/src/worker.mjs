import { handleMcp } from './mcp-worker.mjs';
import { catalog, RENDERER_VERSION } from './core.mjs';

export default {
  async fetch(request) {
    const path = new URL(request.url).pathname;
    if (path === '/mcp' || path === '/mcp/') return handleMcp(request);
    if (path === '/health' && request.method === 'GET') {
      return Response.json({status:'ready', rendererVersion:RENDERER_VERSION,
        stickers:catalog.length, source:'github-public', authentication:'none',
        chatClientVerified:false});
    }
    return new Response('Not found', {status:404});
  },
};
