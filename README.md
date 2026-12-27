<div align="center">
  <a href="https://github.com/herobrinein/gpt-chat-stickers#readme"><img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/playful-roar.png" width="24%" alt="龙娘装凶，嗷呜！"></a>
  <a href="https://github.com/herobrinein/gpt-chat-stickers#readme"><img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/happy-anticipate.png" width="31%" alt="龙娘趴在桌边，好期待！"></a>
  <a href="https://github.com/herobrinein/gpt-chat-stickers#readme"><img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/thanks-gift.png" width="24%" alt="龙娘捧着礼物，谢谢你呀"></a>
  <h1>GPT memes</h1>
  <p><strong>GPT娘随聊表情</strong><br>龙娘陪你聊日常，也陪你抓 bug。<br>GPT 龙娘形象出处 · <a href="https://space.bilibili.com/4168597"><strong>ZipZipPipe 老师</strong>（B 站）</a></p>
  <p>
    <a href="#chatgpt"><img src="docs/images/nav-chatgpt.svg" width="48%" alt="ChatGPT 接入"></a>
    <a href="#codex"><img src="docs/images/nav-codex.svg" width="48%" alt="Codex 安装"></a><br>
    <a href="https://github.com/herobrinein/gpt-chat-stickers#readme"><img src="docs/images/nav-gallery.svg" width="48%" alt="看全部表情"></a>
    <a href="docs/maintenance.md"><img src="docs/images/nav-maintenance.svg" width="48%" alt="自建与扩充"></a>
  </p>
  <p>
    <a href="https://github.com/herobrinein/GPT-memes/releases/latest"><img src="https://img.shields.io/github/v/release/herobrinein/GPT-memes?style=flat-square&amp;label=Release&amp;color=8656bc" alt="最新版本"></a>
    <a href="https://github.com/herobrinein/gpt-chat-stickers"><img src="https://img.shields.io/badge/Stickers-55-b66b98?style=flat-square" alt="55 张贴纸"></a>
  </p>
</div>

## 同一个 bug，四种心情

> **USER：** 嘿！GPT，为什么还会报错？

**Codex：** 我先查查……找到 bug 了！修复测试一下！完成啦！

<p align="center">
  <img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/working-fix.png" width="23%" alt="这个我来查">
  <img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/working-cause.png" width="23%" alt="找到原因了！">
  <img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/working-test.png" width="23%" alt="测试中">
  <img src="https://raw.githubusercontent.com/herobrinein/gpt-chat-stickers/8dca7eaa8de6d2431126dea2f18bb69f0e89d76c/stickers/done-pass.png" width="23%" alt="检查通过">
</p>

上面是一段对话示例。日常每轮完整回复配一张图，你也可以说「只用 emoji」或「关闭表情」来关闭配图。

## 快速开始

<a id="chatgpt"></a>
### ChatGPT · 聊天里的图片卡片

**只在 ChatGPT 里聊天，无需下载任何文件。** 你的账号和工作区需要支持添加自定义 MCP 服务器。

#### 1. 添加自定义 MCP 服务器

打开 [ChatGPT 插件页](https://chatgpt.com/plugins)，点击右上角的「添加」，选择「添加自定义 MCP 服务器」。

<p align="center">
  <a href="docs/images/chatgpt-add-mcp.png"><img src="docs/images/chatgpt-add-mcp.png" width="320" alt="ChatGPT 插件页的添加菜单，最后一项是添加自定义 MCP 服务器"></a>
</p>

#### 2. 填写连接信息

名称可以填 `GPT-memes`，连接选择「服务器 URL」，复制下面的地址，身份验证选择「无需身份验证」。

```text
https://chat-memes-images.herobrinechnishere.workers.dev/mcp
```

<p align="center">
  <a href="docs/images/chatgpt-configure-mcp.png"><img src="docs/images/chatgpt-configure-mcp.png" width="520" alt="GPT-memes 配置示例，服务器地址以 /mcp 结尾，身份验证选无需身份验证"></a>
</p>

阅读风险提示，确认信任该服务后，勾选「我已了解，并希望继续」，点击「创建为插件」，按提示完成安装。

#### 3. 和龙娘打个招呼

新开聊天，输入 `@` 选中刚添加的插件，试试说 **「请用随聊表情发一张『来啦！』」**。

想让龙娘主动选图，把[这段表情偏好](plugin/instructions/chatgpt.txt)追加到 ChatGPT 的自定义指令里。下次说一句「你好呀～」，她就可能探出头来打招呼。

<p align="center">
  <a href="docs/images/chatgpt-ios.png"><img src="docs/images/chatgpt-ios.png" width="268" alt="ChatGPT 手机端截图，用户说你好呀，龙娘从门后探出头来，配字为来啦！"></a><br>
  <sub>「你好呀～」　「来啦！」</sub>
</p>

已有连接的用户可以刷新工具后新开聊天。[服务状态页](https://chat-memes-images.herobrinechnishere.workers.dev/health)可查看版本和表情数量。图片卡片需要客户端支持 MCP Apps，无法显示时可用 emoji。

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
