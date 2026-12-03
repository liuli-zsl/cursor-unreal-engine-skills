"""Resolution order for Unreal MCP URL discovery."""

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "plugins"
    / "cursor-unreal-engine-skills"
    / "skills"
    / "unreal-mcp"
    / "scripts"
    / "resolve_mcp_url.py"
)


def load_module():
    spec = importlib.util.spec_from_file_location("resolve_mcp_url", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class ResolveMcpUrlTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()

    def test_explicit_url_wins(self):
        url, source = self.mod.resolve_url("http://127.0.0.1:9999/mcp", allow_default=True)
        self.assertEqual(url, "http://127.0.0.1:9999/mcp")
        self.assertEqual(source, "--url")

    def test_env_before_default(self):
        previous = os.environ.get("UNREAL_MCP_URL")
        os.environ["UNREAL_MCP_URL"] = "http://127.0.0.1:9999/mcp"
        try:
            url, source = self.mod.resolve_url(allow_default=True)
            self.assertEqual(url, "http://127.0.0.1:9999/mcp")
            self.assertEqual(source, "env UNREAL_MCP_URL")
        finally:
            if previous is None:
                os.environ.pop("UNREAL_MCP_URL", None)
            else:
                os.environ["UNREAL_MCP_URL"] = previous

    def test_project_ini_before_default(self):
        previous = os.environ.pop("UNREAL_MCP_URL", None)
        try:
            with tempfile.TemporaryDirectory() as sandbox:
                ini = (
                    Path(sandbox)
                    / "Saved"
                    / "Config"
                    / "WindowsEditor"
                    / "EditorPerProjectUserSettings.ini"
                )
                ini.parent.mkdir(parents=True)
                ini.write_text(
                    "[/Script/ModelContextProtocolEngine.ModelContextProtocolSettings]\n"
                    "ServerUrlPath=/mcp\n"
                    "ServerPortNumber=9999\n"
                    "bAutoStartServer=True\n",
                    encoding="utf-8",
                )
                # Avoid Cursor logs dominating when present on the developer machine.
                original = self.mod.read_cursor_log_url
                self.mod.read_cursor_log_url = lambda: (None, "no logs")
                try:
                    url, source = self.mod.resolve_url(project=Path(sandbox), allow_default=True)
                finally:
                    self.mod.read_cursor_log_url = original
                self.assertEqual(url, "http://127.0.0.1:9999/mcp")
                self.assertIn("project ini", source)
        finally:
            if previous is not None:
                os.environ["UNREAL_MCP_URL"] = previous

    def test_default_is_last_resort(self):
        previous = os.environ.pop("UNREAL_MCP_URL", None)
        try:
            original = self.mod.read_cursor_log_url
            self.mod.read_cursor_log_url = lambda: (None, "no logs")
            try:
                url, source = self.mod.resolve_url(project=None, allow_default=True)
            finally:
                self.mod.read_cursor_log_url = original
            self.assertEqual(url, self.mod.DEFAULT_URL)
            self.assertEqual(source, "UE first-setup default")
        finally:
            if previous is not None:
                os.environ["UNREAL_MCP_URL"] = previous

    def test_no_default_can_fail(self):
        previous = os.environ.pop("UNREAL_MCP_URL", None)
        try:
            original = self.mod.read_cursor_log_url
            self.mod.read_cursor_log_url = lambda: (None, "no logs")
            try:
                with self.assertRaises(ValueError):
                    self.mod.resolve_url(project=None, allow_default=False)
            finally:
                self.mod.read_cursor_log_url = original
        finally:
            if previous is not None:
                os.environ["UNREAL_MCP_URL"] = previous


if __name__ == "__main__":
    unittest.main()
