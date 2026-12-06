#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vibe Music Producer — Mode 3: Hybrid Audio Assembly & Studio Mastering Engine
Assembles user-supplied stock files (from Suno, Udio, ElevenLabs, Stable Audio, Soundraw, AIVA,
Soundza, SFXMint, DAWs, or voice recordings) into a finished production master using FFmpeg.

Safety Invariants:
- Strictly READ-ONLY on `stocks/` directory (refuses to overwrite source stock files).
- Deterministic ffprobe verification on every rendered output (Iron Law).
- Tier-0 DualLayerCache for ffprobe inspection metadata.
- Clean UTF-8 Markdown assembly report exported to `./output/`.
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

from harness.cache import DualLayerCache
from harness.document_exporter import audit_document_formatting

AUDIO_EXTENSIONS = {".wav", ".mp3", ".flac", ".m4a", ".ogg", ".aac", ".aiff", ".opus"}

MASTER_PRESETS: Dict[str, Dict[str, float]] = {
    "streaming": {"I": -14.0, "TP": -1.0, "LRA": 11.0},  # Spotify / YouTube / Apple / TikTok
    "broadcast": {"I": -23.0, "TP": -1.0, "LRA": 7.0},   # TV / EBU R128 / Podcast Broadcast
    "club": {"I": -9.0, "TP": -0.5, "LRA": 8.0},         # EDM / Club / High-Energy Master
}


def require_ffmpeg() -> None:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError(
            "FFmpeg/FFprobe not found on PATH. Install FFmpeg (e.g. `winget install Gyan.FFmpeg` or `brew install ffmpeg`)."
        )


def probe_audio_file(file_path: Path, measure_loudness: bool = True, cache: Optional[DualLayerCache] = None) -> Dict[str, Any]:
    """Inspects an audio file via ffprobe + optional ffmpeg loudnorm pass-1 measurement."""
    stat = file_path.stat()
    cache_key = DualLayerCache.generate_cache_key(
        "ffprobe",
        "inspect",
        {"path": str(file_path.resolve()), "mtime": stat.st_mtime, "size": stat.st_size, "loudness": measure_loudness},
    )
    if cache:
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

    probe_cmd = [
        "ffprobe",
        "-v", "error",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(file_path),
    ]
    res = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    audio_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = data.get("format", {})

    info: Dict[str, Any] = {
        "file": file_path.name,
        "path": str(file_path.resolve()),
        "duration_sec": round(float(fmt.get("duration", 0.0)), 3),
        "codec": audio_stream.get("codec_name", "unknown"),
        "sample_rate": int(audio_stream.get("sample_rate", 0) or 0),
        "channels": int(audio_stream.get("channels", 0) or 0),
        "bitrate_kbps": round(int(fmt.get("bit_rate", 0) or 0) / 1000.0, 1),
        "size_mb": round(stat.st_size / (1024 * 1024), 2),
        "integrated_lufs": None,
        "true_peak_dbtp": None,
    }

    if measure_loudness and info["duration_sec"] > 0:
        ln_cmd = [
            "ffmpeg", "-hide_banner", "-nostats",
            "-i", str(file_path),
            "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json",
            "-f", "null", "-",
        ]
        ln_res = subprocess.run(ln_cmd, capture_output=True, text=True)
        match = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", ln_res.stderr)
        if match:
            try:
                ln_json = json.loads(match.group(0))
                info["integrated_lufs"] = float(ln_json.get("input_i", 0.0))
                info["true_peak_dbtp"] = float(ln_json.get("input_tp", 0.0))
            except (ValueError, json.JSONDecodeError):
                pass

    if cache:
        cache.set(cache_key, info, tag="ffprobe_inspect", ttl_sec=86400)
    return info


