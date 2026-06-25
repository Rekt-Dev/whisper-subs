# whisper-subs

Generate subtitles for **any** video — even ones that have zero subtitles anywhere in the world — by transcribing the audio locally with [faster-whisper](https://github.com/SYSTRAN/faster-whisper). No internet needed after the first model download. Works on a single file, a folder, or an `.m3u` playlist.

Great for lecture videos, foreign films, hard-to-understand accents, or anything you want to watch at 2x speed and still follow.

## Features

- 🎧 Transcribes straight from the audio — no online subtitle lookup, so it works on content that has no subs anywhere
- 🌍 Auto-detects language (or force one with `--lang`)
- 📃 Outputs a standard `.srt` next to each video — VLC and every other player pick it up automatically
- 📂 Single file **or** whole `.m3u` / `.m3u8` playlist (handles `file:///` URLs)
- 🔁 Resumable — skips files that already have an `.srt`, and `--start N` jumps into a playlist
- ⚡ GPU auto-detected; falls back to CPU

## Install

Requires [Python 3.9+](https://www.python.org/downloads/) and [FFmpeg](https://ffmpeg.org/) on your PATH.

```bash
pip install faster-whisper
```

## Usage

Single video:

```bash
python whisper_subs.py /path/to/movie.mkv
```

Whole playlist:

```bash
python whisper_subs.py /path/to/playlist.m3u
```

It walks every local file in the playlist, writes a `.srt` beside each one, then you just open the playlist in VLC and the subs are there.

### Options

| Flag | Default | What it does |
|------|---------|--------------|
| `--lang` | auto | Force a language code, e.g. `--lang en` |
| `--model` | `base` | Whisper model size (see below) |
| `--no-vlc` | off | Don't auto-open VLC after a single file |
| `--start N` | `1` | Skip to file number N in a playlist (1-based) |

### Models — speed vs accuracy

| Model | Speed | Accuracy |
|-------|-------|----------|
| `tiny` | instant | meh |
| `base` | fast | decent |
| `small` | medium | good |
| `large-v3` | slow | 🔥 best |

```bash
# better accuracy, forced English
python whisper_subs.py movie.mkv --lang en --model large-v3
```

The first run downloads the chosen model (~150 MB for `base`). After that it's fully offline.

## Subtitle look in VLC

Subs too big / take up too much space? In VLC: **Tools → Preferences → Show All → Video → Subtitles / OSD → Text renderer** — set Font size (e.g. 40), and use **Force subtitle position** (negative value like `-60`) to drop them into unused space at the bottom.

## License

MIT — see [LICENSE](LICENSE).
