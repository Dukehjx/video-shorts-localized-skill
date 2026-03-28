#!/usr/bin/env python3
import json
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from scripts._ffmpeg import ffmpeg_exe
except ModuleNotFoundError:
    from _ffmpeg import ffmpeg_exe


def zh(text: str) -> str:
    return text.encode("ascii").decode("unicode_escape")


def run(command: list[str]) -> None:
    subprocess.run(command, check=True)


def main() -> int:
    script_dir = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="video-shorts-localized-smoke-") as tmp:
        temp_dir = Path(tmp)
        clip = temp_dir / "sample.mp4"
        output = temp_dir / "sample.hardsub.zh.mp4"
        payload = temp_dir / "payload.json"

        run(
            [
                ffmpeg_exe(),
                "-y",
                "-f",
                "lavfi",
                "-i",
                "color=c=black:s=1280x720:d=3",
                "-f",
                "lavfi",
                "-i",
                "anullsrc=r=44100:cl=stereo",
                "-shortest",
                "-c:v",
                "libx264",
                "-c:a",
                "aac",
                str(clip),
            ]
        )

        payload.write_text(
            json.dumps(
                {
                    "files": [
                        {
                            "path": "sample.zh.srt",
                            "content": (
                                "1\n00:00:00,000 --> 00:00:02,500\n"
                                + zh(
                                    "\\u5982\\u679c\\u8fd9\\u91cc\\u80fd\\u6b63\\u5e38\\u663e\\u793a\\u4e2d\\u6587\\uff0c"
                                    "\\u8bf4\\u660e UTF-8 \\u5199\\u5165\\u548c\\u5b57\\u5e55\\u6e32\\u67d3\\u90fd\\u6ca1\\u95ee\\u9898\\u3002"
                                )
                                + "\n"
                            ),
                        }
                    ]
                },
                ensure_ascii=True,
                indent=2,
            ),
            encoding="utf-8",
        )

        run(
            [
                sys.executable,
                str(script_dir / "write_localized_assets.py"),
                "--base-dir",
                str(temp_dir),
                str(payload),
            ]
        )

        run(
            [
                sys.executable,
                str(script_dir / "burn_subtitles.py"),
                str(clip),
                str(temp_dir / "sample.zh.srt"),
                str(output),
            ]
        )

        subtitle_bytes = (temp_dir / "sample.zh.srt").read_bytes()
        if b"?" * 3 in subtitle_bytes:
            raise RuntimeError("Subtitle file contains '?' placeholders instead of UTF-8 text")
        if output.stat().st_size <= 0:
            raise RuntimeError("Hard-sub export was empty")

    print("Smoke test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
