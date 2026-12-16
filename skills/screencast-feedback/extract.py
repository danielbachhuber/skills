#!/usr/bin/env python3
"""Turn a screencast into a transcript, a set of screenshots, and one timeline.

    python3 extract.py <video> [--out DIR] [--language en] [--whisper] [--model turbo]
                       [--change 0.002] [--min-gap 2.0] [--max-frames 80]

Writes to DIR (default ~/projects/drafts/screencast-feedback-<video-stem>/):

    timeline.md      screenshots and transcript interleaved in time order; read this first
    transcript.txt   the transcript alone, one timestamped line per segment
    transcript.json  caption segments or the speech model's raw output
    frames/          JPEG screenshots, long edge at most 1568px
    manifest.json    video metadata plus every frame with its time and reason

Screenshots are taken once the screen settles after a change, and partway into each
spoken phrase, then dropped when they look the same as the screenshot before them.

Speech is transcribed with Cohere Transcribe 2 Nano through mlx-audio's
`mlx_audio.stt.generate` CLI. The `whisper` CLI is the fallback when mlx-audio isn't
installed, when --language is one Nano doesn't support, or when --whisper is passed.
Python is stdlib.
"""

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

MAX_EDGE = 1568  # Larger images are downscaled by Claude anyway.
SAMPLE_FPS = 4
THUMB_W = 192
PIXEL_DELTA = 12  # A thumbnail pixel counts as changed when it moves this much (0-255).
COHERE_MODEL = "CohereLabs/cohere-transcribe-2.0-nano"
COHERE_CLI = "mlx_audio.stt.generate"
COHERE_LANGS = {"ar", "de", "el", "en", "es", "fr", "it", "ja", "ko", "nl", "pl", "pt", "vi", "zh"}


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, **kw)


def fmt(t):
    m, s = divmod(max(t, 0), 60)
    return f"{int(m):02d}:{s:04.1f}"


def probe(video):
    out = run(["ffprobe", "-v", "error", "-show_entries",
               "format=duration:stream=index,codec_type,width,height:stream_tags=language", "-of", "json", str(video)])
    info = json.loads(out.stdout)
    streams = info.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not v:
        sys.exit(f"No video stream in {video}")
    return {
        "duration": float(info["format"]["duration"]),
        "width": v["width"],
        "height": v["height"],
        "has_audio": any(s.get("codec_type") == "audio" for s in streams),
        "subtitles": [s for s in streams if s.get("codec_type") == "subtitle"],
    }


def captions(video, streams, language):
    """Extract the first usable text subtitle track, preferring the requested language."""
    if language:
        streams = sorted(streams, key=lambda s: not s.get("tags", {}).get("language", "").startswith(language))
    for stream in streams:
        try:
            result = run(["ffmpeg", "-v", "error", "-i", str(video), "-map", f"0:{stream['index']}",
                          "-f", "srt", "-"]).stdout.decode("utf-8-sig")
        except (subprocess.CalledProcessError, UnicodeDecodeError):
            continue
        segments = []
        for block in re.split(r"\n\s*\n", result.replace("\r\n", "\n")):
            match = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s+-->\s+(\d+):(\d+):(\d+)[,.](\d+)[^\n]*\n(.*)", block, re.S)
            if not match:
                continue
            def seconds(parts):
                h, m, s, fraction = parts
                return int(h) * 3600 + int(m) * 60 + int(s) + int(fraction) / (10 ** len(fraction))
            text = html.unescape(re.sub(r"<[^>]+>|\{[^}]+\}", "", match.group(9))).strip()
            if text:
                segments.append({"start": seconds(match.group(1, 2, 3, 4)),
                                 "end": seconds(match.group(5, 6, 7, 8)), "text": " ".join(text.split())})
        if segments:
            print(f"Using subtitle stream {stream['index']}.", file=sys.stderr)
            return segments, f"subtitle stream {stream['index']}"
    return [], None


def pick_engine(language, force_whisper):
    """Return "cohere" or "whisper", whichever can transcribe this recording, preferring Cohere."""
    cohere_ok = shutil.which(COHERE_CLI) and (not language or language in COHERE_LANGS)
    if cohere_ok and not force_whisper:
        return "cohere"
    if shutil.which("whisper"):
        if not force_whisper:
            why = (f"{language} is not a Cohere Transcribe language" if shutil.which(COHERE_CLI)
                   else f"{COHERE_CLI} not found")
            print(f"Falling back to Whisper: {why}.", file=sys.stderr)
        return "whisper"
    if force_whisper:
        sys.exit("whisper CLI not found (brew install openai-whisper)")
    if shutil.which(COHERE_CLI):
        sys.exit(f"{language} needs Whisper, and the whisper CLI was not found (brew install openai-whisper)")
    sys.exit(f"No speech-to-text CLI found. Install mlx-audio (uv tool install mlx-audio), "
             "or Whisper (brew install openai-whisper).")


