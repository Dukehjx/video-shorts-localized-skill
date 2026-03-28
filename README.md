# video-shorts-localized

Create short clips from a YouTube URL or local long-form video with subtitles in one or more requested languages.

This repo packages a Codex skill that:

- downloads or ingests a source video
- parses subtitles into machine-readable transcript windows
- selects strong short-form moments
- localizes subtitles and packaging copy into requested languages
- exports hard-subbed short clips

The workflow is designed for interviews, talks, podcasts, explainers, streams, and similar long-form content.

## Why This Version Is Hardened

This version includes fixes for the most common failure modes encountered during real usage:

- subtitle downloads no longer fail the whole workflow just because one requested subtitle locale returns a `429` or another transient error
- non-ASCII subtitle and metadata writes are explicitly routed through a UTF-8-safe payload writer instead of fragile shell redirection
- hard-sub rendering now prefers CJK-capable fonts across Windows, macOS, and Linux
- a smoke test validates the exact UTF-8 write and subtitle burn path before publishing or first use on a new machine

## Repository Layout

```text
video-shorts-localized-github/
  README.md
  LICENSE
  .gitignore
  video-shorts-localized/
    SKILL.md
    agents/
    references/
    scripts/
```

The actual Codex skill lives in [`video-shorts-localized`](./video-shorts-localized).

## Prerequisites

- Python 3.10+
- `ffmpeg`
- `yt-dlp`
- Codex with skill discovery enabled

Optional but recommended:

- browser cookies available to `yt-dlp` when a video requires them
- a CJK-capable system font such as Microsoft YaHei, PingFang SC, or Noto Sans CJK

## Install

Copy the `video-shorts-localized` folder into your Codex skills directory.

Windows PowerShell:

```powershell
Copy-Item -LiteralPath .\video-shorts-localized -Destination "$HOME\\.codex\\skills\\video-shorts-localized" -Recurse
```

macOS / Linux:

```bash
cp -R ./video-shorts-localized "${CODEX_HOME:-$HOME/.codex}/skills/video-shorts-localized"
```

## Validate Before First Use

Run the built-in smoke test once on a new machine:

```powershell
python .\video-shorts-localized\scripts\smoke_test.py
```

This checks:

- `ffmpeg` is available
- UTF-8 subtitle content survives the file-writing path
- Chinese subtitle rendering works in the hard-sub export path

You can also run the Codex skill validator:

```powershell
python "$HOME\\.codex\\skills\\.system\\skill-creator\\scripts\\quick_validate.py" .\video-shorts-localized
```

## Example Prompts

Use these directly in Codex after installing the skill:

```text
Use $video-shorts-localized to turn https://www.youtube.com/watch?v=VIDEO_ID into 5 Chinese shorts.
```

```text
Use $video-shorts-localized to turn this podcast episode into 6 shorts in Spanish and English.
```

```text
Use $video-shorts-localized on /path/to/local-video.mp4 and make 4 Japanese-subbed shorts.
```

## Output Shape

Typical workspace output:

```text
work/<video-slug>/
  source/
  analysis/
  clips/
```

Per clip, the skill aims to produce:

- `clip.mp4`
- `clip.<source-lang>.srt`
- `clip.<target-lang>.srt`
- `clip.hardsub.<target-lang>.mp4`
- `metadata.<target-lang>.txt`

## Notes

- If a terminal shows `???` for Chinese text, do not assume the files are corrupted. Verify the bytes on disk before rewriting anything.
- The skill instructions intentionally require non-ASCII localized assets to be written through `write_localized_assets.py`.
- The downloader tries subtitle languages one by one so one bad subtitle locale does not waste a successful video download.

## Publishing

To publish this repo on GitHub:

1. Initialize a git repository in this folder.
2. Commit the files.
3. Push to a new GitHub repository.
4. Tell users to copy the inner `video-shorts-localized` directory into their Codex skills folder.

## License

MIT. See [LICENSE](./LICENSE).
