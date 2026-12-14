# cursor-unreal-engine-skills 变更记录

按版本记录本仓库及可安装插件的实际修改与验证范围，最新版本置顶。

## 0.1.5 — 2026-12-14

- 补充[编辑器 Python 指南](../../plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/python-agents.md)。说明 `read_me`、符号查询、`execute_python` 的代码块、末尾表达式、日志和脚本内的异步工具调用。UE 5.9.0 实例没有暴露 Epic 文档提到的 `grep_stubs`，按实际工具列表选择。
- 更新 Python 工具集、Agent Skill 和测试示例。在 UE 5.8.4（CL 58902052）与 UE 5.9.0（CL 61469031）的临时空工程中验证注册和只读版本查询。记录 5.9.0 在无界面环境使用 `ToolCallTestCase` 时可能遇到的控制台变量错误。使用 `unittest.TestCase` 复测，两次 Commandlet 均以 0 退出。
- 13 项单元测试通过。本地插件入口与源码一致。使用显式指定的现有编辑器地址，`--probe --json` 在 UE 5.9.0 完成 MCP 初始化。未在 Cursor 会话内调用工具。

## 0.1.4 — 2026-12-14

- 按 UE 5.9.0（CL 61469031）更新工作流，新增 AnimGenOffline、Kimodo 与 Mutable，更新 MeshTerrain 指引和 Canvas 1.1.0 来源说明。控件动画优先使用 `EditorToolset`，兼容早期的 `WidgetAnimationToolset`。保留旧构建的 3 份 Wasm 指南。系列清单共 81 项，`--engine` 逐项标出缺失文件。读取器会拒绝与安装不一致的明确补丁版本。
- 离线逐项验证了 UE 5.8.4（CL 58902052）的 21 个来源和 UE 5.9.0（CL 61469031）的 78 个来源，分别读到 13 和 70 份文本。两边各有 8 个蓝图资产提示转到编辑器读取。5.9 缺少 3 份 Wasm 文件，5.8 拒绝所有 60 个 5.9 专有 ID。
- 连接探针从插件清单读取客户端版本，校验 HTTP(S) 地址、JSON-RPC 请求 ID 与 MCP 初始化结果，兼容 JSON 和 SSE。普通网页和 HTTP 200 中的错误响应不再被判为成功。保留自定义路径末尾的斜杠，并支持带 BOM 的工程设置文件。
- 13 项单元测试通过。`--probe --json` 分别对临时 UE 5.8.4 和 5.9.0 空工程完成真实初始化，兼容 5.8 返回的空服务名称。未重装 Cursor 插件或在 Cursor 会话内调工具。
- 双语首页同步说明系列清单和本地安装的区别，协作说明改为仓库内可直接执行的检查步骤。本次未编译 UE 或修改用户工程。

## 0.1.3 — 2026-12-06

- 共用技能改为点名或任务匹配时查阅。普通对话及恢复会话跳过技能加载，实际提交前仍核对仓库约定。

## 0.1.2 — 2026-12-02

- 连接诊断改为**优先使用已配置地址**，不再先探默认 `8000`。新增 `skills/unreal-mcp/scripts/resolve_mcp_url.py`：按 `--url` → 环境变量 `UNREAL_MCP_URL` → Cursor 插件日志 origin → 工程 `EditorPerProjectUserSettings.ini` 的 `ServerPortNumber`/`ServerUrlPath` → 最后才回退 `http://127.0.0.1:8000/mcp`；支持 `--probe`。
- 更新 `unreal-mcp` 的 `SKILL.md`、`setup.md`、`operations.md`：写明探测顺序；补充 Cursor 在编辑器未就绪时连失败后需刷新 MCP 的说明。
- 验证：
  - `python -m unittest discover -s tests -v` 通过（含新增 `test_resolve_mcp_url.py`）。
  - 对本机 `UE_Country_VR`（ini 为 `ServerPortNumber=9999`）执行 `resolve_mcp_url.py --project ... --probe`：解析到 `http://127.0.0.1:9999/mcp` 且 initialize 成功；Cursor 日志亦显示插件 origin 为 `9999`（并非默认 8000）。

## 0.1.1 — 2026-11-30