def transcribe(video, out_dir, engine, model, language):
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "audio.wav"
        run(["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
        if engine == "cohere":
            cmd = [COHERE_CLI, "--model", COHERE_MODEL, "--audio", str(wav),
                   "--output-path", str(Path(tmp) / "audio"), "--format", "json",
                   "--language", language or "auto",
                   "--gen-kwargs", json.dumps({"word_timestamps": True})]
            print("Transcribing with Cohere Transcribe 2 Nano...", file=sys.stderr)
        else:
            cmd = ["whisper", str(wav), "--model", model, "--output_format", "json",
                   "--output_dir", tmp, "--verbose", "False", "--fp16", "False",
                   "--condition_on_previous_text", "False", "--word_timestamps", "True"]
            if language:
                cmd += ["--language", language]
            print(f"Transcribing with whisper {model}...", file=sys.stderr)
        run(cmd)
        raw = json.loads((Path(tmp) / "audio.json").read_text())
    (out_dir / "transcript.json").write_text(json.dumps(raw, indent=2, ensure_ascii=False))
    segments = phrases(raw.get("segments", []))
    (out_dir / "transcript.txt").write_text(
        "".join(f"[{fmt(s['start'])}] {s['text']}\n" for s in segments))
    return segments


def is_cjk(ch):
    return "\u3040" <= ch <= "\u30ff" or "\u3400" <= ch <= "\u9fff" or "\uf900" <= ch <= "\ufaff"


def join_words(words):
    """Whisper's words carry their leading space and Cohere's don't, except that Cohere
    times Chinese and Japanese token by token, which takes no space between."""
    text = ""
    for w in words:
        word = w["word"]
        if text and not word[:1].isspace() and not (is_cjk(text[-1]) and is_cjk(word[:1])):
            text += " "
        text += word
    return text.strip()


def phrases(raw_segments, max_len=8.0, pause=0.8):
    """Split transcript segments, which can run 15+ seconds, into short phrases.

    A phrase ends at sentence punctuation, at a pause, or after max_len seconds, so each
    remark gets its own timestamp and its own screenshot.
    """
    words = [dict(w) for seg in raw_segments for w in seg.get("words", [])]
    for w in words:
        # After a silence, Whisper often starts the next word where the last one ended,
        # stretching it across the pause. Its end time is accurate, so pull the start in.
        if w["end"] - w["start"] > 1.5:
            w["start"] = w["end"] - 0.5
    if not words:
        return [{"start": s["start"], "end": s["end"], "text": s["text"].strip()}
                for s in raw_segments if s["text"].strip()]
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        text = w["word"].strip()
        if (nxt is None or text.endswith((".", "?", "!")) or nxt["start"] - w["end"] > pause
                or w["end"] - cur[0]["start"] > max_len):
            phrase = join_words(cur)
            if phrase:
                out.append({"start": cur[0]["start"], "end": cur[-1]["end"], "text": phrase})
            cur = []
    return out


def sample_screen(video, width, height):
    """Decode small grayscale thumbnails at SAMPLE_FPS: [(time, bytes), ...]."""
    th = max(2, round(THUMB_W * height / width / 2) * 2)
    proc = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-an", "-vf",
                           f"fps={SAMPLE_FPS},scale={THUMB_W}:{th},format=gray",
                           "-f", "rawvideo", "-"], capture_output=True, check=True)
    size = THUMB_W * th
    data = proc.stdout
    return [(i / SAMPLE_FPS, data[o:o + size]) for i, o in enumerate(range(0, len(data) - size + 1, size))]


def changed(a, b):
    """Fraction of thumbnail pixels that differ noticeably between two samples."""
    return sum(abs(x - y) > PIXEL_DELTA for x, y in zip(a, b)) / len(a)


