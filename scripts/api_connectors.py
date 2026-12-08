#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vibe Music Producer — Mode 1: Multi-Platform API, CLI & Open-Source Connectors
Supports non-MCP Mode 1 platforms with FinOps Approval Gate, 429 Exponential Backoff with Jitter,
and Zero Secret Leakage.

Supported Connectors:
- ElevenLabs Music REST API (`ELEVENLABS_API_KEY`)
- Stability AI Stable Audio 2 REST API (`STABILITY_API_KEY`)
- MiniMax Music via `mmx` CLI (`mmx music generate --model music-3.0`)
- Google Lyria via Gemini API (`GEMINI_API_KEY` + `google-genai` SDK)
- SFXMint Keyless CC0 SFX Search & Download (`https://sfxmint.com/api/v1`)
- Local MusicGen Open-Source Runner (`facebook/musicgen-small|medium|large`)

Note: Suno, Soundza, ElevenLabs MCP, SFXMint MCP, and Hugging Face MCP are called directly
through the agent's native MCP tools (see `.agents/skills/multi-platform-connectors/SKILL.md`).
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import time
from typing import Any, Callable, Dict, Optional
import urllib.error
import urllib.parse
import urllib.request

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from harness.grounding_oracle import MusicGroundingOracle
from scripts import colab_gdrive_worker


def load_env_value(key: str) -> str:
    val = os.environ.get(key, "").strip()
    if val:
        return val
    env_file = ROOT_DIR / ".env"
    if env_file.exists():
        for raw_line in env_file.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == key:
                return v.strip().strip('"').strip("'")
    return ""


def retry_on_429(fn: Callable[[], Any], max_retries: int = 3) -> Any:
    """Exponential backoff with jitter for HTTP 429 rate limits (HarnessMaster Pillar 6)."""
    for attempt in range(max_retries):
        try:
            return fn()
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < max_retries - 1:
                wait_sec = (2 ** attempt) + random.uniform(0.2, 0.8)
                time.sleep(wait_sec)
                continue
            raise


def guard_paid_action(prompt: str, confirm_spend: bool, platform_name: str, max_chars: int = 1000) -> None:
    """Enforces Approval Gate + Red-Flag Interceptor before any billable generation."""
    check = MusicGroundingOracle.validate_style_prompt(prompt, max_chars=max_chars)
    if not check["passed"]:
        raise ValueError(f"Prompt rejected by Guardrails: {'; '.join(check['issues'])}")
    if not confirm_spend:
        raise PermissionError(
            f"APPROVAL GATE: Refusing billable call to {platform_name} without `--confirm-spend`. "
            f"Show Title, Prompt, Platform, and Cost Note to user first."
        )


def cmd_elevenlabs(args: argparse.Namespace) -> int:
    guard_paid_action(args.prompt, args.confirm_spend, "ElevenLabs Music", max_chars=1000)
    api_key = load_env_value("ELEVENLABS_API_KEY")
    if not api_key:
        raise RuntimeError("Missing ELEVENLABS_API_KEY in environment or .env")

    payload = {
        "prompt": args.prompt,
        "music_length_ms": int(args.duration * 1000),
        "force_instrumental": bool(args.instrumental),
    }
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/music",
        data=body,
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    def _call() -> bytes:
        with urllib.request.urlopen(req, timeout=180) as resp:
            return resp.read()

    audio_bytes = retry_on_429(_call)
    out_path.write_bytes(audio_bytes)
    print(json.dumps({"status": "generated", "platform": "elevenlabs_music", "output": str(out_path), "bytes": len(audio_bytes)}))
    return 0


