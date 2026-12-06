#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vibe Music Producer — Free / Open-Source DAW & Audio Editor MCP Setup Helper
Reference: daw_mcp_free.txt
Supports:
1. Audionaut (`npx -y audionaut-mcp`) — Native MCP Multi-Track Editor + Local Stem Separation + Undo Steps
2. Audacity 4 + Audacity4-MCP — 140+ Audio Editing, FX, Noise Reduction & Real-Time Mastering Commands
3. Ardour + ardour-mcp (OSC) — Full Open-Source Multi-Track DAW (Transport, Track Gain/Trim, Mute/Solo, Menus)
4. audio-studio-mcp — Local Stable Audio Open MCP Server (Free, No API Key, Local BGM/SFX -> DAW)

Safety:
- Read-only inspection by default.
- Never silently modifies global client config files (`~/.gemini/...`, `~/.claude/...`); outputs clean
  JSON snippets or writes only to an explicitly requested `--write-out` path inside the project.
"""

import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import sys
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parent.parent

DAW_CATALOG: Dict[str, Dict[str, Any]] = {
    "audionaut": {
        "display_name": "Audionaut (Native MCP Multi-Track Editor)",
        "category": "Built-in Native MCP (Easiest Setup)",
        "os_support": ["windows", "macos", "linux"],
        "protocol": "MCP stdio via npx",
        "requires_api_key": False,
        "highlights": [
            "Single-command MCP connection (`npx -y audionaut-mcp`)",
            "Local Stem Separation (Vocals, Drums, Bass, Other) on-device",
            "Every AI edit creates an Undo step for safe rollback",
        ],
        "mcp_entry": {
            "command": "npx",
            "args": ["-y", "audionaut-mcp"],
        },
        "claude_cli_cmd": "claude mcp add audionaut -- npx -y audionaut-mcp",
        "prerequisites": ["Node.js 18+ (`npx`)", "Audionaut Desktop App installed and running"],
    },
    "audacity4": {
        "display_name": "Audacity 4 + Audacity4-MCP",
        "category": "Popular Free Audio Editor + Community MCP",
        "os_support": ["windows", "macos", "linux"],
        "protocol": "MCP stdio + Audacity 4 scripting bridge",
        "requires_api_key": False,
        "highlights": [
            "140+ controllable audio editing commands",
            "Effects chain, noise reduction, clip cutting & real-time mastering",
            "Ideal for vocal cleanup, podcast/song polish & quick mastering",
        ],
        "mcp_entry": {
            "command": "uvx",
            "args": ["audacity4-mcp"],
        },
        "claude_cli_cmd": "claude mcp add audacity4 -- uvx audacity4-mcp",
        "prerequisites": ["Audacity 4 installed (enable scripting/MCP bridge in Preferences)", "Python / `uvx` (or cloned Audacity4-MCP server)"],
    },
    "ardour": {
        "display_name": "Ardour + ardour-mcp (OSC Protocol)",
        "category": "Full Open-Source Multi-Track DAW + OSC MCP",
        "os_support": ["windows", "macos", "linux"],
        "protocol": "MCP stdio -> OSC (UDP 127.0.0.1:3819)",
        "requires_api_key": False,
        "highlights": [
            "Full professional open-source Multi-Track DAW",
            "Transport control, Track management, Gain/Trim, Mute/Solo & menu actions via OSC",
            "Supports VST/LV2 plugins and MIDI + Audio multi-track sessions",
        ],
        "mcp_entry": {
            "command": "uvx",
            "args": ["ardour-mcp"],
            "env": {
                "ARDOUR_OSC_HOST": "127.0.0.1",
                "ARDOUR_OSC_PORT": "3819",
            },
        },
        "claude_cli_cmd": "claude mcp add ardour -e ARDOUR_OSC_HOST=127.0.0.1 -e ARDOUR_OSC_PORT=3819 -- uvx ardour-mcp",
        "prerequisites": [
            "Ardour DAW installed",
            "Enable OSC in Ardour: Edit -> Preferences -> Control Surfaces -> Open Sound Control (OSC) -> Port 3819",
            "Python / `uvx` (or local `ardour-mcp` repo)",
        ],
    },
    "audio-studio": {
        "display_name": "audio-studio-mcp (Local Stable Audio Open)",
        "category": "Local AI BGM/SFX Companion MCP (No API Key)",
        "os_support": ["windows", "macos", "linux"],
        "protocol": "MCP stdio (Local Open-Weight Inference)",
        "requires_api_key": False,
        "highlights": [
            "Runs Stable Audio Open locally with zero API cost",
            "Generates BGM and SFX WAV files directly into your project",
            "Pairs directly with Audionaut, Ardour, Audacity 4, or Mode 3 FFmpeg assembly",
        ],
        "mcp_entry": {
            "command": "uvx",
            "args": ["audio-studio-mcp"],
        },
        "claude_cli_cmd": "claude mcp add audio-studio -- uvx audio-studio-mcp",
        "prerequisites": ["Python 3.10+ / `uvx`", "Recommended: NVIDIA CUDA GPU or Apple Silicon MPS for fast local generation"],
    },
}

CLIENT_PATHS: Dict[str, Dict[str, str]] = {
    "antigravity": {
        "windows": "%USERPROFILE%\\.gemini\\antigravity\\mcp_config.json",
        "macos": "~/.gemini/antigravity/mcp_config.json",
        "linux": "~/.gemini/antigravity/mcp_config.json",
    },
    "agy": {
        "windows": "%USERPROFILE%\\.gemini\\settings.json",
        "macos": "~/.gemini/settings.json",
        "linux": "~/.gemini/settings.json",
    },
    "claude-desktop": {
        "windows": "%APPDATA%\\Claude\\claude_desktop_config.json",
        "macos": "~/Library/Application Support/Claude/claude_desktop_config.json",
        "linux": "~/.config/Claude/claude_desktop_config.json",
    },
    "claude-code": {
        "windows": ".mcp.json (project root) or `claude mcp add ...`",
        "macos": ".mcp.json (project root) or `claude mcp add ...`",
        "linux": ".mcp.json (project root) or `claude mcp add ...`",
    },
    "cursor": {
        "windows": "%USERPROFILE%\\.cursor\\mcp.json (or .cursor\\mcp.json)",
        "macos": "~/.cursor/mcp.json (or .cursor/mcp.json)",
        "linux": "~/.cursor/mcp.json (or .cursor/mcp.json)",
    },
}


def detect_os() -> str:
    sys_name = platform.system().lower()
    if "windows" in sys_name:
        return "windows"
    if "darwin" in sys_name:
        return "macos"
    return "linux"


def cmd_list(_args: argparse.Namespace) -> int:
    print(json.dumps({"free_daw_mcp_servers": DAW_CATALOG}, indent=2, ensure_ascii=False))
    return 0


def cmd_check(_args: argparse.Namespace) -> int:
    """Read-only environment & client config inspection for Free DAW MCP readiness."""
    home = Path.home()
    appdata = Path(os.environ.get("APPDATA", str(home)))

    config_candidates = {
        "antigravity_desktop": home / ".gemini" / "antigravity" / "mcp_config.json",
        "agy_cli": home / ".gemini" / "settings.json",
        "claude_desktop": appdata / "Claude" / "claude_desktop_config.json",
        "cursor_global": home / ".cursor" / "mcp.json",
    }

    configured: Dict[str, List[str]] = {}
    daw_keys = set(DAW_CATALOG.keys())
    for cname, path in config_candidates.items():
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                servers = list((data.get("mcpServers") or {}).keys())
                configured[cname] = [s for s in servers if s.lower() in daw_keys or "audionaut" in s.lower() or "audacity" in s.lower() or "ardour" in s.lower() or "audio-studio" in s.lower()]
            except Exception:
                configured[cname] = ["<parse_error>"]
        else:
            configured[cname] = []

    report = {
        "detected_os": detect_os(),
        "runtimes": {
            "npx": shutil.which("npx") or "NOT_FOUND",
            "node": shutil.which("node") or "NOT_FOUND",
            "uvx": shutil.which("uvx") or "NOT_FOUND",
            "python": sys.executable,
            "ffmpeg": shutil.which("ffmpeg") or "NOT_FOUND",
        },
        "daw_binaries_on_path": {
            "audacity": shutil.which("audacity") or "NOT_ON_PATH",
            "ardour": shutil.which("ardour") or shutil.which("ardour8") or "NOT_ON_PATH",
        },
        "configured_daw_mcps": configured,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


def cmd_generate_config(args: argparse.Namespace) -> int:
    selected = [d.strip().lower() for d in args.daws.split(",") if d.strip()]
    unknown = [d for d in selected if d not in DAW_CATALOG]
    if unknown:
        print(json.dumps({"error": f"Unknown DAW MCP IDs: {unknown}", "valid_ids": list(DAW_CATALOG.keys())}), file=sys.stderr)
        return 1

    os_key = args.os_name if args.os_name != "auto" else detect_os()
    mcp_servers: Dict[str, Any] = {}
    cli_commands: List[str] = []
    checklist: List[str] = []

    for daw_id in selected:
        item = DAW_CATALOG[daw_id]
        entry = json.loads(json.dumps(item["mcp_entry"]))
        if daw_id == "ardour":
            entry["env"]["ARDOUR_OSC_HOST"] = args.ardour_host
            entry["env"]["ARDOUR_OSC_PORT"] = str(args.ardour_port)
        mcp_servers[daw_id] = entry
        cli_commands.append(item["claude_cli_cmd"])
        checklist.extend([f"[{daw_id}] {p}" for p in item["prerequisites"]])

    payload = {"mcpServers": mcp_servers}

    if args.write_out:
        out_path = Path(args.write_out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    result = {
        "client": args.client,
        "target_os": os_key,
        "recommended_config_path": CLIENT_PATHS[args.client][os_key],
        "config_snippet": payload,
        "claude_code_commands": cli_commands if args.client == "claude-code" else [],
        "prerequisites_checklist": checklist,
        "written_to": str(Path(args.write_out).resolve()) if args.write_out else None,
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Free / Open-Source DAW MCP Setup & Config Generator")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List all supported Free/Open-Source DAW MCP servers")
    sub.add_parser("check", help="Check local runtimes and configured DAW MCP servers (read-only)")

    p_gen = sub.add_parser("generate-config", help="Generate ready-to-paste MCP JSON config for chosen DAWs & client")
    p_gen.add_argument("--client", choices=["antigravity", "agy", "claude-desktop", "claude-code", "cursor"], default="antigravity")
    p_gen.add_argument("--daws", default="audionaut,audacity4,ardour,audio-studio", help="Comma-separated DAW IDs")
    p_gen.add_argument("--os", dest="os_name", choices=["auto", "windows", "macos", "linux"], default="auto")
    p_gen.add_argument("--ardour-host", default="127.0.0.1")
    p_gen.add_argument("--ardour-port", type=int, default=3819)
    p_gen.add_argument("--write-out", default="", help="Optional path to save generated JSON snippet")

    args = parser.parse_args()
    if args.command == "list":
        return cmd_list(args)
    if args.command == "check":
        return cmd_check(args)
    if args.command == "generate-config":
        return cmd_generate_config(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