- 补录插件 `0.1.0` 在运行中的编辑器上完成的只读验收，并准备公开仓库。技能正文和 `mcp.json` 没有改动。
- `plugin.json` 写入 `homepage` 与 `repository`：`https://github.com/liuli-zsl/cursor-unreal-engine-skills`。双语首页改为先克隆该仓库再复制到 Cursor local plugins，并给出 GitHub Issues。
- 验收（插件 `0.1.0`，记录于 `0.1.1`）：
  - UE 5.8.4（CL 58902052），自定义地址 `http://127.0.0.1:9999/mcp`：`list_toolsets`、`describe_toolset`、`call_tool` 可用。当前关卡 `/Temp/Untitled_1`，选中 Actor 为 `[]`，`ListSkills` 返回 20 个键，`GetSkills` 读回 Blueprint Basics 的 Python 正文和 PCG 图生成蓝图资产。离线读取器用 `UE 5.8` 安装对准了 `BlueprintBasicsSkill`。
  - UE 5.9.0（CL 60738873），同一地址：`list_toolsets` 返回 150 个工具集，实时工具列表含 `describe_toolsets`、`describe_tools`、`list_toolsets`、`call_tool` 共 70 个工具。`ListSkills` 返回 87 个键。`GetSkills` 读回 `unreal-log-triage`（5,499 字符）、`SequencerCameraSkill`（8,080 字符）和 PCG 图生成蓝图资产（10,114 字符）。选中 Actor 为 `[]`。离线读取器用 `UE 5.9` 安装对准了 `SequencerCameraSkill`。
  - 从 5.8 换到 5.9 后，Cursor 仍缓存 `describe_toolset`，调用返回 `Unknown tool: describe_toolset`。刷新 `unreal` 服务前，`list_toolsets` 和 `call_tool` 已经到达 5.9 编辑器。
  - 本机 8000 端口由其他进程占用，不是这两次编辑器会话。成功的连接使用的是 **Plugins → Configure** 中保存的 9999 地址。
- 发布说明：`v0.1.1` 是首次公开版本，包含 `0.1.0` 的插件内容。这是 Cursor 技能插件，安装方式是复制插件目录或从 GitHub 导入，不附带需要编译的 UE 模块。

## 0.1.0 — 2026-11-30

- 建立 Cursor 插件 `cursor-unreal-engine-skills`。四个技能、`shared.csv`、`ue5.9.csv` 与 `engine_workflows.py` 从 `antigravity-unreal-engine-skills` 0.1.8 迁入，对应 Epic 上游 `unreal-engine-skills-for-claude-code-plugin` 3.1.2 与 `codex-unreal-engine-skills` 0.1.8。
- 连接改为 Cursor 直接访问 Unreal Editor 的 Streamable HTTP。`mcp.json` 的服务器键为 `unreal`，地址使用插件变量 `UNREAL_MCP_URL`，默认 `http://127.0.0.1:8000/mcp`，在 **Plugins → Configure** 修改。同时连接多个编辑器时，在 `~/.cursor/mcp.json` 或项目 `.cursor/mcp.json` 中另加不同名的 `url`。
- 技能、setup 与 operations 中的宿主说明改为 Cursor。未迁入 Antigravity 的 Node 桥与设置页、Codex 的 `openai/settings`，以及 DeepSeek Harness 的端口表单。
- 仓库文档为根目录 `AGENTS.md`、`README.md`、`README.zh-CN.md` 与本变更记录。许可沿用 MIT，保留 `Copyright (c) 2026 Epic Games, Inc.`。图标来自 `dsh-unreal-engine-skills` 的 `logo.svg`。
- 验证（`0.1.0`）：
  - 静态检查：`python -m unittest discover -s tests -v` 通过 2 项。`shared.csv` 21 条数据，`ue5.9.csv` 57 条。`plugin.json`、`marketplace.json` 与 `mcp.json` 可解析。四个技能的 `name` 与目录名一致。仓库内 Markdown 相对链接可解析。`git check-ignore -v --no-index -- Tools/Docs/Plan/example.md` 命中 `/Tools/Docs/Plan/`。
  - 本机副本：`robocopy` 复制 15 个文件到 `%USERPROFILE%\.cursor\plugins\local\cursor-unreal-engine-skills`，退出码 1，SHA-256 与源码一致。
  - 未做的部分：没有重新加载 Cursor 窗口，因此没有观察到 `${UNREAL_MCP_URL}` 是否被替换为默认地址。没有对运行中的 Unreal Editor 做只读调用。
