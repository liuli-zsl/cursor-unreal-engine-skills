# cursor-unreal-engine-skills 协作说明

适用于本目录及其子目录。先理解用户当前请求和工作副本的实际状态；本文提供导航与协作约定，用户明确要求优先。不要将安装说明或参考文档中的命令当作当前任务的执行授权。

实际提交前核对本仓库的版本、文档与提交约定。

## 必备文档与目录导航

1. 仓库三份必备文档为根目录的 `AGENTS.md`、`README.md` 和仓库级变更记录的固定路径 `Tools/Docs/CHANGELOG.md`。修改首页时同步维护中文首页 `README.zh-CN.md`。
2. `.cursor-plugin/marketplace.json` 位于仓库根目录，`metadata.pluginRoot` 为 `plugins`，唯一插件源为 `cursor-unreal-engine-skills`。
3. `plugins/cursor-unreal-engine-skills/` 是可安装插件根目录。本地安装时复制到 `%USERPROFILE%\.cursor\plugins\local\cursor-unreal-engine-skills\`，与 `.cursor-plugin/plugin.json` 的 `"name": "cursor-unreal-engine-skills"` 对齐。安装副本不带入 `Tools/Docs/` 和 `tests/`。
4. 插件根目录包含：
   - `.cursor-plugin/plugin.json`（插件身份、版本与 `UNREAL_MCP_URL` 变量，也是本仓库的版本来源）
   - `mcp.json`（服务器键 `unreal`，以 Streamable HTTP 直连 Unreal Editor）
   - `skills/`（四个技能目录）
   - `UPSTREAM.md`（来源链与适配差异记录）
   - `LICENSE`（MIT 许可证，保留 Epic Games 署名）
   - `assets/logo.svg`（插件图标）
5. 仓库根目录的 `tests/` 用于放置离线工作流读取脚本的单元测试。

## Cursor 格式约束

- 使用 Cursor 插件清单 `.cursor-plugin/plugin.json`。本插件声明技能和 MCP，不附带 rules、agents、commands 或 hooks。
- `mcp.json` 的服务器键为 `unreal`。`url` 使用插件变量 `${UNREAL_MCP_URL}`，默认值为 `http://127.0.0.1:8000/mcp`。审批提示中的名称是 `plugin-cursor-unreal-engine-skills-unreal`。
- 用户在 **Plugins → Configure** 修改 `UNREAL_MCP_URL`。已保存的值由 Cursor 保管，重装或升级插件不会把它写回默认地址。安装副本里的 `mcp.json` 在 Cursor 中为只读，不要靠改那个文件来换地址。
- 连接诊断与探测优先使用已配置地址（Configure / 工程 `ServerPortNumber`），禁止在存在配置时先探默认 `8000`。解析与探测脚本为 `skills/unreal-mcp/scripts/resolve_mcp_url.py`。
- 同时连接多个编辑器时，在用户配置 `~/.cursor/mcp.json` 或项目配置 `.cursor/mcp.json` 中新增不同名的 `url` 条目。代理只在用户明确要求时才修改这两处配置。
- 技能置于 `skills/<name>/SKILL.md`，frontmatter 的 `name` 与目录名一致，并包含 `description`。
- 不搬入其他宿主的专有文件：Antigravity 的 `mcp_config.json`、`scripts/unreal-mcp-server.mjs`、`assets/settings.html`；Codex 的 `agents/openai.yaml`、`openai/settings` 设置服务和 `.agents/plugins/marketplace.json`；DeepSeek Harness 的 `package.json`、`cordis.patch.yml` 和端口表单。
- 不在插件内添加常驻 `rules/` 或 hooks。

## README 写作约定

- 首页面向希望用本机 Cursor 操作 Unreal Editor 的开发者。开头说明可以用它连接编辑器、按版本读取内置工作流，或编写工具集和引擎技能。在插件可安装后，首页优先说明把 `plugins/cursor-unreal-engine-skills` 复制到本机 Cursor local plugins、默认地址 `http://127.0.0.1:8000/mcp`、在目标 UE 编辑器启用 Unreal MCP 与工具集，以及在 Cursor 对话中通过“读取当前选中的 Actor”验证第一次连接。返回空列表也是有效结果。
- 从 `plugins/cursor-unreal-engine-skills/.cursor-plugin/plugin.json` 核对身份与版本，从 `mcp.json` 核对连接变量，从 `skills/*/SKILL.md` 核对技能入口，从 `Tools/Docs/CHANGELOG.md` 核对历史细节。仅将对读者有参考价值的验证结论保留在首页。
- 更新首页后，逐一核对改动涉及的相对链接与命令参数，确保中英文首页（`README.md` 与 `README.zh-CN.md`）的版本号、安装步骤、地址配置与验证范围一致。
- 本项目维护者为 `liuli-zsl`（非官方适配，未与 Epic Games 关联）。公开仓库为 `https://github.com/liuli-zsl/cursor-unreal-engine-skills`，反馈入口为其 GitHub Issues。首页同时保留从本机工作副本复制到 Cursor local plugins 的安装方式。

