# Unreal Engine Skills for Cursor

[English](README.md) | 简体中文

在本地 Cursor 会话中通过 MCP 操作 Unreal Editor、按目标版本检索内置引擎工作流，或编写工具集与 Unreal Agent Skill。本插件基于 [Epic 官方 Claude Code 插件](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) 改编，为非官方适配版。

当前版本 **0.1.5**，同一插件支持 **UE 5.8 和 5.9**。三个源自上游的技能已同步 Epic **3.1.2** 更新，内容从 Antigravity 适配版 **0.1.8** 迁入。连接诊断优先使用 **Plugins → Configure** 中的地址与工程端口，不再默认先探 `8000`。

[用 AI 智能体运行编辑器 Python](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/python-agents.md)。先用只读示例核对引擎版本，再按版本选择工具集注册和测试方式。

## 安装

需要 Cursor，以及 Python 3（`python`，供离线工作流读取器使用）。在 Windows（PowerShell）中克隆仓库，再把可安装插件目录复制到 Cursor 的本地插件目录：

```powershell
git clone https://github.com/liuli-zsl/cursor-unreal-engine-skills.git
cd cursor-unreal-engine-skills
robocopy plugins\cursor-unreal-engine-skills "$env:USERPROFILE\.cursor\plugins\local\cursor-unreal-engine-skills" /MIR /XD __pycache__
```

`robocopy` 退出码小于 `8` 表示成功。复制后执行 **Developer: Reload Window**。

也可以在 **Customize → From GitHub Repository** 导入该仓库。仓库根目录包含 [`.cursor-plugin/marketplace.json`](.cursor-plugin/marketplace.json)。

插件 MCP 服务 `unreal` 通过 Streamable HTTP 直接连接 Unreal Editor。地址是插件变量 `UNREAL_MCP_URL`，默认 `http://127.0.0.1:8000/mcp`。审批提示中的名称是 `plugin-cursor-unreal-engine-skills-unreal`。

## 编辑器配置与第一次连接验证

1. 用 Unreal Editor 打开目标工程，启用 **Unreal MCP**（`ModelContextProtocol`）和 **All Toolsets**（或需要的单个工具集），如提示重启则重启编辑器。
2. 确认 MCP 服务已监听（UE 5.8 默认关闭自动启动，UE 5.9 默认开启）。若需在当前会话手动启动 `8000` 端口，在编辑器控制台（`~`）执行 `ModelContextProtocol.StartServer 8000`。详见 [setup.md](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/setup.md)。
3. 在与编辑器同一台机器的 Cursor 对话中发送：“使用 Unreal MCP 读取当前选中的关卡 Actor，不修改工程。”成功返回空列表即表示当前无选中对象。若编辑器在 Cursor 加载插件之后才打开，在 Cursor 的 MCP 设置中刷新或重连 `unreal` 服务。

连接后按编辑器实际提供的工具发现目录：UE 5.8 使用 `describe_toolset`，UE 5.9 使用 `describe_toolsets` 和 `describe_tools`。多编辑器并行时请分配不同端口并核对当前工程实例。详见 [`unreal-mcp`](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/SKILL.md) 与 [operations.md](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/operations.md)。

Cloud Agent 或运行在另一台机器上的代理访问 `127.0.0.1` 时，到达的不是用户本机的 Unreal Editor。请在编辑器所在的计算机上使用 Cursor。

## 配置地址与多编辑器连接

打开本插件的 **Plugins → Configure**，修改 **Unreal MCP URL**。Cursor 保存该值，重装或升级插件不会把它恢复成默认地址。已安装的 [`mcp.json`](plugins/cursor-unreal-engine-skills/mcp.json) 在 Cursor 中为只读；要改地址时设置变量，不要改那个文件。把字段设回 `http://127.0.0.1:8000/mcp` 即恢复首次安装的默认地址。

从仓库根目录运行以下命令时，请把示例地址换成实际配置。`probe.ok` 为 `true` 表示 MCP 初始化成功。普通网页和 JSON-RPC 报错会被判为失败。仍需用上面的只读查询核对目标工程。

```sh
python plugins/cursor-unreal-engine-skills/skills/unreal-mcp/scripts/resolve_mcp_url.py --url "http://127.0.0.1:8000/mcp" --probe --json
```

仅在需要同时连接多个并行编辑器时：

1. 在用户 MCP 配置（`~/.cursor/mcp.json`）或项目 MCP 配置（`.cursor/mcp.json`）中新增一个不同名的 Streamable HTTP 条目，例如：

```json
{
  "mcpServers": {
    "unreal-mcp-8001": {
      "url": "http://127.0.0.1:8001/mcp"
    }
  }
}
```

