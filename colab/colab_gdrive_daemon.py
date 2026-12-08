#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vibe Music Producer — Google Colab GPU Watch-Folder Daemon
Runs inside Google Colab with Google Drive mounted (100% TOS-Safe File-Based RPC).

Supported GPU Tasks:
- `demucs`       : Studio-grade 4/6-stem separation (`htdemucs`, `htdemucs_6s`, `htdemucs_ft`)
- `musicgen`     : Meta MusicGen (`facebook/musicgen-small|medium|large`) via Hugging Face transformers
- `stable_audio` : Stability AI Stable Audio Open 1.0 (`stabilityai/stable-audio-open-1.0`) via diffusers
- `midi`         : Spotify Basic Pitch Audio-to-MIDI transcription (`.mid`)
- `master`       : Reference-based AI Mastering via `matchering` (16-bit & 24-bit WAV)

Architecture:
- Background thread writes `<bridge>/status/heartbeat.json` atomically every 15s.
- Main loop polls `<bridge>/queue/` (ignoring `.staging_*`), moves jobs to `processing/`,
  stages outputs into `completed/.staging_<job_id>/`, writes `result.json`, and atomically
  renames to `completed/<job_id>/`.
"""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time
import traceback
from typing import Any, Dict, List, Optional, Tuple

DAEMON_VERSION = "1.0.0"


def query_gpu_info() -> Tuple[str, int, int]:
    """Queries NVIDIA GPU name, total VRAM (MB), and free VRAM (MB) via nvidia-smi."""
    if not shutil.which("nvidia-smi"):
        return "CPU (No CUDA GPU detected)", 0, 0
    try:
        res = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.free",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=True,
        )
        first = res.stdout.strip().splitlines()[0]
        parts = [p.strip() for p in first.split(",")]
        return parts[0], int(float(parts[1])), int(float(parts[2]))
    except Exception:
        return "CUDA GPU (nvidia-smi parse fallback)", 0, 0


def atomic_write_json(target: Path, payload: Dict[str, Any]) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target.with_name(f".{target.name}.tmp")
    tmp_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_path, target)


class HeartbeatReporter:
    """Updates `<bridge>/status/heartbeat.json` every `interval_sec` seconds."""

    def __init__(self, bridge_dir: Path, interval_sec: int = 15):
        self.status_file = bridge_dir / "status" / "heartbeat.json"
        self.interval_sec = interval_sec
        self.state = "idle"
        self.current_job: Optional[str] = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, daemon=True)

    def start(self) -> None:
        self.pulse()
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def set_state(self, state: str, current_job: Optional[str] = None) -> None:
        self.state = state
        self.current_job = current_job
        self.pulse()

    def pulse(self) -> None:
        gpu_name, vram_total, vram_free = query_gpu_info()
        payload = {
            "daemon_version": DAEMON_VERSION,
            "timestamp": time.time(),
            "iso_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "gpu_name": gpu_name,
            "vram_total_mb": vram_total,
            "vram_free_mb": vram_free,
            "state": self.state,
            "current_job": self.current_job,
        }
        try:
            atomic_write_json(self.status_file, payload)
        except Exception as exc:
            print(f"[Heartbeat Warning] {exc}", file=sys.stderr, flush=True)

    def _loop(self) -> None:
        while not self._stop.wait(self.interval_sec):
            self.pulse()


def run_task_demucs(job_dir: Path, out_dir: Path, params: Dict[str, Any], input_files: List[str]) -> List[str]:
    if not input_files:
        raise ValueError("Demucs task requires at least one input audio file.")
    src_audio = job_dir / input_files[0]
    model = str(params.get("model", "htdemucs_6s"))
    two_stems = str(params.get("two_stems", "")).strip()

    tmp_demucs = job_dir / "_demucs_out"
    cmd = [sys.executable, "-m", "demucs", "-n", model, "-o", str(tmp_demucs), str(src_audio)]
    if two_stems:
        cmd.extend(["--two-stems", two_stems])

    subprocess.run(cmd, check=True)
    produced = tmp_demucs / model / src_audio.stem
    outputs: List[str] = []
    for wav in sorted(produced.glob("*.wav")):
        dest = out_dir / wav.name
        shutil.copy2(wav, dest)
        outputs.append(dest.name)
    if not outputs:
        raise RuntimeError(f"Demucs finished but produced no WAV stems in {produced}")
    return outputs


def run_task_musicgen(job_dir: Path, out_dir: Path, params: Dict[str, Any], _input_files: List[str]) -> List[str]:
    import scipy.io.wavfile as wavfile  # type: ignore
    import torch  # type: ignore
    from transformers import AutoProcessor, MusicgenForConditionalGeneration  # type: ignore

    prompt = str(params.get("prompt", "")).strip()
    if not prompt:
        raise ValueError("MusicGen task requires a non-empty `prompt`.")
    model_id = str(params.get("model", "facebook/musicgen-large"))
    duration = int(params.get("duration", 20))
    out_name = str(params.get("output_filename", "musicgen_output.wav"))

    device = "cuda" if torch.cuda.is_available() else "cpu"
    processor = AutoProcessor.from_pretrained(model_id)
    model = MusicgenForConditionalGeneration.from_pretrained(model_id).to(device)
    inputs = processor(text=[prompt], padding=True, return_tensors="pt").to(device)
    max_new_tokens = max(50, int(duration * 50))
    audio_values = model.generate(**inputs, max_new_tokens=max_new_tokens)

    sr = int(model.config.audio_encoder.sampling_rate)
    dest = out_dir / out_name
    wavfile.write(str(dest), rate=sr, data=audio_values[0, 0].cpu().numpy())
    return [dest.name]


def run_task_stable_audio(job_dir: Path, out_dir: Path, params: Dict[str, Any], _input_files: List[str]) -> List[str]:
    import soundfile as sf  # type: ignore
    import torch  # type: ignore
    from diffusers import StableAudioPipeline  # type: ignore

    prompt = str(params.get("prompt", "")).strip()
    if not prompt:
        raise ValueError("Stable Audio task requires a non-empty `prompt`.")
    neg_prompt = str(params.get("negative_prompt", "low quality, distorted, muddy"))
    duration = float(params.get("duration", 30.0))
    steps = int(params.get("steps", 100))
    out_name = str(params.get("output_filename", "stable_audio_output.wav"))

    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if device == "cuda" else torch.float32
    pipe = StableAudioPipeline.from_pretrained("stabilityai/stable-audio-open-1.0", torch_dtype=dtype).to(device)
    audio = pipe(
        prompt,
        negative_prompt=neg_prompt,
        num_inference_steps=steps,
        audio_end_in_s=min(47.0, max(5.0, duration)),
        num_waveforms_per_prompt=1,
    ).audios[0]

    dest = out_dir / out_name
    sf.write(str(dest), audio.T.float().cpu().numpy(), pipe.vae.sampling_rate)
    return [dest.name]


def run_task_midi(job_dir: Path, out_dir: Path, _params: Dict[str, Any], input_files: List[str]) -> List[str]:
    from basic_pitch.inference import predict_and_save  # type: ignore
    from basic_pitch import ICASSP_2022_MODEL_PATH  # type: ignore

    if not input_files:
        raise ValueError("MIDI transcription task requires at least one input audio file.")

    audio_paths = [str(job_dir / f) for f in input_files]
    predict_and_save(
        audio_path_list=audio_paths,
        output_directory=str(out_dir),
        save_midi=True,
        sonify_midi=False,
        save_model_outputs=False,
        save_notes=False,
        model_or_model_path=ICASSP_2022_MODEL_PATH,
    )
    outputs = [p.name for p in sorted(out_dir.glob("*.mid"))]
    if not outputs:
        raise RuntimeError("Basic Pitch finished but produced no `.mid` files.")
    return outputs


def run_task_master(job_dir: Path, out_dir: Path, params: Dict[str, Any], input_files: List[str]) -> List[str]:
    import matchering as mg  # type: ignore

    if len(input_files) < 2:
        raise ValueError("Matchering `master` task requires 2 inputs: [target_audio, reference_audio].")
    target_path = job_dir / input_files[0]
    ref_path = job_dir / input_files[1]

    out_24 = out_dir / str(params.get("output_24bit", "master_24bit.wav"))
    out_16 = out_dir / str(params.get("output_16bit", "master_16bit.wav"))

    mg.process(
        target=str(target_path),
        reference=str(ref_path),
        results=[
            mg.pcm24(str(out_24)),
            mg.pcm16(str(out_16)),
        ],
    )
    return [out_24.name, out_16.name]


TASK_HANDLERS = {
    "demucs": run_task_demucs,
    "musicgen": run_task_musicgen,
    "stable_audio": run_task_stable_audio,
    "midi": run_task_midi,
    "master": run_task_master,
}


def process_one_job(bridge_dir: Path, queue_job_dir: Path, reporter: HeartbeatReporter) -> None:
    job_id = queue_job_dir.name
    proc_dir = bridge_dir / "processing" / job_id
    proc_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(queue_job_dir), str(proc_dir))

    reporter.set_state("busy", current_job=job_id)
    start_ts = time.time()
    gpu_name, _, _ = query_gpu_info()

    staging_out = bridge_dir / "completed" / f".staging_{job_id}"
    final_out = bridge_dir / "completed" / job_id
    staging_out.mkdir(parents=True, exist_ok=True)

    try:
        job_spec = json.loads((proc_dir / "job.json").read_text(encoding="utf-8"))
        task_name = str(job_spec.get("task", "")).lower()
        params = job_spec.get("params") or {}
        input_files = job_spec.get("input_files") or []

        if task_name not in TASK_HANDLERS:
            raise ValueError(f"Unsupported task '{task_name}'. Valid tasks: {list(TASK_HANDLERS.keys())}")

        print(f"[Colab Daemon] Starting job {job_id} | task={task_name} | gpu={gpu_name}", flush=True)
        outputs = TASK_HANDLERS[task_name](proc_dir, staging_out, params, input_files)
        elapsed = round(time.time() - start_ts, 2)

        result_payload = {
            "job_id": job_id,
            "task": task_name,
            "status": "success",
            "gpu_used": gpu_name,
            "elapsed_sec": elapsed,
            "outputs": outputs,
            "completed_at": time.time(),
        }
        atomic_write_json(staging_out / "result.json", result_payload)
        os.replace(staging_out, final_out)
        print(f"[Colab Daemon] Completed job {job_id} in {elapsed}s -> {outputs}", flush=True)
    except Exception as exc:
        elapsed = round(time.time() - start_ts, 2)
        err_payload = {
            "job_id": job_id,
            "status": "error",
            "gpu_used": gpu_name,
            "elapsed_sec": elapsed,
            "outputs": [],
            "error": str(exc),
            "traceback": traceback.format_exc(limit=5),
            "completed_at": time.time(),
        }
        atomic_write_json(staging_out / "result.json", err_payload)
        if final_out.exists():
            shutil.rmtree(final_out, ignore_errors=True)
        os.replace(staging_out, final_out)
        print(f"[Colab Daemon] Failed job {job_id}: {exc}", file=sys.stderr, flush=True)
    finally:
        # Archive processed input folder to avoid cluttering processing/
        archive_dir = bridge_dir / "archive" / job_id
        archive_dir.parent.mkdir(parents=True, exist_ok=True)
        if archive_dir.exists():
            shutil.rmtree(archive_dir, ignore_errors=True)
        if proc_dir.exists():
            shutil.move(str(proc_dir), str(archive_dir))
        reporter.set_state("idle", current_job=None)


def ensure_bridge_dirs(bridge_dir: Path) -> None:
    for sub in ("status", "queue", "processing", "completed", "archive"):
        (bridge_dir / sub).mkdir(parents=True, exist_ok=True)


def run_daemon(bridge_dir: Path, poll_interval: float = 3.0, heartbeat_interval: int = 15, once: bool = False) -> int:
    ensure_bridge_dirs(bridge_dir)
    reporter = HeartbeatReporter(bridge_dir, interval_sec=heartbeat_interval)
    reporter.start()
    print(f"[Colab Daemon v{DAEMON_VERSION}] Watching: {bridge_dir / 'queue'}", flush=True)

    try:
        while True:
            queue_dir = bridge_dir / "queue"
            pending = sorted(
                [p for p in queue_dir.iterdir() if p.is_dir() and not p.name.startswith(".staging_") and (p / "job.json").exists()],
                key=lambda p: p.stat().st_mtime,
            )
            if pending:
                process_one_job(bridge_dir, pending[0], reporter)
                if once:
                    break
            else:
                if once:
                    break
                time.sleep(poll_interval)
    except KeyboardInterrupt:
        print("[Colab Daemon] Stopped by user.", flush=True)
    finally:
        reporter.stop()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Google Colab Watch-Folder GPU Daemon for Vibe Music Producer")
    parser.add_argument("--bridge-dir", required=True, help="Google Drive shared bridge directory")
    parser.add_argument("--poll-interval", type=float, default=3.0)
    parser.add_argument("--heartbeat-interval", type=int, default=15)
    parser.add_argument("--once", action="store_true", help="Process at most one queued job and exit")
    args = parser.parse_args()
    return run_daemon(
        bridge_dir=Path(args.bridge_dir).resolve(),
        poll_interval=args.poll_interval,
        heartbeat_interval=args.heartbeat_interval,
        once=args.once,
    )


if __name__ == "__main__":
    raise SystemExit(main())
