#!/usr/bin/env python3
import argparse
import subprocess
from pathlib import Path

try:
    from scripts._ffmpeg import ffmpeg_exe
except ModuleNotFoundError:
    from _ffmpeg import ffmpeg_exe


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_video")
    parser.add_argument("start_sec", type=float)
    parser.add_argument("end_sec", type=float)
    parser.add_argument("output_video")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    src = Path(args.input_video)
    start = args.start_sec
    end = args.end_sec
    dst = Path(args.output_video)
    if not src.exists():
        raise FileNotFoundError(f"Input video not found: {src}")
    if end <= start:
        raise ValueError(f"end_sec must be greater than start_sec (got {start} to {end})")
    duration = max(0.01, end - start)

    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg_exe(),
        "-y",
        "-ss",
        str(start),
        "-i",
        str(src),
        "-t",
        str(duration),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "18",
        "-c:a",
        "aac",
        "-movflags",
        "+faststart",
        str(dst),
    ]
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    raise SystemExit(main())
