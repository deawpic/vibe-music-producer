#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vibe Music Producer — Upgrade #2: Local Free AI Stem Splitter (Meta Demucs Wrapper)
Splits any single-track audio into 4 stems (vocals, drums, bass, other) or 6 stems (+ guitar, piano)
100% locally and free (no paid web DAW subscription required), then generates a ready-to-edit
Mode 3 Multi-Track Assembly Plan JSON.

Safety:
- Read-only on input audio file; never deletes or overwrites source files.
- Never silently installs pip packages; checks environment first and guides user cleanly.
"""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parent.parent


def check_demucs_env() -> Dict[str, Any]:
    demucs_ok = importlib.util.find_spec("demucs") is not None
    torch_ok = importlib.util.find_spec("torch") is not None
    device = "unavailable"
    if torch_ok:
        try:
            import torch  # type: ignore
            if torch.cuda.is_available():
                device = f"cuda ({torch.cuda.get_device_name(0)})"
            elif getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
                device = "mps (Apple Silicon)"
            else:
                device = "cpu"
        except Exception:
            device = "cpu"

    return {
        "demucs_installed": demucs_ok,
        "torch_installed": torch_ok,
        "ffmpeg_available": bool(shutil.which("ffmpeg")),
        "compute_device": device,
        "install_hint": "pip install demucs" if not demucs_ok else "ready",
    }


def cmd_check(_args: argparse.Namespace) -> int:
    print(json.dumps(check_demucs_env(), indent=2, ensure_ascii=False))
    return 0


def cmd_split(args: argparse.Namespace) -> int:
    env = check_demucs_env()
    if not env["demucs_installed"]:
        print(json.dumps({
            "status": "missing_dependency",
            "error": "Meta Demucs is not installed in the current Python environment.",
            "install_command": f"{sys.executable} -m pip install demucs",
            "alternative": "Or use Audionaut MCP (`npx -y audionaut-mcp`) for built-in local stem separation.",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    input_file = Path(args.input_audio).resolve()
    if not input_file.exists():
        raise FileNotFoundError(f"Input audio not found: {input_file}")

    slug = args.slug or input_file.stem.lower().replace(" ", "-")
    stems_out_dir = Path(args.out_dir).resolve() if args.out_dir else (ROOT_DIR / "stocks" / slug / "stems").resolve()
    stems_out_dir.mkdir(parents=True, exist_ok=True)

    # Run Demucs via sys.executable (safe cross-platform)
    tmp_out = ROOT_DIR / "temp" / f"demucs_{slug}"
    tmp_out.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, "-m", "demucs",
        "-n", args.model,
        "-o", str(tmp_out),
        str(input_file),
    ]
    if args.two_stems:
        cmd.extend(["--two-stems", args.two_stems])

    subprocess.run(cmd, check=True)

    produced_dir = tmp_out / args.model / input_file.stem
    copied_stems: List[Dict[str, Any]] = []
    default_gains = {"vocals": 0.5, "drums": 0.0, "bass": -0.5, "guitar": -1.5, "piano": -1.5, "other": -2.0}
    default_pans = {"vocals": 0.0, "drums": 0.0, "bass": 0.0, "guitar": -0.25, "piano": 0.25, "other": 0.0}
    default_hpf = {"vocals": 80, "drums": 30, "bass": 25, "guitar": 100, "piano": 90, "other": 80}

    for wav in sorted(produced_dir.glob("*.wav")):
        dest = stems_out_dir / wav.name
        shutil.copy2(wav, dest)
        role = wav.stem.lower()
        copied_stems.append({
            "file": str(dest.relative_to(ROOT_DIR)).replace("\\", "/"),
            "role": role,
            "gain_db": default_gains.get(role, 0.0),
            "pan": default_pans.get(role, 0.0),
            "mute": False,
            "solo": False,
            "highpass_hz": default_hpf.get(role, 40),
        })

    # Clean temp demucs folder
    shutil.rmtree(tmp_out, ignore_errors=True)

    # Generate starter Mode 3 Multi-Track Assembly Plan
    plan_path = ROOT_DIR / "temp" / f"{slug}-stems-plan.json"
    plan_path.parent.mkdir(parents=True, exist_ok=True)
    plan = {
        "project_slug": f"{slug}-multitrack",
        "title": f"{slug} (Local Multi-Track Stems Mix)",
        "stocks_dir": str(stems_out_dir),
        "sequence": [],
        "layers": [
            {
                "file": Path(s["file"]).name,
                "gain_db": s["gain_db"],
                "pan": s["pan"],
                "mute": s["mute"],
                "solo": s["solo"],
                "highpass_hz": s["highpass_hz"],
            }
            for s in copied_stems
        ],
        "polish": {"highpass_hz": 30, "gentle_compress": True},
        "master_preset": "streaming",
    }
    plan_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({
        "status": "split_completed",
        "model": args.model,
        "stems_dir": str(stems_out_dir),
        "stems": copied_stems,
        "starter_assembly_plan": str(plan_path),
    }, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Local Free AI Stem Splitter (Meta Demucs Wrapper)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check", help="Check Demucs, PyTorch, and GPU/CPU readiness")

    p_sp = sub.add_parser("split", help="Split audio file into 4 or 6 stems locally")
    p_sp.add_argument("input_audio", help="Path to source audio file")
    p_sp.add_argument("--slug", default="", help="Project slug under stocks/")
    p_sp.add_argument("--model", choices=["htdemucs", "htdemucs_6s", "htdemucs_ft"], default="htdemucs")
    p_sp.add_argument("--two-stems", choices=["vocals", "drums", "bass"], default="", help="Optional 2-stem split (e.g., vocals + no_vocals)")
    p_sp.add_argument("--out-dir", default="", help="Optional custom output directory")

    args = parser.parse_args()
    if args.command == "check":
        return cmd_check(args)
    if args.command == "split":
        return cmd_split(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
