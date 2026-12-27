import catalog from './catalog.json' with {type:'json'};

const byId = new Map(catalog.map(item => [item.id, item]));
const cache = new Map();
const inFlight = new Map();
const PREFIX = 'https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/c9eab35c471088b5968f4e70f7953ef6b77ead58/stickers/';
// A fallback is allowed only for the same repository, ID and expected digest.
const MAIN_PREFIX = PREFIX.replace(/\/[a-f0-9]{40}\/stickers\/$/, '/main/stickers/');
const [, repository, release] = new URL(PREFIX).pathname.match(/^\/([^/]+\/[^/]+)\/(main|[a-f0-9]{40})\/stickers\/$/);
const RAW_MEDIA = 'application/vnd.github.raw+json';
const MAX_BYTES = 5 * 1024 * 1024;
const CACHE_MS = 60 * 60 * 1000;

export const publicCatalog = catalog.map(({id, label, mood, usage, emoji}) => ({id, label, mood, usage, emoji}));

function encodeBase64(bytes) {
  let binary = '';
  for (let offset = 0; offset < bytes.length; offset += 8192) {
    binary += String.fromCharCode(...bytes.subarray(offset, offset + 8192));
  }
  return btoa(binary);
}

async function boundedBytes(response) {
  const declared = Number(response.headers.get('Content-Length'));
  if (declared > MAX_BYTES) throw new Error('PNG_TOO_LARGE');
  if (!response.body) throw new Error('PNG_BODY_MISSING');
  const reader = response.body.getReader();
  const chunks = [];
  let length = 0;
  try {
    while (true) {
      const {done, value} = await reader.read();
      if (done) break;
      length += value.byteLength;
      if (length > MAX_BYTES) {
        await reader.cancel();
        throw new Error('PNG_TOO_LARGE');
      }
      chunks.push(value);
    }
  } finally {
    reader.releaseLock();
  }
  const bytes = new Uint8Array(length);
  let offset = 0;
  for (const chunk of chunks) { bytes.set(chunk, offset); offset += chunk.byteLength; }
  return bytes;
}

function verifyPng(bytes, item) {
  const magic = [137,80,78,71,13,10,26,10];
  if (bytes.length < 33 || magic.some((value, index) => bytes[index] !== value) ||
      String.fromCharCode(...bytes.subarray(12,16)) !== 'IHDR') throw new Error('NOT_PNG');
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  if (view.getUint32(16) !== item.width || view.getUint32(20) !== item.height) throw new Error('PNG_DIMENSIONS_CHANGED');
}

async function readVerifiedPng(item, url, fetcher, signal) {
    // Only a fixed public PNG URL is requested. Never forward caller headers,
    // cookies, ChatGPT identities or connection credentials to GitHub.
    const api = url.startsWith('https://api.github.com/');
    const response = await fetcher(url, {
      method:'GET', redirect:'manual', credentials:'omit', signal,
      headers:{Accept:api ? RAW_MEDIA : 'image/png', 'User-Agent':'chat-memes-images/0.6.5'},
    });
    if (response.status >= 300 && response.status < 400) throw new Error('UNEXPECTED_REDIRECT');
    if (!response.ok) throw new Error('HTTP_' + response.status);
    const mime = (response.headers.get('Content-Type') || '').split(';')[0].toLowerCase().trim();
    if (mime !== 'image/png' && !(api && mime === RAW_MEDIA)) throw new Error('NOT_PNG');
    const bytes = await boundedBytes(response);
    verifyPng(bytes, item);
    const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
    const sha256 = Array.from(hash, value => value.toString(16).padStart(2, '0')).join('');
    if (sha256 !== item.sha256) throw new Error('PNG_HASH_CHANGED');
    return bytes;
}

export async function readGithubSticker(id, fetcher = globalThis.fetch) {
  const item = byId.get(id);
  if (!item) throw new Error('UNKNOWN_STICKER');
  if (!/^([a-z][a-z0-9]*)(-[a-z0-9]+)*$/.test(id) || item.imageUrl !== PREFIX + id + '.png') throw new Error('INVALID_IMAGE_SOURCE');
  const cached = cache.get(id);
  if (cached && cached.expiresAt > Date.now()) return cached.value;
  if (inFlight.has(id)) return inFlight.get(id);
  const operation = (async () => {
    const urls = [
      item.imageUrl,
      MAIN_PREFIX + id + '.png?v=' + item.sha256,
      `https://api.github.com/repos/${repository}/contents/stickers/${id}.png?ref=${release}`,
    ];
    for (const [i, url] of urls.entries()) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), [3500, 2200, 2300][i]);
      try {
        const bytes = await readVerifiedPng(item, url, fetcher, controller.signal);
        const value = {...item, dataUrl:'data:image/png;base64,' + encodeBase64(bytes)};
        cache.set(id, {value, expiresAt:Date.now() + CACHE_MS});
        return value;
      } catch (err) {
        // Never follow redirects or accept bytes that differ from the release.
        if (i === urls.length - 1 || err.message === 'UNEXPECTED_REDIRECT') throw err;
      } finally {
        clearTimeout(timer);
      }
    }
  })();
  inFlight.set(id, operation);
  try { return await operation; } finally { inFlight.delete(id); }
}

export function clearImageCacheForTests() { cache.clear(); inFlight.clear(); }
