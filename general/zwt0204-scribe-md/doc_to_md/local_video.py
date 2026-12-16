#!/usr/bin/env python3
"""Prepare local-video frame tasks for current-agent analysis, offline."""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any


class LocalVideoError(RuntimeError):
    pass


def _ffmpeg() -> str:
    configured = os.environ.get("FFMPEG_BIN", "").strip()
    if configured and Path(configured).is_file():
        return configured
    system_binary = shutil.which("ffmpeg")
    if system_binary:
        return system_binary
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError) as exc:
        raise LocalVideoError("ffmpeg is required; install it or set FFMPEG_BIN") from exc


def _run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, text=True, check=False)


def _run_bytes(command: list[str]) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(command, capture_output=True, check=False)


def _probe(path: Path, ffmpeg: str) -> dict[str, Any]:
    result = _run([ffmpeg, "-hide_banner", "-i", str(path)])
    details = result.stderr
    duration_match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", details)
    duration = 0.0
    if duration_match:
        hours, minutes, seconds = duration_match.groups()
        duration = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    resolution_match = re.search(r"\b(\d{2,5})x(\d{2,5})\b", details)
    width, height = (int(value) for value in resolution_match.groups()) if resolution_match else (0, 0)
    if duration <= 0 or not resolution_match:
        raise LocalVideoError("cannot probe video metadata: " + details[-400:].strip())
    return {"duration_seconds": round(duration, 3), "width": width, "height": height, "has_audio": "Audio:" in details}


def _timestamps(duration: float, maximum: int) -> list[float]:
    count = min(maximum, max(1, math.ceil(duration)))
    if count == 1:
        return [0.0]
    last_timestamp = max(0.0, duration - min(0.25, duration * 0.1))
    return [round(index * last_timestamp / (count - 1), 3) for index in range(count)]


def _extract_frames(source: Path, frame_dir: Path, timestamps: list[float], ffmpeg: str) -> list[dict[str, Any]]:
    frame_dir.mkdir(parents=True, exist_ok=True)
    frames = []
    for index, timestamp in enumerate(timestamps, start=1):
        target = frame_dir / ("frame_" + str(index).zfill(4) + ".jpg")
        result = _run([ffmpeg, "-y", "-ss", str(timestamp), "-i", str(source), "-frames:v", "1", "-q:v", "2", str(target)])
        if result.returncode != 0 or not target.is_file() or target.stat().st_size == 0:
            raise LocalVideoError("frame extraction failed at " + str(timestamp) + "s: " + result.stderr[-300:].strip())
        frames.append({"path": str(target.resolve()), "timestamp_seconds": timestamp})
    return frames


def _transcribe(source: Path, ffmpeg: str, model_name: str) -> dict[str, Any]:
    """Decode audio with the resolved ffmpeg binary and transcribe it locally."""
    try:
        import numpy as np
        import whisper
    except ImportError as exc:
        raise LocalVideoError("local transcription requires openai-whisper and numpy") from exc
    decoded = _run_bytes([
        ffmpeg, "-nostdin", "-i", str(source), "-f", "s16le", "-ac", "1",
        "-acodec", "pcm_s16le", "-ar", "16000", "-",
    ])
    if decoded.returncode != 0 or not decoded.stdout:
        raise LocalVideoError("audio extraction failed: " + decoded.stderr.decode("utf-8", "replace")[-300:].strip())
    audio = np.frombuffer(decoded.stdout, np.int16).astype(np.float32) / 32768.0
    model = whisper.load_model(model_name)
    result = model.transcribe(audio, fp16=False)
    segments = [
        {"start": round(float(segment.get("start", 0)), 3), "end": round(float(segment.get("end", 0)), 3), "text": str(segment.get("text", "")).strip()}
        for segment in result.get("segments", [])
        if str(segment.get("text", "")).strip()
    ]
    return {"model": model_name, "language": result.get("language", ""), "text": str(result.get("text", "")).strip(), "segments": segments}


def prepare_tasks(videos: list[dict], output_dir: Path, maximum_frames: int = 8, transcribe: bool = False, whisper_model: str = "base") -> dict[str, Any]:
    if maximum_frames < 1:
        raise LocalVideoError("maximum_frames must be at least 1")
    ffmpeg = _ffmpeg()
    tasks = []
    for ordinal, video in enumerate(videos, start=1):
        local_path = video.get("local_path")
        if not local_path or not Path(local_path).is_file():
            continue
        source = Path(local_path)
        analysis_id = "video-" + str(ordinal).zfill(4)
        info = _probe(source, ffmpeg)
        frames = _extract_frames(source, output_dir / "video_frames" / analysis_id, _timestamps(info["duration_seconds"], maximum_frames), ffmpeg)
        marker = "<!-- doc-to-md:video-analysis id=" + analysis_id + " -->"
        task = {
            "id": analysis_id,
            "local_path": str(source.resolve()),
            "media_url": video.get("upload_url") or "",
            "source": video.get("source") or str(source),
            "duration_seconds": info["duration_seconds"],
            "resolution": {"width": info["width"], "height": info["height"]},
            "has_audio": info["has_audio"],
            "frames": frames,
            "marker": marker,
        }
        if transcribe and info["has_audio"]:
            try:
                task["transcript"] = _transcribe(source, ffmpeg, whisper_model)
            except LocalVideoError as exc:
                task["transcription_error"] = str(exc)
        video["analysis_id"] = analysis_id
        video["analysis_task"] = task
        tasks.append(task)
    return {"schema": "doc-to-md.video-analysis.v1", "videos": tasks}


def main() -> int:
    parser = argparse.ArgumentParser(description="extract local video frames and optional Whisper transcript for current-agent analysis")
    parser.add_argument("video")
    parser.add_argument("--out", required=True)
    parser.add_argument("--max-frames", type=int, default=8)
    parser.add_argument("--transcribe", action="store_true", help="transcribe local audio with openai-whisper")
    parser.add_argument("--whisper-model", default=os.environ.get("WHISPER_MODEL", "base"))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    source = Path(args.video)
    if not source.is_file():
        print(json.dumps({"error": "video file not found: " + str(source)}, ensure_ascii=False))
        return 1
    try:
        tasks = prepare_tasks([{"local_path": str(source), "source": str(source)}], Path(args.out), args.max_frames, args.transcribe, args.whisper_model)
    except LocalVideoError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 1
    task_path = Path(args.out) / "video_analysis_tasks.json"
    task_path.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")
    result = {"tasks": str(task_path), "videos": len(tasks["videos"]), "frames": sum(len(task["frames"]) for task in tasks["videos"])}
    print(json.dumps(result, ensure_ascii=False) if args.json else result["tasks"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
