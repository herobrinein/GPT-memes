# 图片服务 · Cloudflare Workers

GPT 龙娘形象出处 · [ZipZipPipe 老师（B 站）](https://space.bilibili.com/4168597)

运行需要 Node.js 22.12+ 和 npm。以下命令在本目录内执行。源码仓库从 `worker/` 进入，独立下载包从 `chat-memes-images/` 进入。

```sh
npm ci
npm run build
npm run dev
```

开发服务器启动后，在另一个终端查询 `http://localhost:8787/health`。以 Wrangler 输出的本机端口为准。可用以下请求检查 MCP 的工具列表。

```sh
curl -fsS http://localhost:8787/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
```

## 验证与部署

在源码仓库根目录运行 `python3 scripts/sync_gallery.py` 后，回到 worker 运行 `npm test`。独立包可以用 `node scripts/verify-workers-runtime.mjs --fixtures /path/to/stickers` 指定本地图库，也可以省略参数联网检查。测试启动真实 Workers 本地运行时，并模拟重定向和 GitHub 暂时不可用的情况。

部署到自己的账号前，检查 `wrangler.jsonc` 的服务名，避免覆盖已有应用。若使用自有域名，在客户端配置里填写部署后的地址，保留 `/mcp` 路径。

```sh
npx wrangler login
npx wrangler whoami
npm run deploy
MCP_ORIGIN=https://your-worker.your-subdomain.workers.dev npm run verify:live
```

`MCP_ORIGIN` 填服务根地址。省略它会验证项目作者的公开服务。验证会逐张获取图片。自建实例的请求和流量由部署账号承担。

## 接口与数据

| 入口 | 用途 |
| --- | --- |
| `GET /health` | 查看版本、图片数量和服务状态 |
| `list_gpt_stickers` | 可选参数 `mood`，返回 ID、名称、语境、用途与 emoji |
| `show_gpt_sticker` | 只传 `id`，例如 `thanks-gift` |
| `resources/read` | 返回内联图片卡片的 HTML 资源 |

图片优先从固定的 Git 提交获取。遇到暂时性错误时，依次尝试同仓库的主分支与固定提交的 GitHub 文件接口。所有来源都检查文件类型、大小、尺寸和 SHA-256，拒绝重定向。不会把调用者的 Cookie 或 Authorization 传给图片来源。

卡片读取 `_meta.sticker.dataUrl`，在宿主中展示最大宽度为 224 像素的图片。图片加载失败会显示文字表情。`prepared` 表示服务已准备图片，是否可见取决于宿主。
