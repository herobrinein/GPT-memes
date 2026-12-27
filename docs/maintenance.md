# 双仓库维护指南

| 文件 | 谁来维护 |
| --- | --- |
| 图库仓库的 `stickers/<id>.png`、`catalog.json` | 维护图片、ID、配字、情绪、用途和 emoji |
| 本仓库的 `plugin/skills/expressive-chat/references/catalog.json` | 补充选图关键词、动作描述与颜文字 |
| 本仓库的 `gallery.lock.json` | 固定图库仓库、提交和画稿版本 |
| 本仓库的 `worker/src/catalog.json` | 脚本根据图库生成，包含来源、尺寸和哈希 |

图库和代码分别发版。0.6.2 服务使用 0.6.0 画稿。图片固定到提交，方便在替换同名 PNG 后独立回滚服务。

## 1. 准备图库

在两个仓库的父目录执行以下命令。已经有本地副本时，使用自己的目录。以下示例展示添加一张假设的新贴纸，所有 ID 在两个仓库中都要一致。

```sh
git clone https://github.com/herobrinein/gpt-chat-stickers.git
cd GPT-memes
npm ci --prefix worker
node worker/scripts/export-png.mjs /path/to/original.png ../gpt-chat-stickers/stickers/daily-welcome.png
```

导出脚本使用透明的 384 × 384 画布，主体最长边为 352 像素。源文件保留在自己的电脑上。脚本遇到同名目标会停止，替换已有图时先输出到新位置，核对后再覆盖。

在图库仓库 `catalog.json` 的 `stickers` 数组末尾添加条目。保留已发布的 ID。ID 用小写英文字母开头，后续可使用字母、数字和单个连字符。

```json
{
  "id": "daily-welcome",
  "label": "欢迎回来！",
  "mood": "happy",
  "emoji": "👋",
  "usage": "对方短暂离开又回到聊天时打招呼"
}
```

支持的 mood 有 `happy`、`thinking`、`comfort`、`working`、`confused`、`done`、`angry` 和 `sad`。在源码仓库中运行以下命令生成路径、尺寸、SHA-256 和校验清单。版本号换成目标画稿版本。

```sh
python3 scripts/index_gallery.py ../gpt-chat-stickers --version 0.6.1
git -C ../gpt-chat-stickers status --short
```

检查图库的 PNG 和目录，更新图库 README 的示例与计数。提交并推送到你有权限的图库仓库。可以用 `git -C ../gpt-chat-stickers rev-parse HEAD` 获得 40 位提交哈希。

## 2. 同步源码

```sh
python3 scripts/sync_gallery.py --update --commit <图库提交哈希>
```

示例里的尖括号及内容都需要替换。使用自己的公开图库时加上 `--repository owner/repo`。脚本会下载固定提交，验证 ID、文件名、PNG 尺寸和哈希，再写入本地缓存、插件目录、Worker 来源和 README 图片引用。缓存不加入 Git。普通同步不加 `--update`，只校验锁定版本并下载到本地。

新条目的关键词、动作和颜文字会先使用默认值。编辑插件的 `references/catalog.json`，补全 `keywords`、`caption` 和 `kaomoji`。后续同步会保留这三项。若保留原有 ID，可更换整套画面。删改 ID 还要迁移选图规则、README 和测试，因此脚本遇到缺失 ID 会停止。

## 3. 测试和发布

```sh
npm test --prefix worker
python3 scripts/build_release.py
python3 -m unittest discover -s tests -v
```

检查 `git diff` 并按需要更新插件与服务版本。更新服务版本时保持 Worker 的 package.json、锁文件、RENDERER_VERSION 和请求 User-Agent 一致。提交源码后，将 `dist/` 下的三个 ZIP 和 `SHA256SUMS` 附到对应的 GitHub Release。压缩包通过白名单打包，不要将账号导出的私人归档当作公开源码。

按 [Worker 部署说明](../worker/README.md) 部署和验证。使用自有服务时，还要修改 [mcp.json](../plugin/mcp.json) 里的 URL。最后刷新 ChatGPT 图片工具并新建聊天测试。Codex 离线安装需要用新版本重新执行安装器。

## 常见问题

- **工具目录有新图，旧聊天却选不到**　检查服务的 `/health`，刷新原连接的工具元数据后新开聊天。
- **已有工具但只有文字**　确认客户端能展示 MCP Apps，检查 `show_gpt_sticker` 是否返回 prepared。必要时查看 Worker 日志并运行线上校验。
- **只想离线构建**　已有标准图库和本机依赖时，运行 `python3 scripts/sync_gallery.py --local ../gpt-chat-stickers`。本地内容仍要与锁定目录和哈希一致。
