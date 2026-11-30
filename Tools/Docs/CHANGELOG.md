# cursor-unreal-engine-skills 变更记录

按版本记录本仓库及可安装插件的实际修改与验证范围，最新版本置顶。

## 0.1.0 — 2026-11-30

- 建立 Cursor 插件 `cursor-unreal-engine-skills`。四个技能、`shared.csv`、`ue5.9.csv` 与 `engine_workflows.py` 从 `antigravity-unreal-engine-skills` 0.1.8 迁入，对应 Epic 上游 `unreal-engine-skills-for-claude-code-plugin` 3.1.2 与 `codex-unreal-engine-skills` 0.1.8。
- 连接改为 Cursor 直接访问 Unreal Editor 的 Streamable HTTP。`mcp.json` 的服务器键为 `unreal`，地址使用插件变量 `UNREAL_MCP_URL`，默认 `http://127.0.0.1:8000/mcp`，在 **Plugins → Configure** 修改。同时连接多个编辑器时，在 `~/.cursor/mcp.json` 或项目 `.cursor/mcp.json` 中另加不同名的 `url`。
- 技能、setup 与 operations 中的宿主说明改为 Cursor。未迁入 Antigravity 的 Node 桥与设置页、Codex 的 `openai/settings`，以及 DeepSeek Harness 的端口表单。
- 仓库文档为根目录 `AGENTS.md`、`README.md`、`README.zh-CN.md` 与本变更记录。许可沿用 MIT，保留 `Copyright (c) 2026 Epic Games, Inc.`。图标来自 `dsh-unreal-engine-skills` 的 `logo.svg`。
- 验证（`0.1.0`）：
  - 静态检查：`python -m unittest discover -s tests -v` 通过 2 项。`shared.csv` 21 条数据，`ue5.9.csv` 57 条。`plugin.json`、`marketplace.json` 与 `mcp.json` 可解析。四个技能的 `name` 与目录名一致。仓库内 Markdown 相对链接可解析。`git check-ignore -v --no-index -- Tools/Docs/Plan/example.md` 命中 `/Tools/Docs/Plan/`。
  - 本机副本：`robocopy` 复制 15 个文件到 `%USERPROFILE%\.cursor\plugins\local\cursor-unreal-engine-skills`，退出码 1，SHA-256 与源码一致。
  - 未做的部分：没有重新加载 Cursor 窗口，因此没有观察到 `${UNREAL_MCP_URL}` 是否被替换为默认地址。没有对运行中的 Unreal Editor 做只读调用。