def settled_changes(samples, threshold):
    """Times at which the screen settles after changing by more than threshold.

    A change catches the middle of a transition or animation. Wait until two samples
    in a row (half a second) are still, so the screenshot shows where things landed.
    """
    times, moving, still = [], False, 0
    for (_, prev), (t, cur) in zip(samples, samples[1:]):
        if changed(prev, cur) > threshold:
            moving, still = True, 0
        elif moving:
            still += 1
            if still == 2:
                times.append(t)
                moving = False
    return times


def candidates(duration, settles, segments, min_gap):
    picks = [(0.5, "start")]
    picks += [(t, "screen changed") for t in settles]
    # Partway into a phrase is when "this" or "here" usually points at something.
    picks += [(s["start"] + min(1.5, (s["end"] - s["start"]) / 2), "speech") for s in segments]
    picks = sorted((min(t, duration - 0.1), why) for t, why in picks)
    kept = []
    for t, why in picks:
        if kept and t - kept[-1][0] < min_gap:
            continue
        kept.append((t, why))
    return kept


def grab(video, t, path):
    scale = f"scale='if(gt(iw,ih),min({MAX_EDGE},iw),-2)':'if(gt(iw,ih),-2,min({MAX_EDGE},ih))'"
    run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
         "-vf", scale, "-q:v", "3", "-y", str(path)])


def extract_frames(video, frames_dir, picks, samples, threshold, max_frames):
    frames_dir.mkdir(parents=True, exist_ok=True)
    for old in frames_dir.glob("*.jpg"):
        old.unlink()
    frames, last_thumb = [], None
    for t, why in picks:
        thumb = samples[min(round(t * SAMPLE_FPS), len(samples) - 1)][1] if samples else None
        if last_thumb is not None and thumb is not None and changed(thumb, last_thumb) <= threshold:
            continue
        last_thumb = thumb
        path = frames_dir / f"tmp-{t:09.3f}.jpg"
        grab(video, t, path)
        frames.append({"time": t, "reason": why, "path": path})
    if len(frames) > max_frames:
        # Keep an even spread, always including the first and last.
        step = (len(frames) - 1) / (max_frames - 1)
        keep = {round(i * step) for i in range(max_frames)}
        for i, f in enumerate(frames):
            if i not in keep:
                f["path"].unlink()
        frames = [f for i, f in enumerate(frames) if i in keep]
    for i, f in enumerate(frames, 1):
        m, s = divmod(int(f["time"]), 60)
        final = frames_dir / f"{i:03d}-{m:02d}m{s:02d}s.jpg"
        f["path"].rename(final)
        f["path"] = final
    return frames


def write_timeline(out_dir, video, meta, frames, segments, source):
    lines = [
        f"# Screencast: {video.name}",
        "",
        f"Source: `{video}`  ",
        f"Duration {fmt(meta['duration'])}, {meta['width']}x{meta['height']}, "
        f"{len(frames)} screenshots, {len(segments)} transcript segments"
        + (f" ({source})" if segments else ""),
        "",
        "Each section starts with a screenshot and lists what was said until the next one. "
        "Times are mm:ss.s from the start of the video.",
        "",
    ]
    if not meta["has_audio"] and not segments:
        lines += ["**This recording has no audio track.**", ""]
    elif not segments:
        lines += ["**No speech was transcribed.**", ""]
    seg_i = 0
    for i, f in enumerate(frames):
        until = frames[i + 1]["time"] if i + 1 < len(frames) else float("inf")
        lines += [f"## {fmt(f['time'])} ({f['reason']})", "", f"![{fmt(f['time'])}]({f['path']})", ""]
        while seg_i < len(segments) and segments[seg_i]["start"] < until:
            s = segments[seg_i]
            lines.append(f"> [{fmt(s['start'])}–{fmt(s['end'])}] {s['text']}  ")
            seg_i += 1
        lines.append("")
    (out_dir / "timeline.md").write_text("\n".join(lines))


TIMINGS = Path.home() / ".cache" / "screencast-feedback" / "timings.jsonl"
# Seconds of work per second of video, used until this machine has its own history.
DEFAULT_RATIOS = {"screens": (0.05, 0.1), "cohere": (0.03, 0.1), "whisper": (0.7, 3.5)}


def ratio_range(kind):
    """Low and high seconds-per-second for a step, from the last runs on this machine."""
    try:
        rows = [json.loads(line) for line in TIMINGS.read_text().splitlines() if line.strip()]
    except (OSError, ValueError):
        rows = []
    seen = sorted(r[kind] for r in rows[-20:] if r.get(kind))
    if len(seen) < 3:
        return DEFAULT_RATIOS[kind]
    return seen[0], seen[-1]


