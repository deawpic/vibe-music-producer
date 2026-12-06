#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vibe Music Producer — Upgrade #1 & #5:
Audio BPM/Key Analyzer, Beat-Match Calculator & Copyright-Safe Reference-to-Vibe Blueprint Engine.

Design:
- Works out-of-the-box with Python stdlib + FFmpeg/FFprobe (zero mandatory pip deps).
- Uses optional `librosa` + `numpy` when installed for high-precision BPM & Musical Key detection.
- Enforces Grounding Oracle Iron Law: never guesses or fabricates Musical Key if librosa is absent.
- Strictly READ-ONLY on input audio files.
"""

import argparse
import datetime
import json
import math
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from typing import Any, Dict, List, Optional, Tuple
import wave

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from harness.cache import DualLayerCache
from harness.document_exporter import audit_document_formatting


def require_ffmpeg() -> None:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg/FFprobe not found on PATH.")


def ffprobe_basic(audio_path: Path) -> Dict[str, Any]:
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(audio_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = data.get("format", {})
    return {
        "file": audio_path.name,
        "path": str(audio_path.resolve()),
        "duration_sec": round(float(fmt.get("duration", 0.0)), 3),
        "codec": stream.get("codec_name", "unknown"),
        "sample_rate": int(stream.get("sample_rate", 0) or 0),
        "channels": int(stream.get("channels", 0) or 0),
    }


def measure_loudness(audio_path: Path) -> Tuple[Optional[float], Optional[float]]:
    cmd = [
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(audio_path),
        "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    match = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", res.stderr)
    if not match:
        return None, None
    try:
        j = json.loads(match.group(0))
        return float(j.get("input_i", 0.0)), float(j.get("input_tp", 0.0))
    except (ValueError, json.JSONDecodeError):
        return None, None


def extract_mono_pcm(audio_path: Path, sample_rate: int = 11025, max_seconds: int = 180) -> Tuple[List[float], int]:
    """Converts audio into lightweight mono WAV in a temp dir for pure-Python energy/BPM analysis."""
    with tempfile.TemporaryDirectory(prefix="vibe_analyze_") as tmp:
        wav_path = Path(tmp) / "mono.wav"
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-t", str(max_seconds),
            "-i", str(audio_path),
            "-ac", "1", "-ar", str(sample_rate), "-c:a", "pcm_s16le",
            str(wav_path),
        ]
        subprocess.run(cmd, check=True)
        with wave.open(str(wav_path), "rb") as wf:
            n_frames = wf.getnframes()
            raw = wf.readframes(n_frames)
            samples = struct.unpack(f"<{n_frames}h", raw)
            # Normalize to [-1.0, 1.0]
            return [s / 32768.0 for s in samples], sample_rate


def compute_energy_curve(samples: List[float], sr: int, window_sec: float = 2.0) -> List[Dict[str, Any]]:
    """Computes RMS energy curve per time window to map Intro/Verse/Build/Drop/Outro structure."""
    win = max(1, int(sr * window_sec))
    curve: List[Dict[str, Any]] = []
    rms_values: List[float] = []
    for i in range(0, len(samples), win):
        chunk = samples[i : i + win]
        if not chunk:
            continue
        rms = math.sqrt(sum(x * x for x in chunk) / len(chunk))
        rms_values.append(rms)

    peak_rms = max(rms_values) if rms_values else 1e-6
    for idx, rms in enumerate(rms_values):
        db = round(20.0 * math.log10(max(rms, 1e-6)), 1)
        rel = rms / max(peak_rms, 1e-6)
        level = min(5, max(1, int(round(rel * 5))))
        curve.append({
            "start_sec": round(idx * window_sec, 1),
            "end_sec": round((idx + 1) * window_sec, 1),
            "rms_db": db,
            "energy_1_to_5": level,
        })
    return curve


def estimate_bpm_stdlib(samples: List[float], sr: int) -> Tuple[Optional[float], str]:
    """Pure-Python onset-flux autocorrelation BPM estimator (60–180 BPM)."""
    hop = max(1, int(sr * 0.02))  # 20ms frames -> 50 fps
    fps = sr / hop
    energies: List[float] = []
    for i in range(0, len(samples) - hop, hop):
        chunk = samples[i : i + hop]
        energies.append(sum(x * x for x in chunk) / hop)

    if len(energies) < int(fps * 4):
        return None, "stdlib_too_short"

    # Positive onset flux
    flux = [max(0.0, energies[i] - energies[i - 1]) for i in range(1, len(energies))]
    mean_f = sum(flux) / len(flux)
    flux = [f - mean_f for f in flux]

    min_lag = int(round(fps * 60.0 / 180.0))
    max_lag = int(round(fps * 60.0 / 60.0))
    best_lag = min_lag
    best_score = -1.0

    # Downsample window for speed on long tracks
    n = min(len(flux), int(fps * 60))
    for lag in range(min_lag, min(max_lag + 1, n // 2)):
        score = sum(flux[i] * flux[i + lag] for i in range(n - lag))
        if score > best_score:
            best_score = score
            best_lag = lag

    if best_score <= 0:
        return None, "stdlib_no_periodic_pulse"
    bpm = round(60.0 * fps / best_lag, 1)
    return bpm, "stdlib_onset_autocorr"


def detect_bpm_and_key_librosa(audio_path: Path) -> Optional[Dict[str, Any]]:
    """Optional high-accuracy BPM & Krumhansl-Schmuckler Key detection via librosa."""
    try:
        import librosa  # type: ignore
        import numpy as np  # type: ignore
    except ImportError:
        return None

    y, sr = librosa.load(str(audio_path), sr=22050, mono=True, duration=180.0)
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    bpm_val = float(tempo[0]) if hasattr(tempo, "__len__") else float(tempo)

    # Krumhansl-Schmuckler key profiles
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    chroma_mean = np.mean(chroma, axis=1)
    major_profile = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    minor_profile = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
    pitches = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

    best_key = "Unknown"
    best_corr = -2.0
    for i in range(12):
        maj_corr = float(np.corrcoef(chroma_mean, np.roll(major_profile, i))[0, 1])
        min_corr = float(np.corrcoef(chroma_mean, np.roll(minor_profile, i))[0, 1])
        if maj_corr > best_corr:
            best_corr = maj_corr
            best_key = f"{pitches[i]} Major"
        if min_corr > best_corr:
            best_corr = min_corr
            best_key = f"{pitches[i]} Minor"

    return {
        "bpm": round(bpm_val, 1),
        "bpm_method": "librosa_beat_track",
        "key": best_key,
        "key_confidence": round(best_corr, 3),
        "key_method": "librosa_chroma_cqt",
    }


def analyze_file(audio_path: Path, window_sec: float = 4.0) -> Dict[str, Any]:
    require_ffmpeg()
    stat = audio_path.stat()
    cache = DualLayerCache(db_path=ROOT_DIR / "cache" / "vibe_cache.db")
    key = DualLayerCache.generate_cache_key(
        "audio_analyzer", "v1",
        {"path": str(audio_path.resolve()), "mtime": stat.st_mtime, "size": stat.st_size, "win": window_sec},
    )
    cached = cache.get(key)
    if cached is not None:
        return cached

    basic = ffprobe_basic(audio_path)
    lufs, tp = measure_loudness(audio_path)
    samples, sr = extract_mono_pcm(audio_path)
    curve = compute_energy_curve(samples, sr, window_sec=window_sec)

    lib_res = detect_bpm_and_key_librosa(audio_path)
    if lib_res:
        bpm = lib_res["bpm"]
        bpm_method = lib_res["bpm_method"]
        musical_key = lib_res["key"]
        key_method = lib_res["key_method"]
    else:
        bpm, bpm_method = estimate_bpm_stdlib(samples, sr)
        musical_key = "Unmeasured (install optional `librosa` for exact key detection)"
        key_method = "unavailable"

    bar_sec = round(240.0 / bpm, 3) if bpm and bpm > 0 else None

    result = {
        **basic,
        "integrated_lufs": lufs,
        "true_peak_dbtp": tp,
        "estimated_bpm": bpm,
        "bpm_method": bpm_method,
        "bar_duration_sec": bar_sec,
        "detected_key": musical_key,
        "key_method": key_method,
        "energy_curve": curve,
    }
    cache.set(key, result, tag="audio_analysis", ttl_sec=86400)
    return result


def summarize_sections(curve: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Groups adjacent windows with similar energy into structural sections (Intro/Build/Peak/Outro)."""
    if not curve:
        return []
    sections: List[Dict[str, Any]] = []
    cur_start = curve[0]["start_sec"]
    cur_end = curve[0]["end_sec"]
    cur_levels = [curve[0]["energy_1_to_5"]]

    for pt in curve[1:]:
        avg = sum(cur_levels) / len(cur_levels)
        if abs(pt["energy_1_to_5"] - avg) <= 1.0 and (cur_end - cur_start) < 28.0:
            cur_end = pt["end_sec"]
            cur_levels.append(pt["energy_1_to_5"])
        else:
            sections.append({"start_sec": cur_start, "end_sec": cur_end, "energy": round(sum(cur_levels) / len(cur_levels), 1)})
            cur_start = pt["start_sec"]
            cur_end = pt["end_sec"]
            cur_levels = [pt["energy_1_to_5"]]
    sections.append({"start_sec": cur_start, "end_sec": cur_end, "energy": round(sum(cur_levels) / len(cur_levels), 1)})

    labeled: List[Dict[str, Any]] = []
    total = len(sections)
    for idx, sec in enumerate(sections):
        e = sec["energy"]
        if idx == 0 and e <= 3.2:
            role = "Intro / Setup"
        elif idx == total - 1 and e <= 3.2:
            role = "Outro / Release"
        elif e >= 4.2:
            role = "Chorus / Drop / Peak"
        elif e >= 3.0:
            role = "Verse / Groove / Build"
        else:
            role = "Bridge / Breakdown"
        labeled.append({**sec, "suggested_role": role})
    return labeled


