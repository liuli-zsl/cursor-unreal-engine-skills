# Upstream and adaptation

Origin chain:

1. [EpicGames/unreal-engine-skills-for-claude-code-plugin](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) — upstream 3.1.2 (`0e27bde2b55c5d3f6948532f4296aaa3654d8f4b`) and reviewed 3.1.1 (`a6aa73ada02a9fb1f5415bec491f9942c519b297`).
2. `codex-unreal-engine-skills` 0.1.8 — Codex adaptation of Epic's skills plus the versioned `unreal-engine-workflows` lookup for UE 5.8 and 5.9.
3. `antigravity-unreal-engine-skills` 0.1.8 — Antigravity adaptation used as the source for this port.
4. `cursor-unreal-engine-skills` 0.1.2 — this Cursor adaptation (plugin directory and manifest `name`: `cursor-unreal-engine-skills`). Version 0.1.1 records the later read-only checks against UE 5.8.4 and UE 5.9.0; it does not change the skill text or the MCP connection.

This is an unofficial local adaptation, not an official Epic Games or Cursor distribution.
The upstream MIT license is preserved verbatim in `LICENSE`. The original C++ and Python fenced examples in `create-toolset` and `unreal-skill` are retained. The plugin icon `assets/logo.svg` comes from `dsh-unreal-engine-skills` (MIT) by way of the Antigravity adaptation.

## Changes for Cursor

- Replaced the Antigravity plugin manifest and `mcp_config.json` with a Cursor plugin manifest at `.cursor-plugin/plugin.json` and a root `.cursor-plugin/marketplace.json` whose `pluginRoot` is `plugins`.
- Connects directly to Unreal Editor over Streamable HTTP. `mcp.json` declares the server key `unreal` with `url` set to the plugin variable `${UNREAL_MCP_URL}`. The variable defaults to `http://127.0.0.1:8000/mcp`. Users change it under **Plugins → Configure**. Cursor keeps that saved value across reinstalls, and the installed `mcp.json` stays read-only.
- Additional simultaneous editors use a differently named `url` entry in `~/.cursor/mcp.json` or the project's `.cursor/mcp.json`.
- Updated skill, setup, and operations guidance for Cursor's MCP discovery, the Configure variable, and offline workflow lookup from the installed skill directory.
- Added `skills/unreal-mcp/scripts/resolve_mcp_url.py` so connection probes resolve Configure / project port before the UE first-setup `8000` default.
- Kept task-scoped guidance only (no hooks, no always-on rules, and no bundled build/test/cook runner). Did not carry over the Antigravity Node bridge, settings page, or the Codex and DeepSeek Harness settings services.

## Built-in workflows in 0.1.0

The three client entries `unreal-mcp`, `create-toolset`, and `unreal-skill` adapt Epic's MIT-licensed repository above. The [versioned workflow lookup](skills/unreal-engine-workflows/SKILL.md), its Python reader, and its catalog summaries come from `antigravity-unreal-engine-skills` 0.1.8, which matches `codex-unreal-engine-skills` 0.1.8.

The [shared catalog](skills/unreal-engine-workflows/references/shared.csv) was checked in the upstream adaptation against UE 5.8.4 (CL 58902052) and 5.9.0 (CL 60738873), and the [5.9 additions](skills/unreal-engine-workflows/references/ue5.9.csv) against UE 5.9.0. Each entry identifies its provider and an exact path under that installation's `Engine/`. The catalog counts each workflow once (PCG graph generation includes its native parent, and the 11 C++ readers for PCG Markdown represent the same 11 documents). The 0.1.0 port did not repeat the full source-path audit. Version 0.1.1 records read-only sessions on UE 5.8.4 (CL 58902052) and UE 5.9.0 (CL 60738873): toolset and skill lists, selected-actor reads, and retrieved Python, Blueprint, and UE 5.9 Markdown instructions.

The [Canvas integration notes](skills/unreal-engine-workflows/references/canvas-assistant.md) cover the bundled Canvas 0.24.0 authoring skill and Assistant registry access. The public plugin distributes original guidance and source locators. Epic's engine files, Blueprint assets, and Canvas service package stay in the user's installation under the applicable [Unreal Engine terms](https://www.unrealengine.com/en-US/eula/unreal).

## UE 5.9 catalog update (2026-12-14)

The [5.9 catalog](skills/unreal-engine-workflows/references/ue5.9.csv) combines builds. CL 61469031 adds AnimGenOffline, Kimodo and Mutable to the coverage recorded for CL 60738873. Widget animation moved to EditorToolset. The reader also recognizes the older WidgetAnimationToolset path. The three Wasm guides were present in the earlier installation and absent in the later one. The two catalogs now cover 81 distinct topics across UE 5.9 installations, including the 21 shared with UE 5.8. Only original summaries and relative paths are bundled.
