# GPT娘随聊表情 · 便携配置

GPT 龙娘形象出处 · [ZipZipPipe 老师（B 站）](https://space.bilibili.com/4168597)

适合能加载 Agent Plugins 1.0 的宿主。插件用 `plugin.json` 声明信息，用 `mcp.json` 连接公开图片服务，用 `skills/expressive-chat` 选择合适的表情。配置中没有绑定个人账号。宿主能否导入包、发现工具和渲染卡片，取决于客户端及账号功能。

普通 ChatGPT 如果可以添加自定义 MCP 连接，可直接使用以下地址并选择无认证。

```text
https://chat-memes-images.herobrinechnishere.workers.dev/mcp
```

连接完成后，在新聊天中启用该服务并试发“请用随聊表情发一张谢谢你呀”。需要默认配图时，将 `instructions/chatgpt.txt` 加入个性化设置，保留原有的其他指令。说“关闭表情”即可在当前聊天停止。

公开服务按 ID 从 GitHub 读取图片。调用图片工具只需一个 ID，查询目录只接受可选的情绪类型。自建服务时替换 `mcp.json` 中的 URL，实际连接也要指向自己的地址。