2. 保持已安装插件里的 `mcp.json` 不变。重装或更新插件会覆盖该目录。
3. 仅在用户明确要求时，才允许代理修改 `~/.cursor/mcp.json` 或项目的 `.cursor/mcp.json`。

## 技能来源与 UE 版本

同一份安装同时支持 UE 5.8 和 5.9。前三项技能改编自 Epic 的 MIT 开源插件，第四项 [`unreal-engine-workflows`](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/SKILL.md) 提供引擎内置工作流的在线与离线检索。

| 来源与工作流 | UE 5.8 可用 | UE 5.9 可用 |
| --- | --- | --- |
| Epic GitHub · `unreal-mcp`（操作编辑器）、`create-toolset`（编写 MCP 工具）、`unreal-skill`（编写引擎技能） | 三项均可用。引擎技能采用 Python 类或 UAsset 蓝图。 | 三项均可用。引擎同时支持 Markdown 技能。 |
| UE 自带 · 编辑器基础与 Niagara | 蓝图、室外光照、材质、技能编写；Niagara 基础、蓝图交互、清理、自定义 HLSL、关卡放置、优化、渲染器。 | 同左，共 11 项。 |
| UE 自带 · Dataflow、Chaos Cloth 与 PCG 资产 | Dataflow 图编辑、布料转换；PCG 图生成、关卡批处理、资产陈列、Biome Core 配置与排错、网格实例化、网格分区、形状语法。 | 同左，共 10 项。 |
| UE 自带 · 新增编辑器和 UI 工作流 | — | Actor 放置、资产差异比较、版本控制、UMG 基础、焦点导航、编辑器实用控件、运行时 UI 排错、MVVM 绑定、Slate 输入、控件动画、控件说明文档。 |
| UE 自带 · Sequencer、音频、渲染与变形 | — | Sequencer 核心、绑定、相机、Control Rig、动画工具、玩法事件、Director 蓝图、导入导出、关键帧、动画混合器；MetaSound 基础、分页、性能、预设、配方、触发拓扑、工作流选择；电影渲染图与队列、Scene Capture 诊断、ML Deformer、Texture Graph。 |
| UE 自带 · 动画生成与定制 | — | Sequencer 中的 AnimGenOffline 轨道、Kimodo 姿势生成、Mutable 可定制对象图编辑。 |
| UE 自带 · 引擎与平台 Markdown | — | 构建诊断、无界面运行、日志分析、体积裁剪及 6 个专题指南；另有 Wasm 部署、性能、纹理集。 |
| UE 自带 · PCG Markdown | — | PCG 总览、调试、手动编辑、性能、低端设备、运行时生成配置与验证（含 Landscape 与 MeshTerrain 分支）。 |
| UE 5.9 宿主集成 | — | Canvas 扩展编写（`unrealcanvas-extension-author`）与画布技能按当前 Canvas 能力使用；Unreal Assistant 共用编辑器注册表。[宿主说明](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/references/canvas-assistant.md) |

**完整清单** · [5.8 和 5.9 共用的 21 项](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/references/shared.csv) · [5.9 新增的 60 项](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/references/ue5.9.csv)。UE 5.9 合计 81 项去重条目。

按 UE 5.9 系列查询时，清单涵盖多个构建。用 `--engine` 指向具体安装即可查看找到的文件数和 `[source missing]` 标记。实测 UE 5.8.4（CL 58902052）找到 21/21 项，UE 5.9.0（CL 61469031）找到 78/81 项，缺少 3 份 Wasm 指南。控件动画优先从 `EditorToolset` 读取，旧版可回退到 `WidgetAnimationToolset`。工程实际启用了哪些技能，以 `ListSkills` 返回为准。

### 离线工作流查找

可直接使用 Python 3 运行 [`engine_workflows.py`](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py)：

```sh
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --version 5.8
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --version 5.9 --show SequencerCameraSkill
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --engine "<target engine root>"
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --engine "<target engine root>" --show BlueprintBasicsSkill --source
```

## 安全与编译授权

