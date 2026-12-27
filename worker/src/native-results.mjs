const CACHEABLE_METHODS = new Set([
  'server/discover','tools/list','prompts/list',
  'resources/list','resources/templates/list','resources/read',
]);

// Complete the 2026 wire envelope without altering resource contents or PNG
// metadata. Conservative private, zero-TTL hints match the native v2 SDK.
export function nativeResult(result,method,serverInfo) {
  const complete = {
    resultType:'complete',...result,
    _meta:{'io.modelcontextprotocol/serverInfo':serverInfo,...result._meta},
  };
  if (complete.resultType === 'complete' && CACHEABLE_METHODS.has(method)) {
    complete.ttlMs ??= 0;
    complete.cacheScope ??= 'private';
  }
  return complete;
}
