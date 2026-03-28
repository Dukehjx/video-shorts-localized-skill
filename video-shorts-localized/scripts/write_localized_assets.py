#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("payload_json", help="JSON file containing files to write.")
    parser.add_argument(
        "--base-dir",
        default="",
        help="Optional base directory for relative file paths in the payload.",
    )
    return parser.parse_args()


def resolve_path(raw_path: str, base_dir: Path | None) -> Path:
    path = Path(raw_path)
    if path.is_absolute() or base_dir is None:
        return path
    return base_dir / path


def main() -> int:
    args = parse_args()
    payload_path = Path(args.payload_json)
    base_dir = Path(args.base_dir).resolve() if args.base_dir else None

    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    files = payload.get("files", [])
    if not isinstance(files, list):
        print('Payload must contain a "files" list.', file=sys.stderr)
        return 1

    for item in files:
        if not isinstance(item, dict):
            print("Each file item must be an object.", file=sys.stderr)
            return 1
        if "path" not in item or "content" not in item:
            print('Each file item requires "path" and "content".', file=sys.stderr)
            return 1
        destination = resolve_path(item["path"], base_dir)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(item["content"], encoding="utf-8")
        print(destination)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
