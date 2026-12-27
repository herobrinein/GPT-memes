import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { registerAppResource, registerAppTool, RESOURCE_MIME_TYPE } from '@modelcontextprotocol/ext-apps/server';
import { z } from 'zod';
import widgetHtml from './widget-generated.mjs';
import { publicCatalog, readGithubSticker } from './github-source.mjs';

export const TEMPLATE_URI = 'ui://chat-memes/gpt-sticker-github-v1.html';
export const RENDERER_VERSION = '0.6.4';
export const SERVER_INFO = {name:'chat-memes-images', version:RENDERER_VERSION};
export const KNOWN_RESOURCE_URIS = [TEMPLATE_URI];
export const catalog = publicCatalog;
const ids = catalog.map(item => item.id);
const moods = [...new Set(catalog.map(item => item.mood))];
const annotations = {readOnlyHint:true, destructiveHint:false, idempotentHint:true, openWorldHint:true};
const noauth = [{type:'noauth'}];
const instructions = '随聊表情的只读图片组件。按语境选一个现有表情 id，调用 show_gpt_sticker 一次。PNG 来自公开 GitHub，无需 GitHub 登录或图片服务账号。组件接收原 PNG 字节，工具 prepared 不等于客户端实际可见。不要上传聊天正文，不生成或修改图片。';

export async function stickerResult(id, fetcher = globalThis.fetch) {
  const entry = catalog.find(item => item.id === id);
  if (!entry) return {isError:true, content:[{type:'text', text:'图库中没有这个表情。'}]};
  try {
    const item = await readGithubSticker(id, fetcher);
    return {
      structuredContent:{id:item.id, label:item.label, emoji:item.emoji, width:item.width, height:item.height,
        deliveryStatus:'prepared', rendererVersion:RENDERER_VERSION, imageSource:'github-public'},
      content:[{type:'text', text:'已准备现有表情：' + item.label}],
      _meta:{sticker:{dataUrl:item.dataUrl, sha256:item.sha256}},
    };
  } catch {
    return {isError:true, content:[{type:'text', text:'公开 GitHub PNG 暂时无法读取或校验失败，请使用文字表情。'}]};
  }
}

export function createServer(fetcher = globalThis.fetch) {
  const server = new McpServer(SERVER_INFO, {instructions});
  server.registerTool('list_gpt_stickers', {
    title:'选择随聊表情',
    description:`查询 ${catalog.length} 张 GPT 龙娘表情，返回 id、名称、用途、语境和 emoji。选择后调用同一服务的 show_gpt_sticker。无需登录 GitHub，不接收聊天正文。`,
    inputSchema:{mood:z.enum(moods).optional()},
    annotations, _meta:{securitySchemes:noauth},
  }, async ({mood}) => ({
    structuredContent:{stickers:catalog.filter(item => !mood || item.mood === mood)},
    content:[{type:'text', text:'请选择符合实际语境的表情，避免连续重复。'}],
  }));
  registerAppTool(server, 'show_gpt_sticker', {
    title:'显示随聊表情',
    description:'在聊天图片组件内呈现指定的现有 GPT 龙娘 PNG。图片从公开 GitHub 免登录读取，原字节交给已验证的组件显示。仅接收表情 id，不接收聊天正文；prepared 不代表客户端已显示。',
    inputSchema:{id:z.enum(ids)},
    outputSchema:{id:z.string(), label:z.string(), emoji:z.string(), width:z.number(), height:z.number(),
      deliveryStatus:z.literal('prepared'), rendererVersion:z.string(), imageSource:z.literal('github-public')},
    annotations,
    _meta:{securitySchemes:noauth, ui:{resourceUri:TEMPLATE_URI}, 'openai/outputTemplate':TEMPLATE_URI},
  }, async ({id}) => stickerResult(id, fetcher));
  registerAppResource(server, 'chat-memes-github-widget', TEMPLATE_URI, {}, async () => ({
    contents:[{
      uri:TEMPLATE_URI, mimeType:RESOURCE_MIME_TYPE, text:widgetHtml,
      _meta:{
        ui:{prefersBorder:false, csp:{connectDomains:[], resourceDomains:[]}},
        'openai/widgetDescription':'一张已有随聊表情 PNG。图源来自公开 GitHub，组件直接加载原图数据。加载失败显示 emoji。',
        'openai/widgetPrefersBorder':false,
        'openai/widgetCSP':{connect_domains:[], resource_domains:[]},
        'openai/ui':{availableDisplayModes:['inline']},
      },
    }],
  }));
  return server;
}
