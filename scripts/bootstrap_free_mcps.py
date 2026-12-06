#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vibe Music Producer — Free 3-MCP Auto-Bootstrap Configurator
Zero API Keys, Zero Credit Card Required:
1. SFXMint (`https://sfxmint.com/mcp`) — Keyless CC0 Public Domain SFX
2. Soundza (`https://mcp.soundza.com/mcp/oauth`) — Free Commercial Ambience, SFX & Music Loops (Browser OAuth)
3. Audionaut (`npx -y audionaut-mcp`) — Native MCP Multi-Track Editor + Local Stem Separation + Undo Steps

Safety Guarantees:
- Non-destructive merge: NEVER overwrites or deletes existing MCP servers or other settings keys.
- Creates a timestamped `.bak` backup before modifying any existing config file.
- Dry-run preview by default; writes to disk ONLY when `--apply` is explicitly provided.
"""

import argparse
import datetime
import json
import os
from pathlib import Path
import platform
import shutil
import sys
from typing import Any, Dict, List

FREE_THREE_IDS = ("sfxmint", "soundza", "audionaut")


def get_client_config_path(client: str) -> Path:
    home = Path.home()
    sys_name = platform.system().lower()
    if client == "antigravity":
        return home / ".gemini" / "antigravity" / "mcp_config.json"
    if client == "agy":
        return home / ".gemini" / "settings.json"
    if client == "cursor":
        return home / ".cursor" / "mcp.json"
    if client == "claude-desktop":
        if "windows" in sys_name:
            appdata = Path(os.environ.get("APPDATA", str(home / "AppData" / "Roaming")))
            return appdata / "Claude" / "claude_desktop_config.json"
        if "darwin" in sys_name:
            return home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
        return home / ".config" / "Claude" / "claude_desktop_config.json"
    raise ValueError(f"Unsupported client: {client}")


def build_entries_for_client(client: str, use_mcp_remote: bool = False) -> Dict[str, Dict[str, Any]]:
    if client == "claude-desktop" or use_mcp_remote:
        sfxmint_entry: Dict[str, Any] = {
            "command": "npx",
            "args": ["-y", "mcp-remote", "https://sfxmint.com/mcp"],
        }
        soundza_entry: Dict[str, Any] = {
            "command": "npx",
            "args": ["-y", "mcp-remote", "https://mcp.soundza.com/mcp/oauth"],
        }
    elif client == "antigravity":
        sfxmint_entry = {"serverUrl": "https://sfxmint.com/mcp"}
        soundza_entry = {"serverUrl": "https://mcp.soundza.com/mcp/oauth"}
    elif client == "agy":
        sfxmint_entry = {"httpUrl": "https://sfxmint.com/mcp"}
        soundza_entry = {"httpUrl": "https://mcp.soundza.com/mcp/oauth"}
    else:  # cursor
        sfxmint_entry = {"url": "https://sfxmint.com/mcp"}
        soundza_entry = {"url": "https://mcp.soundza.com/mcp/oauth"}

    audionaut_entry: Dict[str, Any] = {
        "command": "npx",
        "args": ["-y", "audionaut-mcp"],
    }

    return {
        "sfxmint": sfxmint_entry,
        "soundza": soundza_entry,
        "audionaut": audionaut_entry,
    }


def read_json_safe(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return {}
    return json.loads(raw)


def inspect_client(client: str) -> Dict[str, Any]:
    path = get_client_config_path(client)
    exists = path.exists()
    present: List[str] = []
    missing: List[str] = list(FREE_THREE_IDS)
    parse_error = None

    if exists:
        try:
            data = read_json_safe(path)
            servers = {k.lower(): k for k in (data.get("mcpServers") or {}).keys()}
            present = [mid for mid in FREE_THREE_IDS if mid in servers]
            missing = [mid for mid in FREE_THREE_IDS if mid not in servers]
        except Exception as exc:
            parse_error = str(exc)

    return {
        "client": client,
        "config_path": str(path),
        "config_exists": exists,
        "present_free_mcps": present,
        "missing_free_mcps": missing,
        "all_three_ready": len(missing) == 0 and parse_error is None,
        "parse_error": parse_error,
    }


def cmd_check(args: argparse.Namespace) -> int:
    clients = ["antigravity", "agy", "claude-desktop", "cursor"] if args.client == "all" else [args.client]
    statuses = [inspect_client(c) for c in clients]
    report = {
        "npx_available": bool(shutil.which("npx")),
        "free_three_mcps": {
            "sfxmint": "https://sfxmint.com/mcp (CC0 SFX, keyless)",
            "soundza": "https://mcp.soundza.com/mcp/oauth (Free commercial SFX/Ambience/Loops, OAuth)",
            "audionaut": "npx -y audionaut-mcp (Native MCP Multi-Track Editor + Local Stem Separation + Undo)",
        },
        "clients": statuses,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


def install_for_client(client: str, apply: bool, use_mcp_remote: bool) -> Dict[str, Any]:
    path = get_client_config_path(client)
    data = read_json_safe(path)
    if not isinstance(data, dict):
        raise ValueError(f"Config root at {path} is not a JSON object.")

    servers = data.get("mcpServers")
    if servers is None:
        servers = {}
        data["mcpServers"] = servers
    if not isinstance(servers, dict):
        raise ValueError(f"`mcpServers` in {path} is not a JSON object.")

    existing_lower = {k.lower() for k in servers.keys()}
    desired = build_entries_for_client(client, use_mcp_remote=use_mcp_remote)
    added: List[str] = []
    skipped: List[str] = []

    for mid in FREE_THREE_IDS:
        if mid in existing_lower:
            skipped.append(mid)
        else:
            servers[mid] = desired[mid]
            added.append(mid)

    backup_path = None
    if apply and added:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = path.with_name(f"{path.name}.{ts}.bak")
            shutil.copy2(path, backup_path)
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return {
        "client": client,
        "config_path": str(path),
        "mode": "applied" if (apply and added) else ("no_changes_needed" if not added else "dry_run_preview"),
        "added": added,
        "already_configured_skipped": skipped,
        "backup_created": str(backup_path) if backup_path else None,
        "merged_mcp_servers_preview": servers,
    }


def cmd_install(args: argparse.Namespace) -> int:
    clients = ["antigravity", "agy"] if args.client == "all" else [args.client]
    results = [install_for_client(c, apply=args.apply, use_mcp_remote=args.use_mcp_remote) for c in clients]
    print(json.dumps({
        "results": results,
        "next_steps": [
            "Restart your AI Client (Antigravity Desktop / agy CLI / Claude Desktop / Cursor) to load the newly added MCP servers.",
            "Click 'Authorize' in the browser popup for Soundza (free sign-in, no credit card).",
            "SFXMint works immediately with zero login/API key.",
            "Install & open Audionaut Desktop App so `audionaut-mcp` can edit multi-track sessions & split stems locally.",
        ],
    }, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Free 3-MCP Auto-Bootstrap Configurator (SFXMint, Soundza, Audionaut)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_chk = sub.add_parser("check", help="Check which of the 3 Free MCPs are missing across AI clients")
    p_chk.add_argument("--client", choices=["antigravity", "agy", "claude-desktop", "cursor", "all"], default="all")

    p_ins = sub.add_parser("install", help="Merge missing Free 3-MCP entries safely (dry-run by default)")
    p_ins.add_argument("--client", choices=["antigravity", "agy", "claude-desktop", "cursor", "all"], default="antigravity")
    p_ins.add_argument("--use-mcp-remote", action="store_true", help="Use `npx -y mcp-remote` fallback for HTTP/OAuth MCPs")
    p_ins.add_argument("--apply", action="store_true", help="Actually write merged config (with automatic .bak backup)")

    args = parser.parse_args()
    if args.command == "check":
        return cmd_check(args)
    if args.command == "install":
        return cmd_install(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