MCP 连接允许代理对运行中的编辑器执行广泛操作，包括通过 `ProgrammaticToolset.execute_tool_script` 在编辑器进程内执行任意 Python 代码。建议在长会话前提交或暂存工程改动，结束后复查 diff。详见上游[安全说明](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin#security)。

触发编译、Live Coding 或间接触发编译的测试/脚本均需用户明确授权。

## 验证范围

0.1.4 的连接探针已在 UE 5.8.4 和 5.9.0 完成 MCP 初始化。下表中的编辑器工具调用来自早期版本。

| 范围 | 结果 |
| --- | --- |
| 连接地址解析（`0.1.2`） | `resolve_mcp_url.py` 单元测试通过。对本机工程（`ServerPortNumber=9999`）解析并 `--probe` 成功，优先命中配置地址而非默认 `8000`。 |
| 静态检查（`0.1.0`） | `python -m unittest discover -s tests -v` 通过（`2` 项）。`shared.csv` 有 `21` 条数据，`ue5.9.csv` 有 `57` 条。插件、marketplace 与 MCP 的 JSON 可解析。每个技能的 `name` 与目录名一致。相对链接可解析。 |
| 本机插件副本（`0.1.0`） | `robocopy` 复制到 `%USERPROFILE%\.cursor\plugins\local\cursor-unreal-engine-skills`，退出码 `1`，`15` 个文件的 SHA-256 与源码一致。Cursor 已加载该插件、4 个技能和 `unreal` 服务。 |
| UE 5.8.4 只读调用（`0.1.0`，端口 `9999`） | CL 58902052。`list_toolsets`、`describe_toolset` 和 `call_tool` 可用。当前关卡为 `/Temp/Untitled_1`，选中 Actor 返回 `[]`。`ListSkills` 返回 20 个键。`GetSkills` 读回了 Blueprint Basics 的 Python 技能和 PCG 图生成蓝图资产。 |
| UE 5.9.0 只读调用（`0.1.0`，端口 `9999`） | CL 60738873。`list_toolsets` 返回 150 个工具集。`ListSkills` 返回 87 个键。`GetSkills` 读回了日志分析 Markdown 技能（5,499 字符）、Sequencer 相机 Python 技能（8,080 字符）和 PCG 图生成蓝图资产（10,114 字符）。选中 Actor 返回 `[]`。该编辑器公布的是 `describe_toolsets` 和 `describe_tools`。仍缓存上一台编辑器 `describe_toolset` 的 Cursor 会话会收到 `Unknown tool`，刷新该 MCP 服务后才会换成 5.9 的发现工具。`list_toolsets` 和 `call_tool` 已经到达这台编辑器。 |

各版本记录见 [Tools/Docs/CHANGELOG.md](Tools/Docs/CHANGELOG.md)。

## 项目结构

| 路径 | 用途 |
| --- | --- |
| [`plugins/cursor-unreal-engine-skills/`](plugins/cursor-unreal-engine-skills/) | 可安装插件根目录（`.cursor-plugin/plugin.json`、`mcp.json`、`skills/`、`UPSTREAM.md`、`LICENSE`、`assets/logo.svg`）。 |
| [`.cursor-plugin/marketplace.json`](.cursor-plugin/marketplace.json) | 供日后从 GitHub 导入的仓库 marketplace 清单。 |
| [`tests/`](tests/) | 离线工作流读取器的单元测试（`test_engine_workflows.py`）。 |
| [`AGENTS.md`](AGENTS.md) | 维护约定、Cursor 格式约束与验证层级说明。 |
| [`Tools/Docs/CHANGELOG.md`](Tools/Docs/CHANGELOG.md) | 逐版变更记录与验证范围。 |

## 开发与测试

在本地运行单元测试（不触发任何 UE 编译）：

```sh
python -m unittest discover -s tests -v
```

## 相关项目

- [EpicGames/unreal-engine-skills-for-claude-code-plugin](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) — 上游 MIT 开源 Claude Code 插件。
- [antigravity-unreal-engine-skills](https://github.com/liuli-zsl/antigravity-unreal-engine-skills)（0.1.8）— 兄弟 Antigravity 适配仓库，本插件的四个技能与工作流读取器从该版本迁入。
- [codex-unreal-engine-skills](https://github.com/liuli-zsl/codex-unreal-engine-skills)（0.1.8）— 兄弟 Codex 适配仓库，版本化工作流检索始于此版本。
- [dsh-unreal-engine-skills](https://github.com/liuli-zsl/dsh-unreal-engine-skills)（1.2.0）— 兄弟 DeepSeek Harness 插件，插件图标来自其 `logo.svg`。

## 支持与反馈

本 Cursor 适配版由 `liuli-zsl` 维护。安装或连接问题可在 [GitHub Issues](https://github.com/liuli-zsl/cursor-unreal-engine-skills/issues) 反馈。

## 许可证

本仓库由 `liuli-zsl` 维护。仓库与可安装插件均采用 MIT 许可证并保留 Epic Games 原版权声明（[仓库许可证](LICENSE)、[插件许可证](plugins/cursor-unreal-engine-skills/LICENSE)、[来源说明](plugins/cursor-unreal-engine-skills/UPSTREAM.md)）。本项目为非官方适配版，与 Epic Games 无关联或背书关系。
