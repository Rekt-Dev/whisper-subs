#!/usr/bin/env python3
import sys, os, subprocess, argparse
from datetime import timedelta
from urllib.parse import unquote, urlparse

def ts(seconds):
    t = str(timedelta(seconds=seconds))
    if '.' not in t: t += '.000000'
    hms, ms = t.split('.')
    if len(hms.split(':')) == 2: hms = '0:' + hms
    h, m, s = hms.split(':')
    return f"{int(h):02}:{int(m):02}:{int(s):02},{int(ms[:3]):03}"

def parse_m3u(m3u_path):
    files = []
    base_dir = os.path.dirname(os.path.abspath(m3u_path))
    with open(m3u_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            # Handle file:/// URLs
            if line.startswith('file:///'):
                path = unquote(urlparse(line).path)
                # Windows: /F:/path -> F:/path
                if path.startswith('/') and len(path) > 2 and path[2] == ':':
                    path = path[1:]
                if os.path.exists(path):
                    files.append(path)
                else:
                    print(f"[!] Not found: {path}")
            elif line.startswith(('http://', 'https://', 'rtsp://')):
                print(f"[~] Skipping stream: {line}")
            else:
                # Relative or absolute local path
                if not os.path.isabs(line):
                    line = os.path.join(base_dir, line)
                if os.path.exists(line):
                    files.append(line)
                else:
                    print(f"[!] Not found: {line}")
    return files

def transcribe(video_path, lang, model):
    segments, info = model.transcribe(
        video_path, language=lang or None,
        vad_filter=True, word_timestamps=False)
    print(f"    Language: {info.language} ({info.language_probability:.0%})")
    return list(segments)

def write_srt(segments, out_path):
    with open(out_path, 'w', encoding='utf-8') as f:
        for i, seg in enumerate(segments, 1):
            f.write(f"{i}\n{ts(seg.start)} --> {ts(seg.end)}\n{seg.text.strip()}\n\n")

def open_vlc(video_path, srt_path):
    for cmd in [
        ["vlc", video_path, f"--sub-file={srt_path}"],
        [r"C:\Program Files\VideoLAN\VLC\vlc.exe", video_path, f"--sub-file={srt_path}"],
        ["/Applications/VLC.app/Contents/MacOS/VLC", video_path, f"--sub-file={srt_path}"],
    ]:
        if os.path.exists(cmd[0]) or cmd[0] == "vlc":
            subprocess.Popen(cmd); return
    print(f"[!] VLC not found. Load manually with --sub-file={srt_path}")

def process_file(video, lang, model, open_after=False):
    srt = os.path.splitext(video)[0] + ".srt"
    if os.path.exists(srt):
        print(f"[~] Skipping (SRT exists): {os.path.basename(video)}")
        return srt
    print(f"[*] {os.path.basename(video)}")
    write_srt(transcribe(video, lang, model), srt)
    print(f"    Saved: {srt}")
    if open_after: open_vlc(video, srt)
    return srt

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="Video file or .m3u playlist")
    ap.add_argument("--lang",  default=None)
    ap.add_argument("--model", default="base")
    ap.add_argument("--no-vlc", action="store_true")
    ap.add_argument("--start", type=int, default=1, help="Start from file number (1-based)")
    args = ap.parse_args()

    inp = os.path.abspath(args.input)
    if not os.path.exists(inp):
        print(f"[!] Not found: {inp}"); sys.exit(1)

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("[!] Run: pip install faster-whisper"); sys.exit(1)

    print(f"[*] Loading Whisper model: {args.model}")
    model = WhisperModel(args.model, device="auto", compute_type="auto")

    if inp.lower().endswith(('.m3u', '.m3u8')):
        files = parse_m3u(inp)
        if not files:
            print("[!] No local video files found."); sys.exit(1)
        print(f"[*] Found {len(files)} file(s)\n")
        for i, f in enumerate(files, 1):
            if i < args.start:
                continue
            print(f"[{i}/{len(files)}]", end=" ")
            process_file(f, args.lang, model)
        print("\n[done] Open your M3U in VLC — subs load automatically.")
    else:
        process_file(inp, args.lang, model, open_after=not args.no_vlc)

if __name__ == "__main__":
    main()