def human(seconds):
    if seconds < 90:
        return f"{max(round(seconds / 10) * 10, 10):.0f} seconds"
    return f"{round(seconds / 60):.0f} minutes"


def estimate(duration, engine):
    lo, hi = ratio_range("screens")
    if engine:
        wlo, whi = ratio_range(engine)
        lo, hi = lo + wlo, hi + whi
    low, high = human(duration * lo), human(duration * hi)
    if low == high:
        span = low
    elif low.split()[1] == high.split()[1]:
        span = f"{low.split()[0]} to {high}"
    else:
        span = f"{low} to {high}"
    name = {"cohere": "Cohere Transcribe", "whisper": "Whisper"}.get(engine)
    steps = f"transcribing with {name}, then taking screenshots" if engine else "taking screenshots"
    print(f"Estimate: about {span} for {human(duration)} of video ({steps}).",
          file=sys.stderr, flush=True)


def record_timing(duration, screens_secs, engine, transcribe_secs):
    row = {"duration": round(duration, 1), "screens": round(screens_secs / duration, 3)}
    if engine and transcribe_secs:
        row[engine] = round(transcribe_secs / duration, 3)
    try:
        TIMINGS.parent.mkdir(parents=True, exist_ok=True)
        with TIMINGS.open("a") as f:
            f.write(json.dumps(row) + "\n")
    except OSError:
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--language", help="Language code, e.g. en. Auto-detected if omitted.")
    ap.add_argument("--whisper", action="store_true", help="Transcribe with Whisper instead of Cohere")
    ap.add_argument("--model", default="turbo", help="Whisper model, when Whisper runs (default: turbo)")
    ap.add_argument("--change", type=float, default=0.002,
                    help="Fraction of the screen that must change to count, 0-1 (default: 0.002)")
    ap.add_argument("--min-gap", type=float, default=2.0, help="Minimum seconds between screenshots")
    ap.add_argument("--max-frames", type=int, default=80)
    ap.add_argument("--no-transcript", action="store_true")
    args = ap.parse_args()

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool} not found (brew install ffmpeg)")
    video = args.video.expanduser().resolve()
    if not video.is_file():
        sys.exit(f"Not a file: {video}")
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", video.stem).strip("-")
    out_dir = (args.out or Path.home() / "projects" / "drafts" / f"screencast-feedback-{stem}").expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in ("transcript.json", "transcript.txt"):
        (out_dir / name).unlink(missing_ok=True)

    meta = probe(video)
    segments = []
    source = None
    engine = None
    transcribe_secs = None
    if not args.no_transcript:
        segments, source = captions(video, meta["subtitles"], args.language)
    if not args.no_transcript and not segments and meta["has_audio"]:
        engine = pick_engine(args.language, args.whisper)
    estimate(meta["duration"], engine)
    if segments:
        (out_dir / "transcript.json").write_text(json.dumps({"source": source, "segments": segments}, indent=2))
        (out_dir / "transcript.txt").write_text("".join(f"[{fmt(s['start'])}] {s['text']}\n" for s in segments))
    elif engine:
        started = time.monotonic()
        segments = transcribe(video, out_dir, engine, args.model, args.language)
        transcribe_secs = time.monotonic() - started
        name = "Cohere Transcribe 2 Nano" if engine == "cohere" else f"whisper {args.model}"
        source = name if segments else None
    started = time.monotonic()
    print("Finding screen changes...", file=sys.stderr)
    samples = sample_screen(video, meta["width"], meta["height"])
    settles = settled_changes(samples, args.change)
    picks = candidates(meta["duration"], settles, segments, args.min_gap)
    print(f"Extracting up to {len(picks)} screenshots...", file=sys.stderr)
    frames = extract_frames(video, out_dir / "frames", picks, samples, args.change, args.max_frames)
    record_timing(meta["duration"], time.monotonic() - started, engine, transcribe_secs)
    write_timeline(out_dir, video, meta, frames, segments, source)
    (out_dir / "manifest.json").write_text(json.dumps({
        "video": str(video),
        **meta,
        "screen_changes": len(settles),
        "frames": [{"time": round(f["time"], 2), "reason": f["reason"], "path": str(f["path"])} for f in frames],
        "segments": len(segments),
        "transcript_source": source,
    }, indent=2))
    print(out_dir / "timeline.md")


if __name__ == "__main__":
    main()