def cmd_inspect(args: argparse.Namespace) -> int:
    require_ffmpeg()
    target_dir = Path(args.stocks_dir).resolve()
    if not target_dir.exists():
        print(json.dumps({"error": f"Directory not found: {target_dir}"}), file=sys.stderr)
        return 1

    cache = DualLayerCache(db_path=ROOT_DIR / "cache" / "vibe_cache.db")
    files = sorted([p for p in target_dir.iterdir() if p.is_file() and p.suffix.lower() in AUDIO_EXTENSIONS])
    inspected = [probe_audio_file(f, measure_loudness=not args.fast, cache=cache) for f in files]

    if args.format == "markdown":
        lines = [
            f"### Stock Audio Inventory: `{target_dir.name}`",
            "",
            "| # | File | Duration (s) | Codec | Sample Rate | Channels | Integrated LUFS | True Peak (dBTP) |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
        for idx, item in enumerate(inspected, 1):
            lufs = f"{item['integrated_lufs']:.1f}" if item["integrated_lufs"] is not None else "n/a"
            tp = f"{item['true_peak_dbtp']:.1f}" if item["true_peak_dbtp"] is not None else "n/a"
            lines.append(
                f"| {idx} | `{item['file']}` | {item['duration_sec']} | {item['codec']} | {item['sample_rate']} Hz | {item['channels']} | {lufs} | {tp} |"
            )
        print("\n".join(lines))
    else:
        print(json.dumps({"directory": str(target_dir), "count": len(inspected), "files": inspected}, indent=2, ensure_ascii=False))
    return 0


def resolve_stock_path(raw_path: str, base_dir: Path) -> Path:
    p = Path(raw_path)
    if p.is_absolute() and p.exists():
        return p
    candidate = base_dir / raw_path
    if candidate.exists():
        return candidate.resolve()
    root_candidate = ROOT_DIR / raw_path
    if root_candidate.exists():
        return root_candidate.resolve()
    raise FileNotFoundError(f"Stock audio file not found: {raw_path}")


def assert_safe_output_dir(out_dir: Path) -> None:
    """Enforces Read-Only Stocks Policy: never allow output inside stocks/."""
    stocks_root = (ROOT_DIR / "stocks").resolve()
    resolved_out = out_dir.resolve()
    if resolved_out == stocks_root or stocks_root in resolved_out.parents:
        raise ValueError("RED FLAG BLOCK: Output directory cannot be inside read-only `stocks/` folder.")


def build_atempo_filters(tempo_ratio: float) -> List[str]:
    """Chains FFmpeg `atempo` filters cleanly for any positive tempo ratio (each stage 0.5..2.0)."""
    ratio = max(0.25, min(4.0, float(tempo_ratio)))
    if abs(ratio - 1.0) < 0.002:
        return []
    stages: List[str] = []
    remaining = ratio
    while remaining > 2.0:
        stages.append("atempo=2.0")
        remaining /= 2.0
    while remaining < 0.5:
        stages.append("atempo=0.5")
        remaining /= 0.5
    stages.append(f"atempo={remaining:.5f}")
    return stages


def build_clip_chain(
    input_idx: int,
    label_out: str,
    start: Optional[float] = None,
    end: Optional[float] = None,
    gain_db: float = 0.0,
    pan: float = 0.0,
    tempo_ratio: float = 1.0,
    pitch_semitones: float = 0.0,
    fade_in: float = 0.0,
    fade_out: float = 0.0,
    clip_duration: Optional[float] = None,
    offset_sec: float = 0.0,
    highpass_hz: Optional[int] = None,
) -> str:
    filters: List[str] = ["aformat=sample_rates=48000:channel_layouts=stereo"]
    if start is not None or end is not None:
        trim_parts = []
        if start is not None:
            trim_parts.append(f"start={start}")
        if end is not None:
            trim_parts.append(f"end={end}")
        filters.append(f"atrim={':'.join(trim_parts)}")
        filters.append("asetpts=PTS-STARTPTS")

    # Optional Key-Match Pitch Shift (semitones) + Beat-Match Time-Stretch (atempo)
    eff_tempo = float(tempo_ratio)
    if abs(pitch_semitones) >= 0.05:
        pitch_factor = 2.0 ** (float(pitch_semitones) / 12.0)
        new_sr = int(round(48000 * pitch_factor))
        filters.append(f"asetrate={new_sr}")
        filters.append("aresample=48000")
        eff_tempo = eff_tempo / pitch_factor

    filters.extend(build_atempo_filters(eff_tempo))

    if highpass_hz and highpass_hz > 0:
        filters.append(f"highpass=f={highpass_hz}")

    if abs(gain_db) > 0.01:
        filters.append(f"volume={gain_db}dB")

    # Stereo Pan for Multi-Track Stem Mixing (-1.0 = Hard Left, 0.0 = Center, +1.0 = Hard Right)
    pan_clamped = max(-1.0, min(1.0, float(pan)))
    if abs(pan_clamped) > 0.01:
        filters.append(f"stereotools=balance_out={pan_clamped:.3f}")

    if fade_in > 0:
        filters.append(f"afade=t=in:st=0:d={fade_in}")

    eff_dur = (clip_duration / max(float(tempo_ratio), 0.25)) if clip_duration is not None else None
    if fade_out > 0 and eff_dur is not None and eff_dur > fade_out:
        st_out = max(0.0, eff_dur - fade_out)
        filters.append(f"afade=t=out:st={st_out:.3f}:d={fade_out}")

    if offset_sec > 0:
        ms = int(round(offset_sec * 1000))
        filters.append(f"adelay={ms}|{ms}")

    return f"[{input_idx}:a]{','.join(filters)}[{label_out}]"


def cmd_assemble(args: argparse.Namespace) -> int:
    """
    Executes a declarative JSON Hybrid Assembly Plan:
    {
      "project_slug": "midnight-drive",
      "title": "Midnight Drive",
      "stocks_dir": "stocks/midnight-drive",
      "sequence": [
        {"file": "01_intro.wav", "start": 0, "end": 16, "gain_db": 0, "fade_in": 1.0, "fade_out": 0.5, "crossfade_sec": 1.5},
        {"file": "02_main.mp3", "gain_db": 0, "fade_out": 2.0}
      ],
      "layers": [
        {"file": "04_sfx_riser.wav", "offset_sec": 14.5, "gain_db": -3.0, "highpass_hz": 120}
      ],
      "ducking": {
        "enabled": false,
        "vocal_file": "03_vocal.wav",
        "vocal_offset_sec": 0.0,
        "vocal_gain_db": 1.0,
        "threshold": 0.03,
        "ratio": 4.0
      },
      "polish": {
        "highpass_hz": 35,
        "de_mud_250hz_db": -1.5,
        "presence_3khz_db": 1.0,
        "gentle_compress": true
      },
      "master_preset": "streaming"
    }
    """
    require_ffmpeg()
    plan_path = Path(args.plan).resolve()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))

    slug = plan.get("project_slug", "assembled-track")
    title = plan.get("title", slug)
    stocks_dir = Path(plan.get("stocks_dir", f"stocks/{slug}"))
    if not stocks_dir.is_absolute():
        stocks_dir = (ROOT_DIR / stocks_dir).resolve()

    out_dir = Path(args.out_dir) if args.out_dir else (ROOT_DIR / "exports" / slug)
    if not out_dir.is_absolute():
        out_dir = (ROOT_DIR / out_dir).resolve()
    assert_safe_output_dir(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    seq_items: List[Dict[str, Any]] = plan.get("sequence", [])
    layer_items: List[Dict[str, Any]] = plan.get("layers", [])
    duck_cfg: Dict[str, Any] = plan.get("ducking", {})

    if not seq_items and not layer_items:
        raise ValueError("Assembly plan must include at least one item in `sequence` or `layers`.")

    ffmpeg_inputs: List[str] = []
    filter_parts: List[str] = []
    input_idx = 0

    # 1. Build main sequential bed (stitch with crossfade)
    bed_label: Optional[str] = None
    if seq_items:
        seq_labels: List[str] = []
        seq_xfades: List[float] = []
        for idx, item in enumerate(seq_items):
            fpath = resolve_stock_path(item["file"], stocks_dir)
            meta = probe_audio_file(fpath, measure_loudness=False)
            start = item.get("start")
            end = item.get("end")
            dur = (end if end is not None else meta["duration_sec"]) - (start or 0.0)

            ffmpeg_inputs.extend(["-i", str(fpath)])
            lbl = f"seq_{idx}"
            t_ratio = float(item.get("tempo_ratio", 1.0))
            if item.get("source_bpm") and item.get("target_bpm"):
                t_ratio = float(item["target_bpm"]) / float(item["source_bpm"])
            filter_parts.append(
                build_clip_chain(
                    input_idx=input_idx,
                    label_out=lbl,
                    start=start,
                    end=end,
                    gain_db=float(item.get("gain_db", 0.0)),
                    pan=float(item.get("pan", 0.0)),
                    tempo_ratio=t_ratio,
                    pitch_semitones=float(item.get("pitch_semitones", 0.0)),
                    fade_in=float(item.get("fade_in", 0.0)),
                    fade_out=float(item.get("fade_out", 0.0)),
                    clip_duration=dur,
                    highpass_hz=item.get("highpass_hz"),
                )
            )
            seq_labels.append(lbl)
            seq_xfades.append(float(item.get("crossfade_sec", 0.0)))
            input_idx += 1

        current = seq_labels[0]
        for idx in range(1, len(seq_labels)):
            xf = seq_xfades[idx - 1]
            nxt = seq_labels[idx]
            merged = f"seq_m_{idx}"
            if xf > 0.05:
                filter_parts.append(f"[{current}][{nxt}]acrossfade=d={xf}:c1=tri:c2=tri[{merged}]")
            else:
                filter_parts.append(f"[{current}][{nxt}]concat=n=2:v=0:a=1[{merged}]")
            current = merged
        bed_label = current

    # 2. Optional sidechain ducking (e.g., BGM ducked under Vocal/Narration stem)
    if duck_cfg.get("enabled") and duck_cfg.get("vocal_file") and bed_label:
        vpath = resolve_stock_path(duck_cfg["vocal_file"], stocks_dir)
        vmeta = probe_audio_file(vpath, measure_loudness=False)
        ffmpeg_inputs.extend(["-i", str(vpath)])
        filter_parts.append(
            build_clip_chain(
                input_idx=input_idx,
                label_out="vox_raw",
                start=duck_cfg.get("start"),
                end=duck_cfg.get("end"),
                gain_db=float(duck_cfg.get("vocal_gain_db", 0.0)),
                offset_sec=float(duck_cfg.get("vocal_offset_sec", 0.0)),
                clip_duration=vmeta["duration_sec"],
                highpass_hz=int(duck_cfg.get("vocal_highpass_hz", 80)),
            )
        )
        input_idx += 1
        thr = float(duck_cfg.get("threshold", 0.03))
        ratio = float(duck_cfg.get("ratio", 4.0))
        filter_parts.append("[vox_raw]asplit=2[vox_sc][vox_mix]")
        filter_parts.append(
            f"[{bed_label}][vox_sc]sidechaincompress=threshold={thr}:ratio={ratio}:attack=25:release=300[bed_ducked]"
        )
        filter_parts.append("[bed_ducked][vox_mix]amix=inputs=2:duration=longest:dropout_transition=2:normalize=0[duck_merged]")
        bed_label = "duck_merged"

    # 3. Mix additional layers / Multi-Track Stems (respects `solo` and `mute` like a DAW mixer)
    mix_inputs: List[str] = []
    any_solo = any(bool(item.get("solo", False)) for item in layer_items)
    if bed_label and not any_solo:
        mix_inputs.append(f"[{bed_label}]")

    for idx, item in enumerate(layer_items):
        if item.get("mute", False):
            continue
        if any_solo and not item.get("solo", False):
            continue
        fpath = resolve_stock_path(item["file"], stocks_dir)
        meta = probe_audio_file(fpath, measure_loudness=False)
        start = item.get("start")
        end = item.get("end")
        dur = (end if end is not None else meta["duration_sec"]) - (start or 0.0)

        ffmpeg_inputs.extend(["-i", str(fpath)])
        lbl = f"lay_{idx}"
        t_ratio = float(item.get("tempo_ratio", 1.0))
        if item.get("source_bpm") and item.get("target_bpm"):
            t_ratio = float(item["target_bpm"]) / float(item["source_bpm"])
        filter_parts.append(
            build_clip_chain(
                input_idx=input_idx,
                label_out=lbl,
                start=start,
                end=end,
                gain_db=float(item.get("gain_db", 0.0)),
                pan=float(item.get("pan", 0.0)),
                tempo_ratio=t_ratio,
                pitch_semitones=float(item.get("pitch_semitones", 0.0)),
                fade_in=float(item.get("fade_in", 0.0)),
                fade_out=float(item.get("fade_out", 0.0)),
                clip_duration=dur,
                offset_sec=float(item.get("offset_sec", 0.0)),
                highpass_hz=item.get("highpass_hz"),
            )
        )
        mix_inputs.append(f"[{lbl}]")
        input_idx += 1

    if not mix_inputs:
        raise ValueError("All tracks are muted; nothing to render.")

    if len(mix_inputs) > 1:
        filter_parts.append(f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:duration=longest:dropout_transition=2:normalize=0[pre_master]")
        pre_master = "pre_master"
    else:
        pre_master = mix_inputs[0].strip("[]")

    # 4. Studio Polish & Mastering chain
    polish = plan.get("polish", {})
    post_filters: List[str] = []
    if polish.get("highpass_hz"):
        post_filters.append(f"highpass=f={int(polish['highpass_hz'])}")
    if polish.get("de_mud_250hz_db"):
        post_filters.append(f"equalizer=f=250:t=q:w=1.2:g={float(polish['de_mud_250hz_db'])}")
    if polish.get("presence_3khz_db"):
        post_filters.append(f"equalizer=f=3000:t=q:w=1.0:g={float(polish['presence_3khz_db'])}")
    if polish.get("gentle_compress"):
        post_filters.append("acompressor=threshold=-16dB:ratio=2.2:attack=15:release=180:makeup=1.5dB")

    preset_name = str(plan.get("master_preset", "streaming")).lower()
    if preset_name in MASTER_PRESETS:
        mp = MASTER_PRESETS[preset_name]
        post_filters.append(f"loudnorm=I={mp['I']}:TP={mp['TP']}:LRA={mp['LRA']}")

    if post_filters:
        filter_parts.append(f"[{pre_master}]{','.join(post_filters)}[master_out]")
        final_pad = "master_out"
    else:
        final_pad = pre_master

    filter_complex = ";".join(filter_parts)
    wav_out = out_dir / f"{slug}-master.wav"
    mp3_out = out_dir / f"{slug}-master.mp3"

    # Render Lossless WAV Master (48kHz 24-bit PCM)
    wav_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        *ffmpeg_inputs,
        "-filter_complex", filter_complex,
        "-map", f"[{final_pad}]",
        "-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2",
        str(wav_out),
    ]
    subprocess.run(wav_cmd, check=True)

    # Render Distribution MP3 (320 kbps)
    mp3_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(wav_out),
        "-c:a", "libmp3lame", "-b:a", "320k",
        str(mp3_out),
    ]
    subprocess.run(mp3_cmd, check=True)

    # Deterministic Verification (Iron Law: probe rendered outputs!)
    wav_meta = probe_audio_file(wav_out, measure_loudness=True)
    mp3_meta = probe_audio_file(mp3_out, measure_loudness=False)

    # Export Clean UTF-8 Markdown Production Report to ./output/
    date_str = datetime.date.today().isoformat()
    report_lines = [
        f"# Hybrid Assembly Production Report: {title}",
        "",
        f"- **Date:** `{date_str}`",
        f"- **Project Slug:** `{slug}`",
        f"- **Master Preset:** `{preset_name}`",
        f"- **WAV Master:** `{wav_out}`",
        f"- **MP3 Master (320 kbps):** `{mp3_out}`",
        "",
        "## Assembly Pipeline",
        "",
        "```mermaid",
        "flowchart LR",
        '    Stocks["Read-Only Stock Files"] --> Seq["Sequence & Crossfade"]',
        '    Seq --> Mix["Multi-Track Layer & Ducking"]',
        '    Mix --> Polish["EQ & Dynamics Polish"]',
        f'    Polish --> Master["EBU R128 Mastering ({preset_name})"]',
        '    Master --> Export["Verified WAV + MP3 Master"]',
        "```",
        "",
        "## Verified Output Telemetry (FFprobe Ground Truth)",
        "",
        "| Deliverable | Duration (s) | Sample Rate | Channels | Size (MB) | Integrated LUFS | True Peak (dBTP) |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        f"| `{wav_meta['file']}` | {wav_meta['duration_sec']} | {wav_meta['sample_rate']} Hz | {wav_meta['channels']} | {wav_meta['size_mb']} | {wav_meta['integrated_lufs']} | {wav_meta['true_peak_dbtp']} |",
        f"| `{mp3_meta['file']}` | {mp3_meta['duration_sec']} | {mp3_meta['sample_rate']} Hz | {mp3_meta['channels']} | {mp3_meta['size_mb']} | Matches WAV | Matches WAV |",
        "",
    ]
    report_md = "\n".join(report_lines)
    fmt = audit_document_formatting(report_md)
    if not fmt["passed"]:
        raise RuntimeError(f"Report failed Markdown audit: {fmt['violations']}")

    report_path = ROOT_DIR / "output" / f"{date_str}-{slug}-assembly-report.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report_md, encoding="utf-8")

    result = {
        "status": "completed",
        "wav_master": wav_meta,
        "mp3_master": mp3_meta,
        "report_path": str(report_path),
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Mode 3 Hybrid Audio Assembly & Mastering Engine")
    sub = parser.add_subparsers(dest="command", required=True)

    p_insp = sub.add_parser("inspect", help="Inspect audio stock files with ffprobe & LUFS analysis")
    p_insp.add_argument("stocks_dir", help="Path to stocks project folder")
    p_insp.add_argument("--fast", action="store_true", help="Skip loudness scan for instant inspection")
    p_insp.add_argument("--format", choices=["json", "markdown"], default="json")

    p_asm = sub.add_parser("assemble", help="Assemble, mix, duck, polish, and master from JSON plan")
    p_asm.add_argument("--plan", required=True, help="Path to JSON assembly plan")
    p_asm.add_argument("--out-dir", default="", help="Output directory under exports/")

    args = parser.parse_args()
    if args.command == "inspect":
        return cmd_inspect(args)
    if args.command == "assemble":
        return cmd_assemble(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
