#!/usr/bin/env python3
import argparse
import shutil
import subprocess
import sys
from pathlib import Path


DEFAULT_FORMAT = (
    "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/"
    "b[height<=1080][ext=mp4]/"
    "b[height<=1080]/best"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("output_dir")
    parser.add_argument(
        "--subtitle-langs",
        default="en,zh-Hans,zh-CN,zh,zh-Hant",
        help="Comma-separated yt-dlp subtitle language preference list.",
    )
    parser.add_argument(
        "--format",
        default=DEFAULT_FORMAT,
        help="yt-dlp format selector for the source video.",
    )
    parser.add_argument(
        "--cookies-from-browser",
        default="chrome",
        help='Browser name for yt-dlp cookies fallback. Use "none" to disable.',
    )
    return parser.parse_args()


def yt_dlp_command() -> list[str]:
    return [sys.executable, "-m", "yt_dlp"]


def build_video_command(args: argparse.Namespace, output_template: str, use_cookies: bool) -> list[str]:
    command = yt_dlp_command() + [
        args.url,
        "-f",
        args.format,
        "--merge-output-format",
        "mp4",
        "--output",
        output_template,
    ]
    if use_cookies and args.cookies_from_browser.lower() != "none":
        command.extend(["--cookies-from-browser", args.cookies_from_browser])
    return command


def build_subtitle_command(
    args: argparse.Namespace, output_template: str, language: str, use_cookies: bool
) -> list[str]:
    command = yt_dlp_command() + [
        args.url,
        "--skip-download",
        "--write-auto-sub",
        "--write-sub",
        "--sub-langs",
        language,
        "--convert-subs",
        "srt",
        "--output",
        output_template,
    ]
    if use_cookies and args.cookies_from_browser.lower() != "none":
        command.extend(["--cookies-from-browser", args.cookies_from_browser])
    return command


def run_command(command: list[str]) -> int:
    return subprocess.run(command).returncode


def subtitle_candidates(output_dir: Path) -> list[Path]:
    return sorted(output_dir.glob("original*.srt"))


def split_languages(raw: str) -> list[str]:
    return [part.strip() for part in raw.split(",") if part.strip()]


def download_video(args: argparse.Namespace, output_template: str) -> int:
    attempts: list[list[str]] = []
    if args.cookies_from_browser.lower() != "none":
        attempts.append(build_video_command(args, output_template, use_cookies=True))
    attempts.append(build_video_command(args, output_template, use_cookies=False))

    last_code = 1
    for command in attempts:
        last_code = run_command(command)
        if last_code == 0:
            return 0
    return last_code


def download_subtitles(args: argparse.Namespace, output_template: str, output_dir: Path) -> int:
    languages = split_languages(args.subtitle_langs)
    if not languages:
        print("No subtitle languages specified", file=sys.stderr)
        return 1

    before = {path.resolve() for path in subtitle_candidates(output_dir)}
    attempted: list[str] = []

    for language in languages:
        attempts: list[list[str]] = []
        if args.cookies_from_browser.lower() != "none":
            attempts.append(build_subtitle_command(args, output_template, language, use_cookies=True))
        attempts.append(build_subtitle_command(args, output_template, language, use_cookies=False))

        for command in attempts:
            attempted.append(language)
            if run_command(command) != 0:
                continue
            after = {path.resolve() for path in subtitle_candidates(output_dir)}
            created = sorted(after - before)
            if created:
                print(f"Downloaded subtitles using language preference: {language}", file=sys.stderr)
                return 0

    print(
        "Unable to download subtitles for any requested language. "
        f"Tried: {', '.join(attempted)}",
        file=sys.stderr,
    )
    return 1


def main() -> int:
    args = parse_args()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_template = str((output_dir / "original.%(ext)s").resolve())

    if shutil.which(sys.executable) is None:
        print("python executable not found", file=sys.stderr)
        return 1

    video_code = download_video(args, output_template)
    if video_code != 0:
        return video_code

    subtitle_code = download_subtitles(args, output_template, output_dir)
    if subtitle_code != 0:
        return subtitle_code

    for path in sorted(output_dir.iterdir()):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