def cmd_stable_audio(args: argparse.Namespace) -> int:
    guard_paid_action(args.prompt, args.confirm_spend, "Stable Audio 2", max_chars=500)
    api_key = load_env_value("STABILITY_API_KEY")
    if not api_key:
        raise RuntimeError("Missing STABILITY_API_KEY in environment or .env")

    boundary = "----VibeMusicBoundary7MA4YWxkTrZu0gW"
    fields = {
        "prompt": args.prompt,
        "duration": str(args.duration),
        "output_format": args.format,
    }
    if args.negative_prompt:
        fields["negative_prompt"] = args.negative_prompt

    parts = []
    for k, v in fields.items():
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8"))
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(parts)

    req = urllib.request.Request(
        "https://api.stability.ai/v2beta/audio/stable-audio-2/text-to-audio",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Accept": "audio/*",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
        method="POST",
    )

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    def _call() -> bytes:
        with urllib.request.urlopen(req, timeout=180) as resp:
            return resp.read()

    audio_bytes = retry_on_429(_call)
    out_path.write_bytes(audio_bytes)
    print(json.dumps({"status": "generated", "platform": "stable_audio", "output": str(out_path), "bytes": len(audio_bytes)}))
    return 0


def cmd_minimax(args: argparse.Namespace) -> int:
    """Wrapper for MiniMax `mmx` CLI adapted from `antigravity-awesome-skills/mmx-cli`."""
    guard_paid_action(args.prompt, args.confirm_spend, "MiniMax Music (mmx)", max_chars=500)
    mmx_bin = shutil.which("mmx")
    if not mmx_bin:
        raise RuntimeError("`mmx` CLI not found on PATH. Install reviewed MiniMax CLI and run `mmx auth login`.")

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [mmx_bin, "music", "generate", "--model", args.model, "--prompt", args.prompt, "--out", str(out_path), "--quiet"]
    if args.instrumental:
        cmd.append("--instrumental")
    elif args.lyrics:
        cmd.extend(["--lyrics", args.lyrics])
    if args.dry_run:
        cmd.append("--dry-run")

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"mmx failed (exit {res.returncode}): {res.stderr.strip() or res.stdout.strip()}")
    print(json.dumps({"status": "generated" if not args.dry_run else "dry_run", "platform": "minimax_music", "output": str(out_path)}))
    return 0


def cmd_sfxmint_search(args: argparse.Namespace) -> int:
    """Keyless CC0 SFX search adapted from `antigravity-awesome-skills/sfxmint`."""
    params = {
        "q": args.query,
        "response": "structured",
        "limit": str(args.limit),
        "format": args.format,
        "via": "skill",
    }
    if args.max_duration_ms:
        params["max_duration_ms"] = str(args.max_duration_ms)
    url = "https://sfxmint.com/api/v1/search?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "VibeMusicProducer/2.0"})

    def _call() -> str:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8")

    raw = retry_on_429(_call)
    print(raw)
    return 0


def cmd_sfxmint_download(args: argparse.Namespace) -> int:
    """Downloads a user-chosen CC0 SFX URL from SFXMint and computes SHA256."""
    if not args.url.startswith("https://sfxmint.com/"):
        raise ValueError("Refusing non-SFXMint HTTPS URL.")
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(args.url, headers={"User-Agent": "VibeMusicProducer/2.0"})

    def _call() -> bytes:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.read()

    data = retry_on_429(_call)
    out_path.write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    print(json.dumps({"status": "downloaded", "license": "CC0-1.0", "output": str(out_path), "bytes": len(data), "sha256": sha}))
    return 0


def cmd_musicgen_local(args: argparse.Namespace) -> int:
    """Runs local Meta MusicGen via Hugging Face transformers if installed."""
    check = MusicGroundingOracle.validate_style_prompt(args.prompt, max_chars=300)
    if not check["passed"]:
        raise ValueError(f"Prompt rejected: {'; '.join(check['issues'])}")

    try:
        import scipy.io.wavfile as wavfile  # type: ignore
        import torch  # type: ignore
        from transformers import AutoProcessor, MusicgenForConditionalGeneration  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            f"Local MusicGen requires `torch`, `transformers`, and `scipy` ({exc}). "
            "Install them in a virtual environment or use Mode 2 / Hugging Face MCP."
        ) from exc

    device = "cuda" if torch.cuda.is_available() else "cpu"
    processor = AutoProcessor.from_pretrained(args.model)
    model = MusicgenForConditionalGeneration.from_pretrained(args.model).to(device)
    inputs = processor(text=[args.prompt], padding=True, return_tensors="pt").to(device)
    max_new_tokens = int(args.duration * 50)  # ~50 tokens per second for MusicGen EnCodec
    audio_values = model.generate(**inputs, max_new_tokens=max_new_tokens)

    sampling_rate = model.config.audio_encoder.sampling_rate
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(out_path), rate=sampling_rate, data=audio_values[0, 0].cpu().numpy())
    print(json.dumps({"status": "generated", "platform": "musicgen_local", "device": device, "output": str(out_path)}))
    return 0


def cmd_colab_musicgen(args: argparse.Namespace) -> int:
    """Offloads Meta MusicGen (e.g. musicgen-large) to Google Colab GPU via Google Drive Folder Sync."""
    check = MusicGroundingOracle.validate_style_prompt(args.prompt, max_chars=400)
    if not check["passed"]:
        raise ValueError(f"Prompt rejected by Guardrails: {'; '.join(check['issues'])}")

    out_path = Path(args.out).resolve()
    res = colab_gdrive_worker.submit_and_collect(
        task="musicgen",
        input_paths=[],
        output_dir=out_path.parent,
        params={
            "prompt": args.prompt,
            "model": args.model,
            "duration": args.duration,
            "output_filename": out_path.name,
        },
        confirm_compute=args.confirm_compute,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    if res.get("status") == "fallback":
        return colab_gdrive_worker.EXIT_FALLBACK
    return 0 if res.get("status") == "success" else 1


def cmd_colab_stable_audio(args: argparse.Namespace) -> int:
    """Offloads Stable Audio Open 1.0 to Google Colab GPU via Google Drive Folder Sync."""
    check = MusicGroundingOracle.validate_style_prompt(args.prompt, max_chars=500)
    if not check["passed"]:
        raise ValueError(f"Prompt rejected by Guardrails: {'; '.join(check['issues'])}")

    out_path = Path(args.out).resolve()
    res = colab_gdrive_worker.submit_and_collect(
        task="stable_audio",
        input_paths=[],
        output_dir=out_path.parent,
        params={
            "prompt": args.prompt,
            "negative_prompt": args.negative_prompt,
            "duration": args.duration,
            "steps": args.steps,
            "output_filename": out_path.name,
        },
        confirm_compute=args.confirm_compute,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    if res.get("status") == "fallback":
        return colab_gdrive_worker.EXIT_FALLBACK
    return 0 if res.get("status") == "success" else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Mode 1 Multi-Platform Music & SFX Connectors")
    sub = parser.add_subparsers(dest="command", required=True)

    p_el = sub.add_parser("elevenlabs", help="Generate music via ElevenLabs Music REST API")
    p_el.add_argument("--prompt", required=True)
    p_el.add_argument("--duration", type=int, default=60)
    p_el.add_argument("--instrumental", action="store_true")
    p_el.add_argument("--out", required=True)
    p_el.add_argument("--confirm-spend", action="store_true", help="Required FinOps Approval Gate flag")

    p_sa = sub.add_parser("stable-audio", help="Generate instrumental/SFX via Stable Audio 2 API")
    p_sa.add_argument("--prompt", required=True)
    p_sa.add_argument("--negative-prompt", default="")
    p_sa.add_argument("--duration", type=int, default=45)
    p_sa.add_argument("--format", choices=["wav", "mp3"], default="wav")
    p_sa.add_argument("--out", required=True)
    p_sa.add_argument("--confirm-spend", action="store_true", help="Required FinOps Approval Gate flag")

    p_mm = sub.add_parser("minimax", help="Generate music via MiniMax `mmx` CLI")
    p_mm.add_argument("--prompt", required=True)
    p_mm.add_argument("--lyrics", default="")
    p_mm.add_argument("--model", default="music-3.0")
    p_mm.add_argument("--instrumental", action="store_true")
    p_mm.add_argument("--dry-run", action="store_true")
    p_mm.add_argument("--out", required=True)
    p_mm.add_argument("--confirm-spend", action="store_true", help="Required FinOps Approval Gate flag")

    p_sfxs = sub.add_parser("sfxmint-search", help="Keyless CC0 SFX search on SFXMint")
    p_sfxs.add_argument("--query", required=True)
    p_sfxs.add_argument("--limit", type=int, default=3)
    p_sfxs.add_argument("--format", choices=["wav", "mp3"], default="wav")
    p_sfxs.add_argument("--max-duration-ms", type=int, default=0)

    p_sfxd = sub.add_parser("sfxmint-download", help="Download chosen CC0 SFX from SFXMint")
    p_sfxd.add_argument("--url", required=True)
    p_sfxd.add_argument("--out", required=True)

    p_mg = sub.add_parser("musicgen-local", help="Run local Meta MusicGen model")
    p_mg.add_argument("--prompt", required=True)
    p_mg.add_argument("--model", default="facebook/musicgen-small")
    p_mg.add_argument("--duration", type=int, default=15)
    p_mg.add_argument("--out", required=True)

    p_cmg = sub.add_parser("colab-musicgen", help="Generate via Meta MusicGen on Colab GPU (Google Drive Sync)")
    p_cmg.add_argument("--prompt", required=True)
    p_cmg.add_argument("--model", default="facebook/musicgen-large")
    p_cmg.add_argument("--duration", type=int, default=20)
    p_cmg.add_argument("--out", required=True, help="Output WAV path under tracks/ or exports/ (never stocks/)")
    p_cmg.add_argument("--confirm-compute", action="store_true", help="Confirm Colab Compute Units for duration > 30s")

    p_csa = sub.add_parser("colab-stable-audio", help="Generate via Stable Audio Open 1.0 on Colab GPU (Google Drive Sync)")
    p_csa.add_argument("--prompt", required=True)
    p_csa.add_argument("--negative-prompt", default="low quality, distorted, muddy")
    p_csa.add_argument("--duration", type=float, default=30.0)
    p_csa.add_argument("--steps", type=int, default=100)
    p_csa.add_argument("--out", required=True, help="Output WAV path under tracks/ or exports/ (never stocks/)")
    p_csa.add_argument("--confirm-compute", action="store_true", help="Confirm Colab Compute Units for duration > 30s")

    args = parser.parse_args()
    handlers = {
        "elevenlabs": cmd_elevenlabs,
        "stable-audio": cmd_stable_audio,
        "minimax": cmd_minimax,
        "sfxmint-search": cmd_sfxmint_search,
        "sfxmint-download": cmd_sfxmint_download,
        "musicgen-local": cmd_musicgen_local,
        "colab-musicgen": cmd_colab_musicgen,
        "colab-stable-audio": cmd_colab_stable_audio,
    }
    return handlers[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
