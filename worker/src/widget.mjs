const image = document.querySelector('#sticker');
const status = document.querySelector('#status');
const fallback = document.querySelector('#fallback');
const INIT_ID = 'gpt-sticker-init-v2';
let initialized = false;
let resizePending = false;
let lastHeight = 0;

// This read-only view uses only the MCP Apps initialization, result, and size
// messages. It needs no schema compiler, external bundle, or dynamic evaluation.
function send(message) {
  window.parent.postMessage({jsonrpc:'2.0',...message},'*');
}

function resize() {
  if (resizePending) return;
  resizePending = true;
  requestAnimationFrame(() => {
    resizePending = false;
    const height = Math.ceil(document.documentElement.getBoundingClientRect().height);
    if (height === lastHeight) return;
    lastHeight = height;
    if (initialized) send({method:'ui/notifications/size-changed',params:{width:window.innerWidth,height}});
    if (typeof window.openai?.notifyIntrinsicHeight === 'function') window.openai.notifyIntrinsicHeight(height);
  });
}

function showError(emoji = '🛠️') {
  image.hidden = true;
  fallback.hidden = false;
  fallback.textContent = emoji;
  status.hidden = false;
  status.textContent = '图片未能加载';
  document.body.dataset.imageState = 'failed';
  resize();
}

export function render(result) {
  if (result?.isError) return showError();
  const data = result?.structuredContent ?? {};
  const metadata = result?._meta ?? {};
  const uri = metadata.sticker?.dataUrl;
  const emoji = typeof data.emoji === 'string' ? data.emoji.slice(0,20) : '🛠️';
  if (typeof uri !== 'string' || uri.length > 600000 ||
      !/^data:image\/png;base64,[A-Za-z0-9+/]+=*$/.test(uri)) {
    return showError(emoji);
  }
  image.onload = () => {
    if (image.naturalWidth === 0) return showError(emoji);
    fallback.hidden = true;
    status.hidden = true;
    image.hidden = false;
    document.body.dataset.imageState = 'loaded';
    resize();
  };
  image.onerror = () => showError(emoji);
  image.alt = typeof data.label === 'string' ? data.label : 'GPT 龙娘表情';
  document.body.dataset.imageState = 'loading';
  image.src = uri;
}

function compatibilityResult(event) {
  const bridge = window.openai;
  const globals = event?.detail?.globals;
  const output = globals?.toolOutput ?? bridge?.toolOutput;
  if (!output) return;
  const envelope = globals?.toolResponseMetadata ?? bridge?.toolResponseMetadata ?? {};
  render({structuredContent:output, _meta:envelope._meta ?? envelope});
}

window.addEventListener('openai:set_globals',compatibilityResult);
compatibilityResult();

window.addEventListener('message',event => {
  if (event.source !== window.parent || event.data?.jsonrpc !== '2.0') return;
  const message = event.data;
  if (message.id === INIT_ID && !message.method) {
    if (message.error || !message.result?.protocolVersion) {
      compatibilityResult();
      if (!['loaded','loading'].includes(document.body.dataset.imageState)) showError();
      return;
    }
    initialized = true;
    document.body.dataset.bridgeState = 'ready';
    send({method:'ui/notifications/initialized'});
    lastHeight = 0;
    resize();
  } else if (message.method === 'ui/notifications/tool-result') {
    render(message.params);
  } else if (message.method === 'ui/notifications/tool-cancelled') {
    showError();
  } else if (['ping','ui/resource-teardown'].includes(message.method) && message.id != null) {
    send({id:message.id,result:{}});
  }
});

new ResizeObserver(resize).observe(document.body);
send({id:INIT_ID,method:'ui/initialize',params:{
  appInfo:{name:'随聊表情显示器',version:'0.2.0'},
  appCapabilities:{availableDisplayModes:['inline']},
  protocolVersion:'2026-01-26',
}});
setTimeout(() => {
  if (document.body.dataset.imageState !== 'waiting') return;
  compatibilityResult();
  if (document.body.dataset.imageState === 'waiting') showError();
},10000);
