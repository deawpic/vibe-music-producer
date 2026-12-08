#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vibe Music Producer — Multi-Platform Router, Connectivity Doctor & Master Prompt Pack Exporter
Supports all 4 platform groups from vibe-music-platforms.txt + SFX MCP libraries.
Zero external dependencies (Python 3.10+ stdlib only).
"""

import argparse
import datetime
import json
import os
from pathlib import Path
import shutil
import sys
from typing import Any, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from harness.document_exporter import audit_document_formatting
from harness.grounding_oracle import MusicGroundingOracle
from harness.mermaid_guardian import MermaidUnicodeGuardian
from scripts import colab_gdrive_worker

REGISTRY_PATH = ROOT_DIR / "config" / "platforms_registry.json"


def load_registry() -> Dict[str, Any]:
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def load_dotenv_keys() -> Dict[str, bool]:
    """Checks presence of keys in environment or local .env without ever exposing values."""
    present: Dict[str, bool] = {}
    env_file = ROOT_DIR / ".env"
    file_vars: Dict[str, str] = {}
    if env_file.exists():
        for raw_line in env_file.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            file_vars[k.strip()] = v.strip().strip('"').strip("'")

    registry = load_registry()
    all_vars = set()
    for p in registry.get("platforms", []):
        for v in p.get("env_vars", []):
            all_vars.add(v)

    for var in sorted(all_vars):
        val = os.environ.get(var) or file_vars.get(var, "")
        present[var] = bool(val)
    return present


def check_mcp_configs() -> Dict[str, List[str]]:
    """Checks configured MCP server names in Antigravity Desktop and agy CLI configs (read-only)."""
    home = Path.home()
    candidates = {
        "antigravity_desktop": home / ".gemini" / "antigravity" / "mcp_config.json",
        "agy_cli": home / ".gemini" / "settings.json",
    }
    found: Dict[str, List[str]] = {}
    for client, path in candidates.items():
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                servers = list((data.get("mcpServers") or {}).keys())
                found[client] = servers
            except Exception:
                found[client] = ["<parse_error>"]
        else:
            found[client] = []
    return found


def cmd_status(_args: argparse.Namespace) -> int:
    """Outputs read-only readiness status of tools, MCP configs, and API env keys (no secrets)."""
    env_status = load_dotenv_keys()
    mcp_status = check_mcp_configs()
    tools = {
        "python": sys.executable,
        "ffmpeg": shutil.which("ffmpeg") or "NOT_FOUND",
        "ffprobe": shutil.which("ffprobe") or "NOT_FOUND",
        "npx": shutil.which("npx") or "NOT_FOUND",
        "uvx": shutil.which("uvx") or "NOT_FOUND",
        "mmx": shutil.which("mmx") or "NOT_FOUND",
    }

    colab_status = colab_gdrive_worker.check_status()

    report = {
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "local_tools": tools,
        "mcp_configured_servers": mcp_status,
        "api_keys_configured": env_status,
        "colab_gdrive_gpu_worker": colab_status,
        "mode_readiness": {
            "mode_1_automatic": any(env_status.values()) or any(bool(v) for v in mcp_status.values()) or tools["mmx"] != "NOT_FOUND" or colab_status["connected"],
            "mode_2_manual_master_prompt": True,
            "mode_3_hybrid_assembly": tools["ffmpeg"] != "NOT_FOUND" and tools["ffprobe"] != "NOT_FOUND",
            "multitrack_free_daw_mcp_ready": any(
                any(k in s.lower() for k in ("audionaut", "audacity", "ardour", "audio-studio"))
                for lst in mcp_status.values()
                for s in lst
            ),
            "colab_gdrive_gpu_ready": colab_status["connected"],
        },
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


def score_platform(
    platform: Dict[str, Any],
    vocals: bool,
    thai: bool,
    commercial: bool,
    local_only: bool,
    multitrack: bool,
    free_daw: bool,
    genre: str,
    env_status: Dict[str, bool],
    configured_mcps: List[str],
) -> Dict[str, Any]:
    score = 0
    reasons: List[str] = []

    if free_daw:
        if platform.get("group") == "free_daw_mcp":
            score += 50
            reasons.append("Free/Open-Source DAW or Audio Editor with MCP")
        else:
            return {"platform": platform, "score": -100, "reasons": ["Not a Free DAW MCP"]}
    else:
        if vocals and not platform.get("vocals", False) and not multitrack:
            return {"platform": platform, "score": -100, "reasons": ["Instrumental-only platform"]}
        if not vocals and not platform.get("instrumental", False):
            return {"platform": platform, "score": -100, "reasons": ["SFX-only platform"]}

    if multitrack:
        if platform.get("multitrack_support") or platform.get("group") in ("ai_daw_multitrack", "free_daw_mcp"):
            score += 45
            reasons.append("Supports Vibe + Multi-Track stem/MIDI workflow")
        elif platform.get("stems_support"):
            score += 20
            reasons.append("Supports Stem Separation for Multi-Track assembly")

    if local_only:
        methods = platform.get("connection_methods", [])
        if any(m in methods for m in ("local_python", "local_open_weight", "mcp_stdio_npx", "mcp_stdio_plugin", "mcp_osc_bridge", "mcp_stdio_local")):
            score += 40
            reasons.append("Supports local / open-source execution")
        else:
            return {"platform": platform, "score": -100, "reasons": ["Requires cloud service"]}

    if vocals:
        if platform.get("group") == "all_in_one":
            score += 30
            reasons.append("Full All-in-One vocal & lyrics generation")
        if thai:
            thai_lvl = platform.get("thai_support", "n/a")
            if thai_lvl == "excellent":
                score += 25
                reasons.append("Excellent Thai vocal clarity & phrasing")
            elif thai_lvl == "good":
                score += 12
                reasons.append("Good Thai vocal support")
    else:
        if platform.get("group") in ("instrumental_bgm", "dev_opensource"):
            score += 30
            reasons.append("Specialized for instrumental / BGM / OST")

    if commercial and platform["id"] in ("elevenlabs_music", "soundraw", "stable_audio", "aiva", "beatoven", "mubert", "soundza_mcp", "sfxmint_mcp"):
        score += 15
        reasons.append("Strong commercial/royalty-free licensing workflow")

    genre_l = genre.lower()
    for tag in platform.get("best_for", []):
        if genre_l and (genre_l in tag.lower() or any(w in tag.lower() for w in genre_l.split() if len(w) >= 3)):
            score += 20
            reasons.append(f"Best-for match: {tag}")
            break

    # Boost if user already has Mode 1 connection configured
    connected = False
    for ev in platform.get("env_vars", []):
        if env_status.get(ev):
            connected = True
    if platform["id"] in configured_mcps or (platform["id"] == "elevenlabs_music" and "elevenlabs" in configured_mcps):
        connected = True
    if connected:
        score += 15
        reasons.append("Mode 1 connection already configured")

    return {
        "id": platform["id"],
        "name": platform["name"],
        "group": platform["group"],
        "score": score,
        "mode_1_ready": connected,
        "supported_modes": platform["supported_modes"],
        "connection_methods": platform["connection_methods"],
        "style_max_chars": platform["prompt_spec"]["style_max_chars"],
        "reasons": reasons,
        "licensing_note": platform["licensing_note"],
    }


def cmd_recommend(args: argparse.Namespace) -> int:
    registry = load_registry()
    env_status = load_dotenv_keys()
    mcp_map = check_mcp_configs()
    configured_mcps = sorted({s for lst in mcp_map.values() for s in lst})

    scored = []
    for p in registry["platforms"]:
        if p["group"] == "sfx_ambience" and not args.include_sfx:
            continue
        if p["group"] == "free_daw_mcp" and not (args.free_daw or args.multitrack):
            continue
        res = score_platform(
            platform=p,
            vocals=args.vocals,
            thai=args.thai,
            commercial=args.commercial,
            local_only=args.local_only,
            multitrack=args.multitrack,
            free_daw=args.free_daw,
            genre=args.genre or "",
            env_status=env_status,
            configured_mcps=configured_mcps,
        )
        if res["score"] > -50:
            scored.append(res)

    scored.sort(key=lambda x: x["score"], reverse=True)
    top_n = scored[: args.top]
    print(json.dumps({"recommendations": top_n}, indent=2, ensure_ascii=False))
    return 0


def cmd_export_prompt_pack(args: argparse.Namespace) -> int:
    """Exports a validated Mode 2 Master Prompt Pack to ./output/ following HarnessMaster Clean File Gate."""
    spec_path = Path(args.spec_json)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))

    title = spec.get("title", "Untitled Track")
    slug = spec.get("slug", "untitled-track")
    date_str = spec.get("date", datetime.date.today().isoformat())
    genre = spec.get("genre", "Fusion")
    bpm = int(spec.get("bpm", 110))
    key = spec.get("key", "C Major")
    mood = spec.get("mood", "Atmospheric")
    lyrics = spec.get("lyrics", "")
    prompts: Dict[str, str] = spec.get("platform_prompts", {})

    # Validate prompts against Red Flags & length limits
    registry = {p["id"]: p for p in load_registry()["platforms"]}
    validation_notes: List[str] = []
    for pid, ptext in prompts.items():
        max_c = registry.get(pid, {}).get("prompt_spec", {}).get("style_max_chars", 500)
        v = MusicGroundingOracle.validate_style_prompt(ptext, max_chars=max_c)
        if not v["passed"]:
            validation_notes.append(f"- `{pid}`: " + "; ".join(v["issues"]))

    if validation_notes:
        print("VALIDATION_FAILED:\n" + "\n".join(validation_notes), file=sys.stderr)
        return 1

    bar_sec = round(240.0 / max(bpm, 40), 2)
    lines: List[str] = [
        f"# Master Prompt Pack: {title}",
        "",
        f"- **Date:** `{date_str}`",
        f"- **Project Slug:** `{slug}`",
        f"- **Genre / Style:** {genre}",
        f"- **Tempo / Key:** {bpm} BPM ($T_{{\\text{{bar}}}} = \\frac{{240}}{{{bpm}}} \\approx {bar_sec}$ s) | {key}",
        f"- **Mood:** {mood}",
        "",
        "## Workflow Overview",
        "",
        "```mermaid",
        "flowchart LR",
        '    Step1["1. Copy Master Prompt"] --> Step2["2. Generate on Chosen Platform"]',
        '    Step2 --> Step3["3. Save WAV or MP3 to stocks Folder"]',
        '    Step3 --> Step4["4. Run Mode 3 Hybrid Assembly"]',
        "```",
        "",
        "## Platform-Specific Master Prompts",
        "",
        "| Platform | Char Count | Limit | Connection / Mode |",
        "| :--- | :--- | :--- | :--- |",
    ]

    for pid, ptext in prompts.items():
        pmeta = registry.get(pid, {"name": pid, "prompt_spec": {"style_max_chars": 500}, "connection_methods": ["web_manual"]})
        lines.append(
            f"| {pmeta['name']} | {len(ptext)} | {pmeta['prompt_spec']['style_max_chars']} | {', '.join(pmeta['connection_methods'])} |"
        )

    lines.append("")
    for pid, ptext in prompts.items():
        pmeta = registry.get(pid, {"name": pid})
        lines.extend([
            f"### {pmeta['name']}",
            "```text",
            ptext,
            "```",
            "",
        ])

    if lyrics.strip():
        lines.extend([
            "## Structured Lyrics & Arrangement Metatags",
            "```text",
            lyrics.strip(),
            "```",
            "",
        ])

    lines.extend([
        "## Next Step: Mode 3 Hybrid Assembly",
        "",
        f"1. Save your downloaded audio takes or stems into `stocks/{slug}/`.",
        f"2. Ask the agent to inspect `stocks/{slug}/` and run `scripts/audio_assembler.py` for crossfading, SFX layering, EQ polish, and `-14 LUFS` mastering.",
        "",
    ])

    md_content = "\n".join(lines)

    # Audit Mermaid & ASCII ban before writing (HarnessMaster Standard)
    fmt_audit = audit_document_formatting(md_content)
    if not fmt_audit["passed"]:
        print("FORMAT_AUDIT_FAILED:", json.dumps(fmt_audit["violations"], ensure_ascii=False), file=sys.stderr)
        return 1

    mermaid_scan = MermaidUnicodeGuardian.audit_markdown_text(md_content)
    if not mermaid_scan["passed"]:
        md_content = mermaid_scan["sanitized_markdown"]

    out_dir = ROOT_DIR / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{date_str}-{slug}-master-prompt.md"
    out_file.write_text(md_content, encoding="utf-8")
    print(json.dumps({"status": "exported", "path": str(out_file)}, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Vibe Music Producer Platform Router & Master Prompt Exporter")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="Check local tools, MCP configs, and API env var readiness (no secrets)")

    p_rec = sub.add_parser("recommend", help="Recommend best music platforms for a vibe")
    p_rec.add_argument("--genre", default="", help="Genre or vibe keywords")
    p_rec.add_argument("--vocals", action="store_true", help="Track requires vocals/lyrics")
    p_rec.add_argument("--thai", action="store_true", help="Track uses Thai vocals")
    p_rec.add_argument("--commercial", action="store_true", help="Prioritize commercial licensing")
    p_rec.add_argument("--local-only", action="store_true", help="Restrict to local/open-source models")
    p_rec.add_argument("--multitrack", action="store_true", help="Prioritize Vibe + Multi-Track AI DAWs & Stem tools")
    p_rec.add_argument("--free-daw", action="store_true", help="Return Free/Open-Source DAWs & Audio Editors with MCP")
    p_rec.add_argument("--include-sfx", action="store_true", help="Include SFX/Ambience MCP libraries")
    p_rec.add_argument("--top", type=int, default=5, help="Number of recommendations")

    p_exp = sub.add_parser("export-prompt-pack", help="Export validated Master Prompt Pack to ./output/")
    p_exp.add_argument("--spec-json", required=True, help="Path to JSON prompt pack specification")

    args = parser.parse_args()
    if args.command == "status":
        return cmd_status(args)
    if args.command == "recommend":
        return cmd_recommend(args)
    if args.command == "export-prompt-pack":
        return cmd_export_prompt_pack(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