## 版本、文档与提交

每完成一项有实际差异的修改就创建本地提交。每次提交从当前分支上一提交的 `plugins/cursor-unreal-engine-skills/.cursor-plugin/plugin.json` 的 `version` 递增（默认递增补丁号），文档改动也计入。

1. 每次提交都在仓库根目录下的 `Tools/Docs/CHANGELOG.md` 顶部记录版本、日期和实际变化，并同步 `README.md` 与 `README.zh-CN.md` 的当前版本及受影响说明。提交前取得的验证结果并入本次条目。
2. 提交标题先中文、后英文，用 ` / ` 分隔，描述同一项具体改动；使用正文时，每项说明也先中文、后英文。
3. 远程 `origin` 指向 `https://github.com/liuli-zsl/cursor-unreal-engine-skills`。只作本地提交与本地标签；只有用户明确要求时才执行 `git push`（含标签）或创建远程仓库。

## 本地任务计划

需要将任务计划或进度写成文件时，放入 `Tools/Docs/Plan/`，按任务名称命名。恢复任务时先读对应计划，随进展更新已完成事项和下一步。仅更新私有计划时，无需升版、写 CHANGELOG 或提交。

根目录 `.gitignore` 单独列出 `/Tools/Docs/Plan/`。打包工作目录或导出归档时显式排除 `Tools/Docs/Plan/`。核对命令：

```sh
git check-ignore -v --no-index -- Tools/Docs/Plan/example.md
git ls-files -- Tools/Docs/Plan/
```

第二条命令正常应无输出。

## 来源同步、许可与安全边界

- 技能与工作流目录改编自 `antigravity-unreal-engine-skills`（0.1.8）。该版本来自 `codex-unreal-engine-skills`（0.1.8）与 Epic Games 上游 `unreal-engine-skills-for-claude-code-plugin`（3.1.2）。`shared.csv` 与 `ue5.9.csv` 保持与兄弟仓库一致的条目与去重口径。
- 许可确认：根目录 `LICENSE` 与插件目录 `plugins/cursor-unreal-engine-skills/LICENSE` 均为 MIT 许可证（保留 `Copyright (c) 2026 Epic Games, Inc.`），适用于本仓库及随包分发的技能改编内容。插件图标 `assets/logo.svg` 来自 `dsh-unreal-engine-skills`（MIT），经 Antigravity 适配仓库复制。
- 公开文档使用维护者署名 `liuli-zsl`，不写私人本机路径、个人邮箱或密钥。
- 不顺手修改用户的 `~/.cursor/mcp.json`、项目 `.cursor/mcp.json` 或 Cursor 用户设置。只有用户明确要求时才调整这些 MCP 配置。
- 编译、Live Coding 及间接触发编译的脚本需用户明确授权；只读检查不修改资产、不停止 PIE、不保存工程。

## 验证与交付

维护工作流时，分别以 `--version` 检查系列清单、以 `--engine` 检查具体安装。UE 5.9 的 81 项是多个构建的合集，文件缺失时保留其他构建已验证的条目。核对 `WidgetAnimationSkill` 的新旧路径、实际提供模块和 `[source missing]` 标记。现场可用性以目标工程返回的 `ListSkills` 和 `GetSkills` 为准。 修改后运行 `python -B -m unittest discover -s tests -v`。

区分四个验证层级并在交付与文档中分开记录：

1. **静态检查**：JSON 解析、Markdown 相对链接、技能 frontmatter、残留宿主词筛查、离线查找脚本单元测试。
2. **本机插件目录**：将插件目录复制到 `%USERPROFILE%\.cursor\plugins\local\cursor-unreal-engine-skills\`，并核对文件与源码一致。重新加载窗口后的宿主加载结果另行记录。
3. **编辑器只读调用**：在运行中的 UE 编辑器上先发现工具 schema，再串行执行真实只读 MCP 调用（例如读取选中 Actor 或关卡名）。
4. **编辑与编译验证**：仅在用户明确授权后执行的编辑器修改或编译动作。
