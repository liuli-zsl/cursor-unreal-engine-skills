"""Version and source-selection regressions for the shipped workflow reader."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PACKAGE = Path(__file__).resolve().parents[1] / "plugins" / "cursor-unreal-engine-skills"
SKILL = PACKAGE / "skills" / "unreal-engine-workflows"


def lookup(*args):
    return subprocess.run(
        [sys.executable, str(SKILL / "scripts" / "engine_workflows.py"), *map(str, args)],
        capture_output=True, encoding="utf-8", check=False,
    )


class EngineWorkflowsTest(unittest.TestCase):
    def test_entry_selection_by_version(self):
        common = "BlueprintBasicsSkill"
        extra = "/Skills/Engine/unreal-log-triage"
        for version in ("5.8.4", "5.9.0"):
            self.assertEqual(lookup("--version", version, "--show", common).returncode, 0)
        self.assertNotEqual(lookup("--version", "5.8", "--show", extra).returncode, 0)
        self.assertEqual(lookup("--version", "5.9", "--show", extra).returncode, 0)
        self.assertNotEqual(lookup("--version", "5.10", "--show", common).returncode, 0)
        self.assertNotEqual(lookup("--show", common).returncode, 0)

    def test_catalog_covers_both_59_layouts_and_keeps_58_separate(self):
        shared = lookup("--version", "5.8")
        combined = lookup("--version", "5.9")
        self.assertEqual(shared.returncode, 0, shared.stderr)
        self.assertEqual(combined.returncode, 0, combined.stderr)
        ids = {line.split("\t")[0] for line in combined.stdout.splitlines()[1:]}
        self.assertEqual(len(ids), 81)
        self.assertEqual(len(shared.stdout.splitlines()[1:]), 21)
        for name in ("AnimGenOfflineSkill", "KimodoSkill", "MutableGraphEditingSkill",
                     "WidgetAnimationSkill", "/Skills/Platforms/Wasm/web-deploy"):
            self.assertIn(name, ids)
            self.assertNotIn(name, shared.stdout)

    def test_installation_selects_widget_provider_and_reports_missing_sources(self):
        with tempfile.TemporaryDirectory() as sandbox:
            engine = Path(sandbox) / "Engine"
            (engine / "Build").mkdir(parents=True)
            (engine / "Build/Build.version").write_text(
                '{"MajorVersion":5,"MinorVersion":9,"PatchVersion":0}', encoding="utf-8"
            )
            args = ("--engine", engine, "--show", "WidgetAnimationSkill", "--source")
            for provider, package in (("WidgetAnimationToolset", "widget_animation_toolset"),
                                      ("EditorToolset", "editor_toolset")):
                path = engine / f"Plugins/Experimental/Toolsets/{provider}/Content/Python/{package}/skills/widget_animation.py"
                path.parent.mkdir(parents=True)
                path.write_text(f"class WidgetAnimationSkill:\n    instructions = '{provider} guide'\n", encoding="utf-8")
                result = lookup(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"| {provider} |", result.stdout)
                self.assertIn(f"{provider} guide", result.stdout)
            listing = lookup("--engine", engine)
            self.assertIn("1/81 source files found", listing.stdout)
            self.assertIn("WidgetAnimationSkill\tEditorToolset", listing.stdout)
            wasm = "/Skills/Platforms/Wasm/web-deploy"
            self.assertIn(f"{wasm}\tWasm\t[source missing]", listing.stdout)
            missing = lookup("--engine", engine, "--show", wasm, "--source")
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("Missing from the selected installation", missing.stderr)
            self.assertEqual(missing.stdout, "")

    def test_explicit_patch_must_match_build_version(self):
        with tempfile.TemporaryDirectory() as sandbox:
            root = Path(sandbox)
            (root / "Build").mkdir()
            build = root / "Build/Build.version"
            for patch in (4, "4", -1, True):
                build.write_text(json.dumps({"MajorVersion": 5, "MinorVersion": 8, "PatchVersion": patch}), encoding="utf-8")
                result = lookup("--engine", root, "--version", "5.8.3")
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                if patch == 4:
                    self.assertIn("5.8.4", result.stderr)
                    for version in ("5.8", "5.8.4"):
                        self.assertEqual(lookup("--engine", root, "--version", version).returncode, 0)

    def test_selected_installation_controls_the_source(self):
        with tempfile.TemporaryDirectory() as sandbox:
            # A misleading directory name must never select the other series.
            installation = Path(sandbox) / "UE_5.9"
            engine = installation / "Engine"
            (engine / "Build").mkdir(parents=True)
            (engine / "Build/Build.version").write_text(
                json.dumps({"MajorVersion": 5, "MinorVersion": 8}), encoding="utf-8"
            )
            path = engine / "Plugins/Experimental/Toolsets/EditorToolset/Content/Python/editor_toolset/skills/blueprint_basics.py"
            path.parent.mkdir(parents=True)
            path.write_text(
                "raise AssertionError('engine files must not execute')\n"
                "GUIDE = 'Local 5.8 instructions'\n"
                "class BlueprintBasicsSkill:\n    instructions = GUIDE\n", encoding="utf-8",
            )
            for root in (installation, engine):
                result = lookup("--engine", root, "--show", "BlueprintBasicsSkill", "--source")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("UE 5.8", result.stdout)
                self.assertIn("Local 5.8 instructions", result.stdout)
                self.assertNotIn("AssertionError", result.stdout)
            mismatch = lookup("--engine", engine, "--version", "5.9", "--show", "BlueprintBasicsSkill")
            self.assertNotEqual(mismatch.returncode, 0)
            self.assertNotIn("Local 5.8 instructions", mismatch.stdout)


if __name__ == "__main__":
    unittest.main()