def cmd_analyze(args: argparse.Namespace) -> int:
    res = analyze_file(Path(args.audio_file).resolve(), window_sec=args.window)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


def cmd_beat_match_calc(args: argparse.Namespace) -> int:
    """Computes exact FFmpeg tempo_ratio and pitch_semitones to align two tracks."""
    ratio = round(args.target_bpm / args.source_bpm, 5)
    semitones = args.pitch_semitones
    print(json.dumps({
        "source_bpm": args.source_bpm,
        "target_bpm": args.target_bpm,
        "tempo_ratio": ratio,
        "pitch_semitones": semitones,
        "assembler_snippet": {
            "source_bpm": args.source_bpm,
            "target_bpm": args.target_bpm,
            "pitch_semitones": semitones,
        },
        "note": "Keep tempo_ratio between 0.85 and 1.15 for minimal audio artifacts.",
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_reference_blueprint(args: argparse.Namespace) -> int:
    """Generates a copyright-safe Structural Vibe Blueprint Markdown in ./output/ (Upgrade #5)."""
    audio_path = Path(args.audio_file).resolve()
    info = analyze_file(audio_path, window_sec=args.window)
    sections = summarize_sections(info["energy_curve"])
    date_str = datetime.date.today().isoformat()
    slug = args.slug or re.sub(r"[^a-z0-9\-]+", "-", audio_path.stem.lower()).strip("-") or "reference-vibe"

    bpm_str = str(info["estimated_bpm"]) if info["estimated_bpm"] else "Unmeasured"
    bar_str = f"{info['bar_duration_sec']} s" if info["bar_duration_sec"] else "n/a"

    lines = [
        f"# Reference-to-Vibe Blueprint: {slug}",
        "",
        f"- **Date:** `{date_str}`",
        f"- **Analyzed Reference File:** `{info['file']}` *(Read-Only Analysis — Zero Melody/Lyric Copying)*",
        f"- **Measured Duration:** `{info['duration_sec']} s`",
        f"- **Estimated Tempo:** `{bpm_str} BPM` (`{info['bpm_method']}`, Bar $\\approx$ `{bar_str}`)",
        f"- **Detected Key:** `{info['detected_key']}`",
        f"- **Measured Loudness:** `{info['integrated_lufs']} LUFS` | True Peak `{info['true_peak_dbtp']} dBTP`",
        "",
        "## Copyright-Safe Adaptation Rule",
        "",
        "ใช้เฉพาะ **โครงสร้างพลังงาน (Energy Arc), ช่วง BPM, และบรรยากาศมิกซ์** จากผลวิเคราะห์ด้านล่างเพื่อสร้างงานดนตรีต้นฉบับใหม่ ห้ามคัดลอกทำนอง เนื้อร้อง หรือระบุชื่อศิลปินต้นฉบับลงใน Prompt โดยเด็ดขาด",
        "",
        "## Structural Energy Map (Measured from Audio)",
        "",
        "| Segment | Time Window (s) | Avg Energy (1–5) | Suggested Arrangement Role |",
        "| :--- | :--- | :--- | :--- |",
    ]

    for idx, s in enumerate(sections, 1):
        lines.append(f"| `{idx:02d}` | `{s['start_sec']}–{s['end_sec']}` | `{s['energy']}/5` | {s['suggested_role']} |")

    lines.extend([
        "",
        "## Production Flow",
        "",
        "```mermaid",
        "flowchart LR",
        '    Ref["Reference Audio (Read-Only)"] --> Meas["FFmpeg / Librosa Energy & BPM Analysis"]',
        '    Meas --> NewVibe["Original Genre & Instrumentation Prompt"]',
        '    NewVibe --> Gen["Mode 1 / Mode 2 Generation or Mode 3 Assembly"]',
        "```",
        "",
    ])

    md = "\n".join(lines)
    fmt = audit_document_formatting(md)
    if not fmt["passed"]:
        raise RuntimeError(f"Format audit failed: {fmt['violations']}")

    out_file = ROOT_DIR / "output" / f"{date_str}-{slug}-reference-blueprint.md"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(md, encoding="utf-8")
    print(json.dumps({"status": "exported", "blueprint_path": str(out_file), "estimated_bpm": info["estimated_bpm"], "detected_key": info["detected_key"], "sections": len(sections)}, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Audio BPM/Key Analyzer, Beat-Match & Reference-to-Vibe Engine")
    sub = parser.add_subparsers(dest="command", required=True)

    p_an = sub.add_parser("analyze", help="Analyze BPM, Key (if librosa installed), LUFS, and Energy Curve")
    p_an.add_argument("audio_file", help="Path to audio file")
    p_an.add_argument("--window", type=float, default=4.0, help="Energy window size in seconds")

    p_bm = sub.add_parser("beat-match", help="Compute tempo_ratio & pitch_semitones for audio_assembler.py")
    p_bm.add_argument("--source-bpm", type=float, required=True)
    p_bm.add_argument("--target-bpm", type=float, required=True)
    p_bm.add_argument("--pitch-semitones", type=float, default=0.0)

    p_ref = sub.add_parser("reference-blueprint", help="Create copyright-safe Energy & BPM Vibe Blueprint in ./output/")
    p_ref.add_argument("audio_file", help="Path to reference audio or hummed voice memo")
    p_ref.add_argument("--slug", default="", help="Project slug for output filename")
    p_ref.add_argument("--window", type=float, default=4.0)

    args = parser.parse_args()
    if args.command == "analyze":
        return cmd_analyze(args)
    if args.command == "beat-match":
        return cmd_beat_match_calc(args)
    if args.command == "reference-blueprint":
        return cmd_reference_blueprint(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
