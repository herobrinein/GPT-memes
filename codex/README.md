# GPT娘随聊表情 · Codex 离线版

GPT 龙娘形象出处 · [ZipZipPipe 老师（B 站）](https://space.bilibili.com/4168597)

下载 Release 的 `GPT-memes-Codex.zip`，解压后在含有 `plugin.json` 的目录运行。需要 Python 3.9 或更高版本。源码仓库的 `codex/` 目录只存放源文件，开发者可按主 README 从源码构建安装包。

| 操作 | macOS / Linux | Windows |
| --- | --- | --- |
| 预览 | `python3 scripts/install_codex.py --dry-run` | `py -3 scripts/install_codex.py --dry-run` |
| 安装或更新 | `python3 scripts/install_codex.py` | `py -3 scripts/install_codex.py` |
| 移除 | `python3 scripts/install_codex.py --remove` | `py -3 scripts/install_codex.py --remove` |

安装器会复制自包含技能到 `~/.agents/skills/expressive-chat`，合并表情偏好到 `CODEX_HOME` 或 `~/.codex` 下的 `AGENTS.md`。已有非空 `AGENTS.override.md` 时优先使用它，保留其他指令。安装或移除后新开会话。可用 `--codex-dir` 与 `--skills-dir` 选择其他路径。更新前请备份自行编辑过的同名技能。

## 本地试用

在安装包根目录执行以下命令，验证选图和准备 PNG。此步骤不用安装技能，也不访问网络。

```sh
python3 scripts/pick_meme.py --query "谢谢你呀"
python3 scripts/prepare_codex_sticker.py --id thanks-gift --output-dir ./artifacts
```

第二条命令返回图片路径、校验值和 Markdown。有些客户端只显示文件链接或 emoji。安装器仅修改本机的 Codex 技能和偏好，普通 ChatGPT 的图片服务连接独立管理。
