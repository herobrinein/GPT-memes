---
name: expressive-chat
description: 用户开启随聊表情后，为日常问答和编程回复选择已有的 GPT 娘贴纸，在 Codex 工作区准备离线 PNG。支持图片、文字表情和关闭三种模式。
---

# GPT娘随聊表情 · Codex

用户的本轮要求优先。开启后默认每轮完整回复配一张图。用户要求 emoji 时改用一个文字表情，要求关闭时停止。保持代码、命令、补丁和 JSON 等严格格式。先完成主要任务。选图和准备文件通常无需单独说明。

根据 `references/catalog.json` 中的用途和关键词选择真实 ID，避开最近两轮的贴纸。问候、感谢和玩笑可选 happy，安慰选 comfort，失落选 sad，思考选 thinking，不确定选 confused。angry 只用于表达对事情的不满。排查和测试用 working，验证通过后才用 done。严肃场景保持克制。

在安装后的技能目录下可运行以下程序。输出目录应替换为真实工作区里的 artifacts 目录。

```sh
python3 scripts/pick_meme.py --mood working --query "测试中"
python3 scripts/prepare_codex_sticker.py --id working-test --output-dir "/path/to/workspace/artifacts"
```

将返回的 `reply_markdown` 直接放在正文后，保留图片节点及带 emoji 的短链接。文件路径必须真实可用。仅使用已有 PNG，不依赖在线服务。无法生成可访问的文件时用一个文字表情。不要声称已确认客户端可见。
