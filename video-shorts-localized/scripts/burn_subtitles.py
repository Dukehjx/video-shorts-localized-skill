#!/usr/bin/env python3
import argparse
import os
import platform
import subprocess
from pathlib import Path

try:
    from scripts._ffmpeg import ffmpeg_exe
except ModuleNotFoundError:
    from _ffmpeg import ffmpeg_exe


def escape_filter_path(path: Path) -> str:
    raw = str(path.resolve())
    return raw.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def escape_filter_value(value: str) -> str:
    return value.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def preferred_fonts() -> list[tuple[str, Path | None]]:
    system = platform.system()
    if system == "Windows":
        fonts_dir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        return [
            ("Microsoft YaHei UI", fonts_dir / "msyh.ttc"),
            ("Microsoft YaHei", fonts_dir / "msyh.ttc"),
            ("SimHei", fonts_dir / "simhei.ttf"),
            ("Arial", fonts_dir / "arial.ttf"),
        ]
    if system == "Darwin":
        return [
            ("PingFang SC", Path("/System/Library/Fonts/PingFang.ttc")),
            ("Hiragino Sans GB", Path("/System/Library/Fonts/Hiragino Sans GB.ttc")),
            ("Arial Unicode MS", Path("/Library/Fonts/Arial Unicode.ttf")),
        ]
    return [
        ("Noto Sans CJK SC", Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")),
        ("Noto Sans CJK SC", Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc")),
        ("WenQuanYi Zen Hei", Path("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc")),
        ("DejaVu Sans", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")),
    ]


def resolve_font(fontfile: str, font_name: str) -> tuple[str, str]:
    if fontfile:
        chosen = Path(fontfile)
        if not chosen.exists():
            raise FileNotFoundError(f"Font file not found: {chosen}")
        return (font_name or chosen.stem, str(chosen))

    if font_name:
        for candidate_name, candidate_file in preferred_fonts():
            if candidate_name.lower() != font_name.lower():
                continue
            if candidate_file is None or candidate_file.exists():
                return (candidate_name, str(candidate_file) if candidate_file else "")
        return (font_name, "")

    for candidate_name, candidate_file in preferred_fonts():
        if candidate_file is None or candidate_file.exists():
            return (candidate_name, str(candidate_file) if candidate_file else "")
    return ("Arial", "")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_video")
    parser.add_argument("input_srt")
    parser.add_argument("output_video")
    parser.add_argument("--title", default="")
    parser.add_argument("--fontfile", default="")
    parser.add_argument("--font-name", default="")
    args = parser.parse_args()

    src = Path(args.input_video)
    srt = Path(args.input_srt)
    dst = Path(args.output_video)
    if not src.exists():
        raise FileNotFoundError(f"Input video not found: {src}")
    if not srt.exists():
        raise FileNotFoundError(f"Input subtitle file not found: {srt}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subtitle_font_name, title_font_file = resolve_font(args.fontfile, args.font_name)

    subtitle_style = ",".join(
        [
            f"FontName={subtitle_font_name}",
            "FontSize=18",
            "Outline=2",
            "Shadow=0",
            "MarginV=28",
        ]
    )
    vf_parts = [
        f"subtitles='{escape_filter_path(srt)}':force_style='{escape_filter_value(subtitle_style)}'"
    ]
    if args.title:
        safe_title = escape_filter_value(args.title)
        drawtext = "".join(
            [
                "drawtext=",
                f"fontfile='{escape_filter_path(Path(title_font_file))}':" if title_font_file else "",
                f"text='{safe_title}':",
                "fontcolor=white:fontsize=48:borderw=3:bordercolor=black:",
                "x=(w-text_w)/2:y=(h-text_h)/2:enable='between(t,0,1)'",
            ]
        )
        vf_parts.append(drawtext)

    cmd = [
        ffmpeg_exe(),
        "-y",
        "-i",
        str(src),
        "-vf",
        ",".join(vf_parts),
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
