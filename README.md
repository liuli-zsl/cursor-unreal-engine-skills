# Unreal Engine Skills for Cursor

English | [简体中文](README.zh-CN.md)

Use a local Cursor session to operate Unreal Editor through MCP, read version-matched built-in workflows for your project, or author toolsets and Unreal Agent Skills. This unofficial plugin adapts [Epic's Claude Code skills](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) and brings versioned UE workflow lookup into Cursor.

Version **0.1.5** supports **UE 5.8 and 5.9** in one plugin. Its three upstream-derived skills incorporate Epic's **3.1.2** update, ported from the Antigravity adaptation **0.1.8**. Connection checks prefer the **Plugins → Configure** URL and the project's MCP port before the first-setup `8000` default.

[Run editor Python with AI agents](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/python-agents.md). Check the engine version with a read-only script, then choose the matching toolset registration and test workflow.

## Install

Requires Cursor, and Python 3 (`python`) for the offline workflow reader. On Windows (PowerShell), clone the repository and copy the installable plugin directory into Cursor's local plugins folder:

```powershell
git clone https://github.com/liuli-zsl/cursor-unreal-engine-skills.git
cd cursor-unreal-engine-skills
robocopy plugins\cursor-unreal-engine-skills "$env:USERPROFILE\.cursor\plugins\local\cursor-unreal-engine-skills" /MIR /XD __pycache__
```

`robocopy` exit codes below `8` indicate success. Then run **Developer: Reload Window**.

You can also import the repository from **Customize → From GitHub Repository**. The repository root contains [`.cursor-plugin/marketplace.json`](.cursor-plugin/marketplace.json).

The plugin MCP server `unreal` connects directly to the Unreal Editor over Streamable HTTP. Its address is the plugin variable `UNREAL_MCP_URL`, which defaults to `http://127.0.0.1:8000/mcp`. Approval prompts show the server as `plugin-cursor-unreal-engine-skills-unreal`.

## Editor setup and first verification

1. Open the target project in Unreal Editor, enable **Unreal MCP** (`ModelContextProtocol`) and **All Toolsets** (or the individual toolsets you need), and restart the editor if prompted.
2. Confirm the MCP server is listening (UE 5.8 defaults auto-start to off; UE 5.9 defaults to on). To start it manually for the current session on port `8000`, run `ModelContextProtocol.StartServer 8000` in the editor console (`~`). See [setup.md](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/setup.md).
3. In a Cursor chat on the same machine as the editor, ask: **"Read the currently selected level actors using Unreal MCP without modifying the project."** A successful response returning an empty list means no actors are selected. If the editor started after Cursor loaded the plugin, refresh or reconnect the `unreal` server in Cursor's MCP settings.

When connected, use the tool catalog advertised by the running editor: UE 5.8 exposes `describe_toolset`, while UE 5.9 exposes `describe_toolsets` and `describe_tools`. With multiple editors open, assign distinct ports and verify the active project instance. See [`unreal-mcp`](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/SKILL.md) and [operations.md](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/operations.md).

A Cloud Agent or any agent running on another machine cannot reach the editor at `127.0.0.1`. Use Cursor on the same computer as Unreal Editor.

## Configure the endpoint and multiple editors

Open **Plugins → Configure** for this plugin and edit **Unreal MCP URL**. Cursor stores the saved value, so reinstalling or upgrading the plugin does not reset it. The installed [`mcp.json`](plugins/cursor-unreal-engine-skills/mcp.json) stays read-only; leave that file unchanged and set the variable instead. Restore the first-setup address by setting the field back to `http://127.0.0.1:8000/mcp`.

Run this from the repository root with your configured URL. A true `probe.ok` confirms MCP initialization. The probe rejects web pages and JSON-RPC errors. Use the read-only query above to verify the intended project.

```sh
python plugins/cursor-unreal-engine-skills/skills/unreal-mcp/scripts/resolve_mcp_url.py --url "http://127.0.0.1:8000/mcp" --probe --json
```

Only when connecting to multiple concurrently running editors at once:

1. Add a differently named Streamable HTTP entry in the user MCP config (`~/.cursor/mcp.json`) or the project MCP config (`.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "unreal-mcp-8001": {
      "url": "http://127.0.0.1:8001/mcp"
    }
  }
}
```

2. Leave the installed plugin `mcp.json` unchanged. Reinstalling or updating the plugin overwrites that directory.
3. Agents must edit `~/.cursor/mcp.json` or a project's `.cursor/mcp.json` only when you explicitly ask them to.

## Skills by source and engine version

One installation covers both engine series. Three skills adapt Epic's MIT-licensed plugin, and [`unreal-engine-workflows`](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/SKILL.md) adds offline and online lookup for engine-bundled workflows.

| Origin and workflow | UE 5.8 | UE 5.9 |
| --- | --- | --- |
| Epic GitHub · `unreal-mcp` (operate editor), `create-toolset` (author MCP tools), `unreal-skill` (author engine skills) | All three. Use class/asset formats for engine skills. | All three. Engine-side Markdown skills are also supported. |
| UE · editor foundations and Niagara | Blueprints, outdoor lighting, materials, skill authoring. Niagara fundamentals, Blueprint interaction, cleanup, custom HLSL, level placement, optimization and renderers. | Same 11 topics. |
| UE · Dataflow, Chaos Cloth and PCG assets | Dataflow graph editing and cloth conversion. PCG graph generation, instant level operations, asset lineups, Biome Core setup and diagnosis, mesh instancing, mesh partition and shape grammar. | Same 10 topics. |
| UE · additional editor and UI workflows | — | Actor placement, asset diff, source control, UMG basics, focus navigation, Editor Utility Widgets, runtime UI diagnosis, MVVM binding, Slate input, widget animation and widget documentation. |
| UE · Sequencer, audio, rendering and deformation | — | Sequencer core, bindings, camera, Control Rig, animation tools, gameplay, Director Blueprint, import/export and keyframing. Animation Mixer, MetaSound fundamentals, pages, performance, presets, recipes, trigger topology and workflow selection. Movie Render Graph and Queue, Scene Capture diagnostics, ML Deformer and Texture Graph. |
| UE · animation generation and customization | — | AnimGenOffline tracks in Sequencer, Kimodo pose generation and Mutable Customizable Object graphs. |
| UE · engine and platform Markdown | — | Build diagnosis, headless runs, log triage, build trimming and its six guides (measure, code, content, shaders, delivery, validate). Wasm deployment, performance and texture sets. |
| UE · PCG Markdown | — | PCG overview, debug, manual edits, performance, low-end devices, runtime setup and validation, including Landscape and MeshTerrain variants. |
| UE 5.9 host integrations | — | Canvas extension authoring (`unrealcanvas-extension-author`) and canvas-scoped skills depend on Canvas capabilities. Unreal Assistant uses the shared editor registry. [Host details](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/references/canvas-assistant.md) |

**Complete lists** · [21 shared built-in workflows](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/references/shared.csv) · [60 additional built-in workflows for 5.9](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/references/ue5.9.csv). UE 5.9 has 81 distinct catalog entries.

The UE 5.9 catalog spans multiple builds. Pass `--engine` to count files in a specific installation and flag absent entries with `[source missing]`. We found 21/21 files on UE 5.8.4 (CL 58902052) and 78/81 on UE 5.9.0 (CL 61469031), where the three Wasm guides were absent. Widget animation resolves to `EditorToolset` first and falls back to `WidgetAnimationToolset` on older builds. Use `ListSkills` to check what the project exposes.

### Offline workflow lookup

Run [`engine_workflows.py`](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py) directly with Python 3:

```sh
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --version 5.8
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --version 5.9 --show SequencerCameraSkill
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --engine "<target engine root>"
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --engine "<target engine root>" --show BlueprintBasicsSkill --source
```

## Security and authorization

The MCP connection can grant an agent broad live access to a running editor, including `ProgrammaticToolset.execute_tool_script` (arbitrary Python inside the editor process). Commit or shelve project changes before long MCP sessions and review diffs afterwards. See Epic's [security section](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin#security).

Compilation, Live Coding, and scripts that trigger compilation require explicit user authorization.

## Verification

The 0.1.4 endpoint probe completed MCP initialization on UE 5.8.4 and 5.9.0. The editor calls below were made with earlier versions.

| Scope | Result |
| --- | --- |
| Endpoint resolution (`0.1.2`) | `resolve_mcp_url.py` unit tests pass. Against a local project with `ServerPortNumber=9999`, `--probe` succeeds and prefers the configured URL over the `8000` default. |
| Static checks (`0.1.0`) | `python -m unittest discover -s tests -v` passed (`2` tests). `shared.csv` has `21` data rows and `ue5.9.csv` has `57`. Plugin, marketplace, and MCP JSON parse. Each skill `name` matches its directory. Relative Markdown links resolve. |
| Local plugin copy (`0.1.0`) | `robocopy` to `%USERPROFILE%\.cursor\plugins\local\cursor-unreal-engine-skills` exited `1` and copied `15` files. SHA-256 matches the source. Cursor loaded the plugin, its four skills, and the `unreal` server. |
| UE 5.8.4 read-only (`0.1.0`, port `9999`) | CL 58902052. `list_toolsets`, `describe_toolset`, and `call_tool` worked. The open level was `/Temp/Untitled_1`. Selected actors returned `[]`. `ListSkills` returned 20 keys. `GetSkills` read the Blueprint Basics Python skill and the PCG graph-generation Blueprint asset. |
| UE 5.9.0 read-only (`0.1.0`, port `9999`) | CL 60738873. `list_toolsets` returned 150 toolsets. `ListSkills` returned 87 keys. `GetSkills` read the log-triage Markdown skill (5,499 characters), the Sequencer camera Python skill (8,080 characters), and the PCG graph-generation Blueprint asset (10,114 characters). Selected actors returned `[]`. This editor advertises `describe_toolsets` and `describe_tools`. A Cursor session that still had the previous editor's `describe_toolset` received `Unknown tool` until that server is refreshed. `list_toolsets` and `call_tool` still reached this editor. |

See [Tools/Docs/CHANGELOG.md](Tools/Docs/CHANGELOG.md) for the version record.

## Project layout

| Path | Purpose |
| --- | --- |
| [`plugins/cursor-unreal-engine-skills/`](plugins/cursor-unreal-engine-skills/) | Installable plugin root (`.cursor-plugin/plugin.json`, `mcp.json`, `skills/`, `UPSTREAM.md`, `LICENSE`, `assets/logo.svg`). |
| [`.cursor-plugin/marketplace.json`](.cursor-plugin/marketplace.json) | Repository marketplace manifest for a later GitHub import. |
| [`tests/`](tests/) | Unit tests for the offline workflow reader (`test_engine_workflows.py`). |
| [`AGENTS.md`](AGENTS.md) | Maintenance conventions, Cursor constraints, and verification tiers. |
| [`Tools/Docs/CHANGELOG.md`](Tools/Docs/CHANGELOG.md) | Versioned change history and verification records. |

## Development and tests

Run the unit tests locally without triggering any UE build:

```sh
python -m unittest discover -s tests -v
```

## Related projects

- [EpicGames/unreal-engine-skills-for-claude-code-plugin](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) — upstream MIT-licensed Claude Code plugin.
- [antigravity-unreal-engine-skills](https://github.com/liuli-zsl/antigravity-unreal-engine-skills) (0.1.8) — sibling adaptation from which this plugin's four skills and workflow reader were ported.
- [codex-unreal-engine-skills](https://github.com/liuli-zsl/codex-unreal-engine-skills) (0.1.8) — sibling Codex adaptation that introduced the versioned workflow lookup.
- [dsh-unreal-engine-skills](https://github.com/liuli-zsl/dsh-unreal-engine-skills) (1.2.0) — sibling DeepSeek Harness bundle; the plugin icon comes from its `logo.svg`.

## Support

`liuli-zsl` maintains this Cursor adaptation. Report installation and connection problems in [GitHub Issues](https://github.com/liuli-zsl/cursor-unreal-engine-skills/issues).

## License

Maintained by `liuli-zsl`. This repository and installable plugin carry the MIT license with Epic Games' copyright notice ([`LICENSE`](LICENSE), [`plugins/cursor-unreal-engine-skills/LICENSE`](plugins/cursor-unreal-engine-skills/LICENSE), [`UPSTREAM.md`](plugins/cursor-unreal-engine-skills/UPSTREAM.md)). This is an unofficial adaptation and is not affiliated with or endorsed by Epic Games.
