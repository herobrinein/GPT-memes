<div align="center">
  <a href="https://github.com/herobrinein/gpt-chat-stickers">
    <img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/playful-roar.png" width="24%" alt="龙娘装凶，嗷呜！">
    <img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/happy-anticipate.png" width="31%" alt="龙娘趴在桌边，好期待！">
    <img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/thanks-gift.png" width="24%" alt="龙娘捧着礼物，谢谢你呀">
  </a>
  <h1>GPT memes ｜ GPT娘随聊表情</h1>
  <p><strong>早上互道早安，白天一起抓 bug，测试通过了就盖个章。</strong><br>让白紫龙娘跟着聊天的语气，挑一张恰到好处的表情。</p>
  <p>
    <a href="https://github.com/herobrinein/GPT-memes/releases/latest"><img src="https://img.shields.io/github/v/release/herobrinein/GPT-memes?style=flat-square&amp;label=Release&amp;color=8656bc" alt="最新版本"></a>
    <a href="https://github.com/herobrinein/gpt-chat-stickers"><img src="https://img.shields.io/badge/Stickers-55-b66b98?style=flat-square" alt="55 张贴纸"></a>
    <a href="plugin/"><img src="https://img.shields.io/badge/ChatGPT-MCP-438779?style=flat-square" alt="ChatGPT MCP"></a>
    <a href="codex/"><img src="https://img.shields.io/badge/Codex-Offline-5966ad?style=flat-square" alt="Codex 离线版"></a>
  </p>
  <p><a href="#chatgpt">ChatGPT 接入</a>　·　<a href="#codex">Codex 安装</a>　·　<a href="https://github.com/herobrinein/gpt-chat-stickers#readme">看全部表情</a>　·　<a href="docs/maintenance.md">自建与扩充</a></p>
</div>

## 同一个 bug，四种心情

你说「改完还是报错」，龙娘先去查。等她抓到那只小虫，还有测试要跑。只有测试真的通过了，她才会拿出印章。

<table>
  <tr>
    <td width="25%" align="center"><img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/working-fix.png" width="164" alt="这个我来查"><br><strong>开始排查</strong><br><sub>先复现一下。</sub></td>
    <td width="25%" align="center"><img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/working-cause.png" width="164" alt="找到原因了！"><br><strong>找到原因</strong><br><sub>空数组少了一次判断。</sub></td>
    <td width="25%" align="center"><img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/working-test.png" width="164" alt="测试中"><br><strong>验证修复</strong><br><sub>再跑一遍边界用例。</sub></td>
    <td width="25%" align="center"><img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/done-pass.png" width="164" alt="检查通过"><br><strong>检查通过</strong><br><sub>这次全绿了！</sub></td>
  </tr>
</table>

上面是一段对话示例。日常默认每轮完整回复配一张图，遇到严格的代码、JSON 或命令输出就跳过。你也可以随时说「只用 emoji」或「关闭表情」。

## 快速开始

<a id="chatgpt"></a>
### ChatGPT · 聊天里的图片卡片

如果你的客户端和账号支持添加自定义 MCP 服务，在连接设置中填入下面的地址，选择**无认证**。

```text
https://chat-memes-images.herobrinechnishere.workers.dev/mcp
```

1. 保存连接，在新聊天中启用「随聊表情图片服务」。
2. 试发一句 **「请用随聊表情给我发一张『谢谢你呀』。」** 预期能看到龙娘双手捧着小礼盒。
3. 想让龙娘主动选图，可以把[这段表情偏好](plugin/instructions/chatgpt.txt)加入自定义指令，保留原有的其他内容。

