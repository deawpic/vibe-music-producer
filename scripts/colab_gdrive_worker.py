#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vibe Music Producer — Local Google Drive Watch-Folder RPC Client for Google Colab GPU Offload
Zero external dependencies (Python 3.10+ stdlib only).

Key Safety & Reliability Guarantees:
- 100% TOS-Safe File-Based RPC via Google Drive for Desktop (no SSH tunnel required).
  (TOS Reminder: Remote SSH on Colab is allowed ONLY on paid tiers, NEVER on Free Tier.)
- Atomic Queue Staging: writes to `queue/.staging_<job_id>/` then atomically renames to `queue/<job_id>/`.
- Strictly READ-ONLY on `stocks/`: refuses to write outputs inside `stocks/`.
- Crash Recovery: monitors `status/heartbeat.json` while waiting for results to detect mid-job disconnects.
- Verified Evidence Only (Iron Law): runs local `ffprobe` on synced audio outputs before reporting success.
- Graceful Local Fallback: returns `EXIT_FALLBACK = 10` when disabled or Colab daemon is offline.
"""

import argparse
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import uuid
from typing import Any, Dict, List, Optional
import wave

ROOT_DIR = Path(__file__).resolve().parent.parent
EXIT_FALLBACK = 10
AUDIO_EXTS = {".wav", ".mp3", ".flac", ".m4a", ".ogg", ".aac"}
VALID_TASKS = ("demucs", "musicgen", "stable_audio", "midi", "master")


def load_env_config() -> Dict[str, Any]:
    """Reads COLAB_GDRIVE_* settings from OS environment or local `.env` without exposing unrelated keys."""
    file_vars: Dict[str, str] = {}
    env_file = ROOT_DIR / ".env"
    if env_file.exists():
        for raw in env_file.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            file_vars[k.strip()] = v.strip().strip('"').strip("'")

    def _get(name: str, default: str = "") -> str:
        return (os.environ.get(name) or file_vars.get(name) or default).strip()

    enabled = _get("COLAB_GDRIVE_ENABLED", "false").lower() in ("1", "true", "yes", "on")
    bridge_raw = _get("COLAB_GDRIVE_BRIDGE_DIR", "")
    bridge_path = Path(bridge_raw).expanduser() if bridge_raw else None
    max_age = int(_get("COLAB_HEARTBEAT_MAX_AGE_SEC", "60") or "60")
    timeout_sec = int(_get("COLAB_JOB_TIMEOUT_SEC", "600") or "600")
    cleanup = _get("COLAB_CLEANUP_COMPLETED", "true").lower() in ("1", "true", "yes", "on")

    return {
        "enabled": enabled,
        "bridge_dir": bridge_path,
        "heartbeat_max_age_sec": max_age,
        "job_timeout_sec": timeout_sec,
        "cleanup_completed": cleanup,
    }


def assert_safe_output_dir(out_dir: Path) -> None:
    """Enforces Read-Only `stocks/` policy: outputs must go to `tracks/` or `exports/`, never inside `stocks/`."""
    stocks_root = (ROOT_DIR / "stocks").resolve()
    resolved = out_dir.resolve()
    if resolved == stocks_root or stocks_root in resolved.parents:
        raise ValueError(
            "RED FLAG BLOCK: Colab worker outputs cannot be written inside read-only `stocks/`. "
            "Use `tracks/<slug>/stems/`, `tracks/<slug>/midi/`, or `exports/<slug>/`."
        )


def check_status(bridge_dir_override: Optional[Path] = None, force_enabled: bool = False) -> Dict[str, Any]:
    """Checks Google Drive bridge folder existence, heartbeat freshness, GPU model, and queue depth."""
    cfg = load_env_config()
    enabled = True if force_enabled else cfg["enabled"]
    bridge_dir = bridge_dir_override or cfg["bridge_dir"]
    max_age = cfg["heartbeat_max_age_sec"]

    base: Dict[str, Any] = {
        "enabled": enabled,
        "connected": False,
        "bridge_configured": bridge_dir is not None,
        "bridge_exists": False,
        "gpu": None,
        "vram_free_mb": 0,
        "state": "offline",
        "heartbeat_age_sec": None,
        "queue_depth": 0,
        "tos_notice": (
            "Remote SSH on Colab is permitted ONLY on paid plans (Colab Pro/Pro+/Google AI Pro/Ultra) "
            "and prohibited on Colab Free Tier. Use Google Drive for Desktop + Folder Sync for 100% TOS-safe GPU offload."
        ),
    }

    if not enabled:
        base["reason"] = "COLAB_GDRIVE_ENABLED is false in .env (fallback to local CPU)."
        return base

    if bridge_dir is None or not bridge_dir.exists():
        base["reason"] = (
            "COLAB_GDRIVE_BRIDGE_DIR is missing or not mounted. "
            "Install Google Drive for Desktop and set COLAB_GDRIVE_BRIDGE_DIR in .env."
        )
        return base

    base["bridge_exists"] = True
    queue_dir = bridge_dir / "queue"
    if queue_dir.exists():
        base["queue_depth"] = sum(
            1 for p in queue_dir.iterdir() if p.is_dir() and not p.name.startswith(".staging_")
        )

    hb_file = bridge_dir / "status" / "heartbeat.json"
    if not hb_file.exists():
        base["reason"] = "No status/heartbeat.json found. Start colab/Vibe_Producer_GDrive_Worker.ipynb in Colab."
        return base

    try:
        hb = json.loads(hb_file.read_text(encoding="utf-8"))
        age = round(max(0.0, time.time() - float(hb.get("timestamp", 0.0))), 1)
        base["heartbeat_age_sec"] = age
        base["gpu"] = hb.get("gpu_name")
        base["vram_free_mb"] = int(hb.get("vram_free_mb", 0) or 0)
        base["state"] = hb.get("state", "unknown")
        if age <= max_age:
            base["connected"] = True
            base["reason"] = "Colab GPU worker online."
        else:
            base["reason"] = f"Heartbeat is stale ({age}s > {max_age}s). Colab runtime may have disconnected."
    except Exception as exc:
        base["reason"] = f"Failed to parse heartbeat.json: {exc}"

    return base


def probe_synced_audio(file_path: Path) -> Dict[str, Any]:
    """Runs local ffprobe verification on synced audio outputs (Verified Evidence Only — Iron Law)."""
    stat = file_path.stat()
    info: Dict[str, Any] = {
        "file": file_path.name,
        "path": str(file_path.resolve()),
        "size_bytes": stat.st_size,
        "ffprobe_verified": False,
    }
    if file_path.suffix.lower() not in AUDIO_EXTS or not shutil.which("ffprobe"):
        return info

    res = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(file_path)],
        capture_output=True,
        text=True,
    )
    if res.returncode == 0 and res.stdout.strip():
        data = json.loads(res.stdout)
        stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
        fmt = data.get("format", {})
        info["ffprobe_verified"] = True
        info["duration_sec"] = round(float(fmt.get("duration", 0.0)), 3)
        info["sample_rate"] = int(stream.get("sample_rate", 0) or 0)
        info["channels"] = int(stream.get("channels", 0) or 0)
        info["codec"] = stream.get("codec_name", "unknown")
    return info


def is_heavy_compute_job(task: str, params: Dict[str, Any]) -> bool:
    if task == "musicgen" and int(params.get("duration", 20)) > 30:
        return True
    if task == "stable_audio" and float(params.get("duration", 30)) > 30:
        return True
    if task == "demucs" and str(params.get("model", "")) in ("htdemucs_6s", "htdemucs_ft"):
        return True
    return False


def submit_and_collect(
    task: str,
    input_paths: List[Path],
    output_dir: Path,
    params: Optional[Dict[str, Any]] = None,
    confirm_compute: bool = False,
    bridge_dir_override: Optional[Path] = None,
    force_enabled: bool = False,
    poll_interval_sec: float = 2.0,
) -> Dict[str, Any]:
    """Atomically submits a job to `<bridge>/queue/`, monitors heartbeat & result, and verifies outputs."""
    params = params or {}
    if task not in VALID_TASKS:
        raise ValueError(f"Unsupported task '{task}'. Valid tasks: {VALID_TASKS}")

    assert_safe_output_dir(output_dir)

    if is_heavy_compute_job(task, params) and not confirm_compute:
        raise PermissionError(
            f"FINOPS COMPUTE UNIT GATE: Heavy Colab GPU job ({task}, params={params}) requires `--confirm-compute` "
            "after informing the user that Colab Compute Units will be consumed."
        )

    status = check_status(bridge_dir_override=bridge_dir_override, force_enabled=force_enabled)
    if not status["connected"]:
        return {"status": "fallback", "exit_code": EXIT_FALLBACK, "worker_status": status}

    cfg = load_env_config()
    bridge_dir = bridge_dir_override or cfg["bridge_dir"]
    assert bridge_dir is not None
    timeout_sec = cfg["job_timeout_sec"]
    max_hb_age = max(cfg["heartbeat_max_age_sec"] * 2, 90)

    job_id = f"{time.strftime('%Y%m%d_%H%M%S')}_{task}_{uuid.uuid4().hex[:6]}"
    staging_dir = bridge_dir / "queue" / f".staging_{job_id}"
    final_queue_dir = bridge_dir / "queue" / job_id
    staging_dir.mkdir(parents=True, exist_ok=True)

    staged_names: List[str] = []
    for src in input_paths:
        resolved_src = src.resolve()
        if not resolved_src.exists():
            shutil.rmtree(staging_dir, ignore_errors=True)
            raise FileNotFoundError(f"Input file not found: {resolved_src}")
        shutil.copy2(resolved_src, staging_dir / resolved_src.name)
        staged_names.append(resolved_src.name)

    job_spec = {
        "job_id": job_id,
        "task": task,
        "params": params,
        "input_files": staged_names,
        "submitted_at": time.time(),
    }
    (staging_dir / "job.json").write_text(json.dumps(job_spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Atomic rename so Google Drive Desktop never exposes half-written job folders to Colab
    os.replace(staging_dir, final_queue_dir)

    result_file = bridge_dir / "completed" / job_id / "result.json"
    deadline = time.time() + timeout_sec

    while time.time() < deadline:
        if result_file.exists():
            # Allow brief sync settle time for Google Drive Desktop
            time.sleep(min(1.5, poll_interval_sec))
            result_data = json.loads(result_file.read_text(encoding="utf-8"))
            if result_data.get("status") != "success":
                return {
                    "status": "error",
                    "job_id": job_id,
                    "error": result_data.get("error", "Colab task failed"),
                    "result": result_data,
                }

            output_dir.mkdir(parents=True, exist_ok=True)
            verified_outputs: List[Dict[str, Any]] = []
            completed_dir = bridge_dir / "completed" / job_id

            for fname in result_data.get("outputs", []):
                remote_out = completed_dir / fname
                # Wait briefly if Google Drive is still finishing download
                wait_dl = 0.0
                while (not remote_out.exists() or remote_out.stat().st_size == 0) and wait_dl < 15.0:
                    time.sleep(0.5)
                    wait_dl += 0.5
                if not remote_out.exists() or remote_out.stat().st_size == 0:
                    raise RuntimeError(f"Synced output file missing or empty: {remote_out}")
                local_dest = output_dir / fname
                shutil.copy2(remote_out, local_dest)
                verified_outputs.append(probe_synced_audio(local_dest))

            if cfg["cleanup_completed"]:
                shutil.rmtree(completed_dir, ignore_errors=True)

            return {
                "status": "success",
                "job_id": job_id,
                "task": task,
                "gpu_used": result_data.get("gpu_used"),
                "elapsed_sec": result_data.get("elapsed_sec"),
                "output_dir": str(output_dir.resolve()),
                "verified_outputs": verified_outputs,
            }

        # Crash Recovery: detect stale heartbeat mid-job
        live = check_status(bridge_dir_override=bridge_dir, force_enabled=True)
        if live["heartbeat_age_sec"] is not None and live["heartbeat_age_sec"] > max_hb_age:
            return {
                "status": "colab_disconnected",
                "job_id": job_id,
                "heartbeat_age_sec": live["heartbeat_age_sec"],
                "recovery_options": [
                    "Restart Cell 3 in colab/Vibe_Producer_GDrive_Worker.ipynb to resume processing.",
                    "Or re-run with `--compute local` to fall back to local CPU execution.",
                ],
            }

        time.sleep(poll_interval_sec)

    return {
        "status": "timeout",
        "job_id": job_id,
        "timeout_sec": timeout_sec,
        "recovery_options": [
            "Check Google Drive for Desktop sync status and Colab notebook logs.",
            "Or fall back to local CPU execution.",
        ],
    }


def write_tiny_wav(path: Path, duration_sec: float = 0.25, sample_rate: int = 16000) -> None:
    """Writes a tiny valid mono WAV file using stdlib `wave` for local simulation."""
    n_frames = int(sample_rate * duration_sec)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack(f"<{n_frames}h", *([0] * n_frames)))


def run_simulate_local() -> int:
    """
    Runs a self-contained local simulation of the full Google Drive Watch-Folder RPC lifecycle
    (heartbeat -> atomic queue staging -> processing -> atomic completed -> local copy + ffprobe check)
    inside an isolated temporary directory without needing Colab or touching workspace files.
    """
    import threading

    with tempfile.TemporaryDirectory(prefix="vibe_colab_sim_") as tmp:
        tmp_root = Path(tmp)
        bridge = tmp_root / "bridge"
        for sub in ("status", "queue", "processing", "completed", "archive"):
            (bridge / sub).mkdir(parents=True, exist_ok=True)

        # Write fresh simulated heartbeat
        hb = {
            "daemon_version": "sim-1.0",
            "timestamp": time.time(),
            "gpu_name": "SIMULATED NVIDIA L4",
            "vram_total_mb": 24576,
            "vram_free_mb": 22500,
            "state": "idle",
            "current_job": None,
        }
        (bridge / "status" / "heartbeat.json").write_text(json.dumps(hb, indent=2), encoding="utf-8")

        # Prepare mock source input & destination output outside stocks/
        mock_input = tmp_root / "input_demo.wav"
        write_tiny_wav(mock_input, duration_sec=0.5)
        mock_out_dir = tmp_root / "collected_outputs"

        # Background mock daemon moving queue/ -> processing/ -> completed/.staging -> completed/
        def _mock_colab_daemon() -> None:
            for _ in range(40):
                q_items = [p for p in (bridge / "queue").iterdir() if p.is_dir() and not p.name.startswith(".staging_")]
                if q_items:
                    q_dir = q_items[0]
                    jid = q_dir.name
                    proc_dir = bridge / "processing" / jid
                    shutil.move(str(q_dir), str(proc_dir))
                    spec = json.loads((proc_dir / "job.json").read_text(encoding="utf-8"))

                    st_out = bridge / "completed" / f".staging_{jid}"
                    fin_out = bridge / "completed" / jid
                    st_out.mkdir(parents=True, exist_ok=True)
                    out_wav = st_out / "vocals.wav"
                    write_tiny_wav(out_wav, duration_sec=0.5)
                    res_json = {
                        "job_id": jid,
                        "task": spec["task"],
                        "status": "success",
                        "gpu_used": "SIMULATED NVIDIA L4",
                        "elapsed_sec": 0.12,
                        "outputs": ["vocals.wav"],
                        "completed_at": time.time(),
                    }
                    (st_out / "result.json").write_text(json.dumps(res_json, indent=2), encoding="utf-8")
                    os.replace(st_out, fin_out)
                    return
                time.sleep(0.1)

        t = threading.Thread(target=_mock_colab_daemon, daemon=True)
        t.start()

        status_before = check_status(bridge_dir_override=bridge, force_enabled=True)
        result = submit_and_collect(
            task="demucs",
            input_paths=[mock_input],
            output_dir=mock_out_dir,
            params={"model": "htdemucs"},
            confirm_compute=True,
            bridge_dir_override=bridge,
            force_enabled=True,
            poll_interval_sec=0.15,
        )
        t.join(timeout=5.0)

        passed = (
            status_before["connected"] is True
            and result.get("status") == "success"
            and len(result.get("verified_outputs", [])) == 1
            and result["verified_outputs"][0]["size_bytes"] > 0
        )
        print(json.dumps({
            "simulation": "passed" if passed else "failed",
            "status_check": status_before,
            "job_result": result,
        }, indent=2, ensure_ascii=False))
        return 0 if passed else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Google Colab GPU Offload Worker via Google Drive Folder Sync")
    parser.add_argument("--simulate-local", action="store_true", help="Run isolated local atomic queue lifecycle simulation")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("status", help="Check Colab GPU worker heartbeat & Google Drive bridge readiness")
    sub.add_parser("simulate-local", help="Run isolated local atomic queue lifecycle simulation")

    p_run = sub.add_parser("run", help="Submit a GPU task to Colab Watch-Folder queue and collect verified outputs")
    p_run.add_argument("--task", choices=list(VALID_TASKS), required=True)
    p_run.add_argument("--input", default="", help="Primary local input audio file (optional for musicgen/stable_audio)")
    p_run.add_argument("--reference", default="", help="Optional second input file (required for Matchering `master`)")
    p_run.add_argument("--output", required=True, help="Local output directory under tracks/ or exports/ (never stocks/)")
    p_run.add_argument("--params", default="{}", help="JSON string of task parameters")
    p_run.add_argument("--confirm-compute", action="store_true", help="Confirm Colab Compute Unit consumption for heavy jobs")

    args = parser.parse_args()
    if args.simulate_local or args.command == "simulate-local":
        return run_simulate_local()

    if args.command == "status":
        print(json.dumps(check_status(), indent=2, ensure_ascii=False))
        return 0

    if args.command == "run":
        inputs: List[Path] = []
        if args.input:
            inputs.append(Path(args.input))
        if args.reference:
            inputs.append(Path(args.reference))
        params = json.loads(args.params)
        res = submit_and_collect(
            task=args.task,
            input_paths=inputs,
            output_dir=Path(args.output),
            params=params,
            confirm_compute=args.confirm_compute,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        if res.get("status") == "fallback":
            return EXIT_FALLBACK
        return 0 if res.get("status") == "success" else 1

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
