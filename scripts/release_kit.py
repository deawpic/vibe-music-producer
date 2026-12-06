#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vibe Music Producer — Upgrade #4: Release & Distribution Kit Generator
Generates a complete release-ready bundle in `./output/<YYYY-MM-DD>-<slug>-release-kit/`:
1. `lyrics.lrc` — Synchronized LRC timecoded lyrics for Spotify / Apple Music / Players
2. `subtitles.srt` — Standard SRT captions for YouTube / TikTok / Reels / Music Videos
3. `cover_art_prompts.md` — 3 Aspect-Ratio Cover Art Master Prompts (1:1, 16:9, 9:16)
4. `release_manifest.json` — Structured Release Metadata, Provenance, License & AI Disclosure Ledger
5. `./output/<YYYY-MM-DD>-<slug>-release-kit.md` — Clean UTF-8 Markdown Summary Report (HarnessMaster Clean Gate)
"""

import argparse
import datetime
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Any, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from harness.document_exporter import audit_document_formatting
from harness.grounding_oracle import MusicGroundingOracle


def fmt_lrc_time(sec: float) -> str:
    sec = max(0.0, sec)
    mins = int(sec // 60)
    rem = sec - mins * 60
    return f"[{mins:02d}:{rem:05.2f}]"


def fmt_srt_time(sec: float) -> str:
    sec = max(0.0, sec)
    hrs = int(sec // 3600)
    mins = int((sec % 3600) // 60)
    secs = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def probe_master_duration(audio_path: Optional[Path]) -> Optional[float]:
    if not audio_path or not audio_path.exists() or not shutil.which("ffprobe"):
        return None
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and res.stdout.strip():
        try:
            return round(float(res.stdout.strip()), 2)
        except ValueError:
            return None
    return None


def build_timed_lyrics(lyrics: str, total_duration_sec: float, intro_offset_sec: float = 8.0) -> List[Dict[str, Any]]:
    """Distributes non-tag lyric lines evenly across [intro_offset, total_duration - 4s] as starter timecodes."""
    raw_lines = [ln.strip() for ln in lyrics.splitlines() if ln.strip()]
    singable = [ln for ln in raw_lines if not (ln.startswith("[") and ln.endswith("]"))]
    if not singable:
        return []
    usable = max(10.0, total_duration_sec - intro_offset_sec - 4.0)
    step = usable / len(singable)
    timed: List[Dict[str, Any]] = []
    for idx, line in enumerate(singable):
        st = round(intro_offset_sec + idx * step, 2)
        en = round(min(total_duration_sec, st + max(1.8, step - 0.15)), 2)
        timed.append({"index": idx + 1, "start": st, "end": en, "text": line})
    return timed


def generate_kit(spec: Dict[str, Any]) -> Dict[str, Any]:
    title = spec.get("title", "Untitled Release")
    slug = spec.get("slug") or re.sub(r"[^a-z0-9\-]+", "-", title.lower()).strip("-") or "untitled"
    artist = spec.get("artist", "Independent Artist")
    genre = spec.get("genre", "Pop")
    mood = spec.get("mood", "Atmospheric")
    bpm = int(spec.get("bpm", 110))
    key = spec.get("key", "C Major")
    language = spec.get("language", "Thai")
    platforms_used: List[str] = spec.get("platforms_used", ["Unknown"])
    sfx_sources: List[Dict[str, str]] = spec.get("sfx_sources", [])
    lyrics = spec.get("lyrics", "")
    visual_theme = spec.get("visual_theme", f"{mood} aesthetic inspired by {genre}")
    date_str = spec.get("date", datetime.date.today().isoformat())

    master_path = Path(spec["master_audio"]) if spec.get("master_audio") else None
    if master_path and not master_path.is_absolute():
        master_path = (ROOT_DIR / master_path).resolve()

    verified_dur = probe_master_duration(master_path)
    duration_sec = verified_dur or float(spec.get("duration_sec", 180.0))

    # Red flag check on text fields
    rf = MusicGroundingOracle.check_red_flags(f"{title} {artist} {genre} {mood} {visual_theme}")
    if rf["critical_block"]:
        raise ValueError(f"Blocked by Red Flag Interceptor: {rf['findings']}")

    kit_dir = ROOT_DIR / "output" / f"{date_str}-{slug}-release-kit"
    kit_dir.mkdir(parents=True, exist_ok=True)

    # 1 & 2. LRC + SRT
    timed = build_timed_lyrics(lyrics, duration_sec, intro_offset_sec=float(spec.get("intro_offset_sec", 8.0)))
    lrc_path = kit_dir / "lyrics.lrc"
    srt_path = kit_dir / "subtitles.srt"

    lrc_lines = [
        f"[ti:{title}]",
        f"[ar:{artist}]",
        f"[by:Vibe Music Producer Harness]",
        "",
    ]
    srt_lines: List[str] = []
    for item in timed:
        lrc_lines.append(f"{fmt_lrc_time(item['start'])}{item['text']}")
        srt_lines.extend([
            str(item["index"]),
            f"{fmt_srt_time(item['start'])} --> {fmt_srt_time(item['end'])}",
            item["text"],
            "",
        ])

    lrc_path.write_text("\n".join(lrc_lines) + "\n", encoding="utf-8")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    # 3. Cover Art Master Prompts
    cover_md = "\n".join([
        f"# Cover Art Master Prompts: {title}",
        "",
        f"- **Genre / Mood:** {genre} | {mood}",
        f"- **Visual Theme:** {visual_theme}",
        "",
        "## 1. Streaming Album Cover (1:1 — 3000x3000 px)",
        "```text",
        f"Editorial music album cover art, 1:1 square composition, {visual_theme}, evocative {mood} lighting, rich cinematic color grading, tactile film grain, strong central focal point, zero text, no watermarks, ultra-crisp studio quality",
        "```",
        "",
        "## 2. YouTube Music / Banner Artwork (16:9 — 3840x2160 px)",
        "```text",
        f"Widescreen 16:9 cinematic music visualizer backdrop, {visual_theme}, expansive atmospheric depth, {mood} palette, subtle moody lighting flares, clean negative space on left third for title typography, zero embedded text, 4K detail",
        "```",
        "",
        "## 3. TikTok / Reels / Spotify Canvas Loop (9:16 — 1080x1920 px)",
        "```text",
        f"Vertical 9:16 motion-ready music artwork, {visual_theme}, hypnotic {mood} atmosphere, centered silhouette and glowing ambient accents suited for gentle seamless loop animation, zero text",
        "```",
        "",
    ])
    cover_path = kit_dir / "cover_art_prompts.md"
    cover_path.write_text(cover_md, encoding="utf-8")

    # 4. Release Manifest JSON
    manifest = {
        "schema_version": "1.0.0",
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "title": title,
        "slug": slug,
        "artist": artist,
        "genre": genre,
        "mood": mood,
        "bpm": bpm,
        "key": key,
        "language": language,
        "duration_sec": duration_sec,
        "duration_verified_by_ffprobe": verified_dur is not None,
        "master_audio_path": str(master_path) if master_path else None,
        "platforms_used": platforms_used,
        "sfx_sources": sfx_sources,
        "ai_disclosure_checklist": {
            "ai_assisted_generation": True,
            "verify_platform_commercial_tier": "Confirm paid/commercial tier terms for every listed platform before monetization.",
            "store_disclosure_note": "Disclose AI-generated audio where required by platform or store policies (e.g., YouTube Altered Content, Steam, DSP guidelines).",
        },
        "deliverables": {
            "lrc": str(lrc_path),
            "srt": str(srt_path),
            "cover_art_prompts": str(cover_path),
        },
    }
    manifest_path = kit_dir / "release_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 5. Clean UTF-8 Markdown Summary in ./output/
    summary_lines = [
        f"# Release & Distribution Kit: {title}",
        "",
        f"- **Date:** `{date_str}`",
        f"- **Artist:** {artist}",
        f"- **Genre / Mood:** {genre} | {mood}",
        f"- **Tempo / Key / Language:** `{bpm} BPM` | `{key}` | `{language}`",
        f"- **Duration:** `{duration_sec} s` *(FFprobe Verified: `{verified_dur is not None}`)*",
        "",
        "## Release Pipeline",
        "",
        "```mermaid",
        "flowchart LR",
        '    Master["Master Audio (WAV + MP3)"] --> Kit["Release Kit Bundle"]',
        '    Kit --> LRC["lyrics.lrc & subtitles.srt"]',
        '    Kit --> Cover["Cover Art Prompts (1:1, 16:9, 9:16)"]',
        '    Kit --> Legal["License & AI Disclosure Ledger"]',
        "```",
        "",
        "## Generated Deliverables",
        "",
        "| File | Purpose | Notes |",
        "| :--- | :--- | :--- |",
        f"| `{lrc_path.name}` | Synchronized Lyrics (LRC) | {len(timed)} timed lines (fine-tune timestamps to vocal onset) |",
        f"| `{srt_path.name}` | Video Subtitles (SRT) | Ready for YouTube / TikTok / Reels |",
        f"| `{cover_path.name}` | Cover Art Master Prompts | 1:1 Streaming, 16:9 YouTube, 9:16 Canvas |",
        f"| `{manifest_path.name}` | Release Metadata & Rights Ledger | Platforms, SFX Attribution & AI Disclosure |",
        "",
        "## Platform Provenance & Licensing Checklist",
        "",
        f"- **AI Platforms Used:** {', '.join(platforms_used)}",
        "- **Commercial Rights Reminder:** ตรวจสอบเงื่อนไขแพ็กเกจเชิงพาณิชย์ของทุกแพลตฟอร์มที่ใช้ก่อนเผยแพร่สร้างรายได้ (ไม่สามารถรับประกันลิขสิทธิ์ 100% แทนผู้ให้บริการได้)",
        "- **AI Disclosure:** เปิดเผยการใช้ AI ตามนโยบายของช่องทางเผยแพร่ (เช่น YouTube Altered Content, Steam, หรือ Distributor)",
        "",
    ]
    summary_md = "\n".join(summary_lines)
    fmt = audit_document_formatting(summary_md)
    if not fmt["passed"]:
        raise RuntimeError(f"Release summary failed format audit: {fmt['violations']}")

    summary_path = ROOT_DIR / "output" / f"{date_str}-{slug}-release-kit.md"
    summary_path.write_text(summary_md, encoding="utf-8")

    return {
        "status": "generated",
        "kit_dir": str(kit_dir),
        "summary_report": str(summary_path),
        "timed_lines": len(timed),
        "duration_verified_by_ffprobe": verified_dur is not None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Release & Distribution Kit Generator (LRC, SRT, Cover Prompts, Manifest)")
    parser.add_argument("--spec-json", required=True, help="Path to JSON release specification")
    args = parser.parse_args()
    spec = json.loads(Path(args.spec_json).read_text(encoding="utf-8"))
    res = generate_kit(spec)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
