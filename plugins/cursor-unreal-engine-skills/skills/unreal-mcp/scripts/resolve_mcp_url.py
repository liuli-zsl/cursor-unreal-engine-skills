"""Resolve and optionally probe the Unreal MCP URL.

Priority (never prefer the first-setup default while a configured address exists):

1. ``--url``
2. environment variable ``UNREAL_MCP_URL``
3. recent Cursor ``mcpprocess`` / structured logs for this plugin's origin
4. project ``EditorPerProjectUserSettings.ini`` ``ServerPortNumber`` / ``ServerUrlPath``
5. only then the UE first-setup default ``http://127.0.0.1:8000/mcp``
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from urllib.parse import urlsplit
from pathlib import Path

DEFAULT_URL = "http://127.0.0.1:8000/mcp"
PLUGIN_MARKERS = (
    "plugin-cursor-unreal-engine-skills-unreal",
    "cursor-unreal-engine-skills",
)
ORIGIN_RE = re.compile(
    r"plugin-cursor-unreal-engine-skills-unreal.*?origin:\s*(https?://[^\s,)]+)",
    re.IGNORECASE | re.DOTALL,
)
ORIGIN_ALT_RE = re.compile(
    r"origin:\s*(https?://[^\s,)]+).*?plugin-cursor-unreal-engine-skills-unreal",
    re.IGNORECASE | re.DOTALL,
)
ECONN_RE = re.compile(
    r"connect ECONNREFUSED\s+(127\.0\.0\.1|localhost):(\d+)",
    re.IGNORECASE,
)
INI_SECTION_RE = re.compile(
    r"^\[/Script/ModelContextProtocol(?:Engine)?\.ModelContextProtocolSettings\]\s*$"
)
PORT_RE = re.compile(r"^ServerPortNumber\s*=\s*(\d+)\s*$", re.IGNORECASE)
PATH_RE = re.compile(r"^ServerUrlPath\s*=\s*(\S+)\s*$", re.IGNORECASE)


def normalize_url(url: str) -> str:
    value = url.strip()
    parsed = urlsplit(value)
    if (parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.port == 0
            or parsed.username is not None or parsed.fragment or any(ch.isspace() for ch in value)):
        raise ValueError("Expected an absolute HTTP(S) URL without credentials, whitespace or a fragment.")
    return value


def url_from_port(port: int, path: str = "/mcp", host: str = "127.0.0.1") -> str:
    path = path if path.startswith("/") else f"/{path}"
    return normalize_url(f"http://{host}:{port}{path}")


def read_project_ini(project: Path | None) -> tuple[str | None, str]:
    if project is None:
        return None, "no --project"
    root = project.expanduser().resolve()
    if root.is_file() and root.suffix.lower() == ".uproject":
        root = root.parent
    candidates = [
        root / "Saved" / "Config" / "WindowsEditor" / "EditorPerProjectUserSettings.ini",
        root / "Saved" / "Config" / "MacEditor" / "EditorPerProjectUserSettings.ini",
        root / "Saved" / "Config" / "LinuxEditor" / "EditorPerProjectUserSettings.ini",
    ]
    for ini in candidates:
        if not ini.is_file():
            continue
        in_section = False
        port = None
        path = "/mcp"
        for line in ini.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
            stripped = line.strip()
            if stripped.startswith("[") and stripped.endswith("]"):
                in_section = bool(INI_SECTION_RE.match(stripped))
                continue
            if not in_section:
                continue
            port_match = PORT_RE.match(stripped)
            if port_match:
                port = int(port_match.group(1))
                continue
            path_match = PATH_RE.match(stripped)
            if path_match:
                path = path_match.group(1)
        if port is not None:
            return url_from_port(port, path), f"project ini {ini}"
    return None, f"no MCP settings under {root / 'Saved' / 'Config'}"


def candidate_log_files() -> list[Path]:
    appdata = os.environ.get("APPDATA")
    home = Path.home()
    roots: list[Path] = []
    if appdata:
        roots.append(Path(appdata) / "Cursor" / "logs")
    roots.append(home / ".cursor" / "logs")
    files: list[Path] = []
    for root in roots:
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*"), key=lambda p: p.stat().st_mtime if p.is_file() else 0, reverse=True):
            if not path.is_file():
                continue
            name = path.name.lower()
            if "mcpprocess" in name or "plugin-cursor-unreal-engine-skills-unreal" in name:
                files.append(path)
            elif name.endswith(".log") and "mcp" in name:
                files.append(path)
            if len(files) >= 40:
                return files
    return files


def read_cursor_log_url() -> tuple[str | None, str]:
    for path in candidate_log_files():
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if not any(marker in text for marker in PLUGIN_MARKERS):
            continue
        for pattern in (ORIGIN_RE, ORIGIN_ALT_RE):
            matches = list(pattern.finditer(text))
            if matches:
                url = normalize_url(matches[-1].group(1))
                return url, f"Cursor log {path}"
        # Fall back to the most recent refused configured port for this plugin.
        econn = list(ECONN_RE.finditer(text))
        if econn and "plugin-cursor-unreal-engine-skills-unreal" in text:
            host, port = econn[-1].group(1), int(econn[-1].group(2))
            return url_from_port(port, host=host), f"Cursor log refused port {path}"
    return None, "no Cursor plugin origin in recent logs"


def resolve_url(
    explicit: str | None = None,
    project: Path | None = None,
    allow_default: bool = True,
) -> tuple[str, str]:
    if explicit:
        return normalize_url(explicit), "--url"
    env = os.environ.get("UNREAL_MCP_URL", "").strip()
    if env:
        return normalize_url(env), "env UNREAL_MCP_URL"
    log_url, log_source = read_cursor_log_url()
    if log_url:
        return log_url, log_source
    ini_url, ini_source = read_project_ini(project)
    if ini_url:
        return ini_url, ini_source
    if allow_default:
        return DEFAULT_URL, "UE first-setup default"
    raise ValueError("No configured Unreal MCP URL found (refused to use the 8000 default).")


def initialize_response(response) -> dict:
    """Read a matching JSON-RPC response without waiting for a live SSE stream to close."""
    if response.headers.get_content_type() != "text/event-stream":
        message = json.load(response)
    else:
        fields = []
        for line in response:
            line = line.decode("utf-8").rstrip("\r\n")
            if line.startswith("data:"):
                fields.append(line[5:].lstrip(" "))
            elif not line and fields:
                message = json.loads("\n".join(fields))
                fields.clear()
                if isinstance(message, dict) and message.get("id") == 1:
                    break
        else:
            raise ValueError("No MCP initialize response in the event stream.")
    if (not isinstance(message, dict) or message.get("jsonrpc") != "2.0"
            or type(message.get("id")) is not int or message["id"] != 1):
        raise ValueError("Expected a JSON-RPC 2.0 response to initialize.")
    if "error" in message:
        error = message["error"]
        reason = error.get("message") if isinstance(error, dict) else None
        raise ValueError(f"MCP initialize failed: {reason or 'JSON-RPC error'}")
    # UE 5.8 can return an empty serverInfo.name even for a working editor.
    result = message.get("result")
    if (not isinstance(result, dict) or not isinstance(result.get("protocolVersion"), str)
            or not result["protocolVersion"] or not isinstance(result.get("capabilities"), dict)
            or not isinstance(result.get("serverInfo"), dict) or not isinstance(result["serverInfo"].get("name"), str)):
        raise ValueError("Incomplete MCP initialize result.")
    return message


def probe(url: str, timeout: float = 5.0) -> dict:
    manifest = Path(__file__).resolve().parents[3] / ".cursor-plugin" / "plugin.json"
    version = json.loads(manifest.read_text(encoding="utf-8"))["version"]
    body = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "cursor-unreal-resolve-mcp-url", "version": version},
            },
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            try:
                message = initialize_response(response)
            except ValueError as exc:
                return {"ok": False, "status": response.status, "error": str(exc)}
            return {
                "ok": True,
                "status": response.status,
                "body_preview": json.dumps(message, ensure_ascii=False)[:500],
            }
    except urllib.error.HTTPError as exc:
        return {"ok": False, "status": exc.code, "error": str(exc)}
    except Exception as exc:  # noqa: BLE001 - report any transport failure
        return {"ok": False, "status": None, "error": str(exc)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", help="Absolute MCP URL; overrides discovery")
    parser.add_argument(
        "--project",
        type=Path,
        help="Unreal project root or .uproject; used to read ServerPortNumber",
    )
    parser.add_argument(
        "--no-default",
        action="store_true",
        help="Fail instead of falling back to http://127.0.0.1:8000/mcp",
    )
    parser.add_argument(
        "--probe",
        action="store_true",
        help="POST an MCP initialize to the resolved URL",
    )
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = parser.parse_args(argv)

    try:
        url, source = resolve_url(args.url, args.project, allow_default=not args.no_default)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    result = {"url": url, "source": source, "default_url": DEFAULT_URL}
    if args.probe:
        result["probe"] = probe(url)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"url={url}")
        print(f"source={source}")
        if args.probe:
            probe_result = result["probe"]
            print(f"probe_ok={probe_result.get('ok')}")
            if probe_result.get("status") is not None:
                print(f"probe_status={probe_result['status']}")
            if probe_result.get("error"):
                print(f"probe_error={probe_result['error']}")
    if args.probe and not result["probe"].get("ok"):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