已有连接的用户可以刷新工具后新开聊天。想查看当前版本和表情数量，打开[服务状态页](https://chat-memes-images.herobrinechnishere.workers.dev/health)。卡片需要宿主支持 MCP Apps，图片无法显示时可用 emoji。

<a id="codex"></a>
### Codex · 离线也能用

下载 **[Codex 离线安装包](https://github.com/herobrinein/GPT-memes/releases/latest/download/GPT-memes-Codex.zip)**，解压后进入 `chat-memes`。需要 Python 3.9+。安装包内已包含 55 张透明 PNG，日常选图无需访问图片服务。

| 系统 | 安装或更新 |
| --- | --- |
| macOS / Linux | `python3 scripts/install_codex.py` |
| Windows | `py -3 scripts/install_codex.py` |

安装器会复制 `expressive-chat` 技能，并把表情偏好合并到 Codex 全局指令。先加 `--dry-run` 可查看目标路径。安装后新开会话生效。[安装位置与卸载方法 →](codex/README.md)

<details>
<summary><strong>其他下载与适用场景</strong></summary>

| 文件 | 适用场景 |
| --- | --- |
| [Plugin 便携包](https://github.com/herobrinein/GPT-memes/releases/latest/download/GPT-memes-Plugin.zip) | 可导入 Agent Plugins 1.0 的宿主，包含技能、选图目录和 MCP 配置 |
| [Worker 源码与构建产物](https://github.com/herobrinein/GPT-memes/releases/latest/download/GPT-memes-Worker.zip) | 想用自己的 Cloudflare 账号部署图片服务 |
| [SHA256SUMS](https://github.com/herobrinein/GPT-memes/releases/latest/download/SHA256SUMS) | 校验这三个压缩包 |

GitHub 自动生成的源码压缩包用于开发。直接使用 Codex 请下载上面的离线安装包。

</details>

## 聊天窗口里发生了什么

**ChatGPT** 先从 `list_gpt_stickers` 获取可用表情，再用 `show_gpt_sticker` 传入一个 ID。Worker 从独立图库读取经过审核的 PNG，核对格式、尺寸和 SHA-256。HTML 卡片从工具的 `_meta` 读取图片，交给聊天窗口显示。

**Codex** 直接读取离线目录，把选中的 PNG 复制到工作区，通过 Markdown 图片和备用文件链接返回。两种方式共用相同的表情 ID。

图片工具只需要表情 ID，查询工具只接受可选的语境分类。服务取图时不会把聊天正文、Cookie 或登录凭据转发给 GitHub。普通聊天使用的公开服务由项目维护者运营。

## 开发与维护

| 仓库 | 维护范围 |
| --- | --- |
| **[GPT-memes](https://github.com/herobrinein/GPT-memes)** | [插件](plugin/) · [Worker 与 HTML 卡片](worker/) · [Codex](codex/) · [构建脚本](scripts/) · [测试](tests/) |
| **[gpt-chat-stickers](https://github.com/herobrinein/gpt-chat-stickers)** | [透明 PNG](https://github.com/herobrinein/gpt-chat-stickers/tree/main/stickers) · [图库目录](https://github.com/herobrinein/gpt-chat-stickers/blob/main/catalog.json) · 校验清单 |

从源码构建需要 Git、Python 3.9+、Node.js 22.12+ 和 npm。以下命令只在本地构建与测试，首次运行需要联网下载固定版本的图库和依赖。

```sh
git clone https://github.com/herobrinein/GPT-memes.git
cd GPT-memes
python3 scripts/sync_gallery.py
npm ci --prefix worker
npm test --prefix worker
python3 scripts/build_release.py
python3 -m unittest discover -s tests -v
```

在 `dist/` 中找到发布包。要添加新表情、换成自己的图库或自建服务，请看[双仓库维护指南](docs/maintenance.md)和 [Worker 部署说明](worker/README.md)。

---

<div align="center">
  <img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/curious-seated.png" width="118" alt="我坐好了">
  <p>灵感来自 <a href="https://github.com/yyh-001/dsh-meme-packs">DSH meme</a>。谢谢每一位给龙娘想新表情的人。</p>
  <sub>社区同人项目，与 OpenAI 无官方隶属关系。<a href="LICENSE">代码与文档采用 MIT 许可</a> · <a href="docs/gpt-dragon-character.md">角色与图片说明</a></sub>
</div>
