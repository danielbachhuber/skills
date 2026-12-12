#!/usr/bin/env python3
"""Render feedback.json as annotated-screenshots.html: the commentary by screen, with numbered pins.

    python3 screens.py <feedback.json> [--html-dir DIR]
    python3 screens.py grid <feedback.json> <frame>... [--crop WxH+L+T] [--out DIR]

The first form writes annotated-screenshots.html beside feedback.json, or to DIR, with one section per
screen the person used. Each section shows the screenshots its pins sit on, cropped to
the page area, with a numbered pin per feedback item and a check mark per Keep item.
A pin's color is its status. Hovering a pin shows the quote; clicking it jumps to the
note beside the screenshot. The crops go into screens-media/, which is rebuilt on every
run, so move the directory as a whole. Numbers match report.html's.

The grid form writes contact sheets to DIR (default /tmp/screencast-feedback-grid/):
each frame cropped the way annotated-screenshots.html will crop it, with a line every 10% and the
percentages along the edges, four frames to a sheet. Read pin x and y off them.

It reads these fields of feedback.json, beside the ones report.py documents:

    {
      "crop": "1336x675+49+231",       the page area, as magick -crop takes it
      "recordings": [                  optional: a session made of several recordings
        {"frames": "~/projects/drafts/screencast-feedback-a/frames", "offset": "00:00"},
        {"frames": "~/projects/drafts/screencast-feedback-b/frames", "offset": "52:10",
         "crop": "1336x675+49+231"}    optional, when this recording's crop differs
      ],
      "screens": ["Search results", "Checkout: Payment"],   optional: section order
      "items": [{
        ...,
        "pins": [{                     one per spot the item is about, usually one
          "screen": "Checkout: Payment",
          "screenshot": "~/projects/drafts/screencast-feedback-a/frames/021-08m40s.jpg",
          "x": 40, "y": 13,            percent of the cropped screenshot's width and height
          "crop": "640x540+300+260"    optional: this screenshot's own crop, such as a
        }]                             store's site cut to its item panel
      }],
      "keep": [{"text": "...", "when": [...], "screenshots": [...], "pins": [...]}]
    }

An offset is where that recording starts on the session's combined timeline. Each
screenshot's time is the time in its file name plus the offset of the recording whose
frames folder holds it. Every pin on one screenshot needs the same crop, since x and y
are measured on it.

An item's status comes from its outcome: none is open; filed or commented; fixed;
undecided is not decided. Dropped and merged items get no pin. Keep items are worked
well. Items with no pins, other than dropped and merged ones, are listed at the end
under "Not on a screen", and the script names them on stderr.

Needs magick (ImageMagick 7). Python is stdlib only.
"""

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

STATUS = {  # outcome status -> (pin class, label)
    None: ("open", "Open"),
    "filed": ("filed", "Issue filed"),
    "commented": ("filed", "Commented"),
    "fixed": ("fixed", "Fixed"),
    "undecided": ("undecided", "Not decided"),
}
LEGEND = [("open", "Open: needs an issue, comment, or fix"), ("filed", "Filed or commented"),
          ("fixed", "Fixed"), ("undecided", "Not decided"), ("keep", "Worked well")]

CSS = """
:root { color-scheme: light dark; --fg: #1f2328; --muted: #59636e; --line: #d1d9e0;
  --card: #ffffff; --bg: #f6f8fa; --head: #1f2328; --headfg: #f6f8fa;
  --open: #c2410c; --filed: #2563eb; --fixed: #15803d; --undecided: #7c3aed; --keep: #6b7280; }
@media (prefers-color-scheme: dark) { :root { --fg: #e6edf3; --muted: #9198a1;
  --line: #3d444d; --card: #151b23; --bg: #0d1117; --head: #010409; } }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--fg);
  font: 14px/1.45 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
header { position: sticky; top: 0; z-index: 5; background: var(--head); color: var(--headfg);
  padding: 10px 20px; }
header h1 { font-size: 16px; margin: 0 0 6px; }
header label { font-size: 12px; font-weight: 400; margin-left: 12px; white-space: nowrap; }
header nav a { color: inherit; opacity: .8; margin-right: 14px; font-size: 13px;
  text-decoration: none; white-space: nowrap; }
header nav a:hover { opacity: 1; text-decoration: underline; }
.legend { margin: 0 0 4px; }
.legend span { display: inline-block; margin-right: 12px; font-size: 12px; }
.legend i { display: inline-block; width: 10px; height: 10px; border-radius: 50%;
  margin-right: 4px; vertical-align: -1px; }
section { padding: 16px 20px; scroll-margin-top: 90px; }
section > h2 { margin: 8px 0 12px; font-size: 20px; }
.intro { color: var(--muted); max-width: 900px; }
.intro a, .note a { color: inherit; }
.shot { display: grid; grid-template-columns: minmax(0, 3fr) minmax(280px, 2fr); gap: 16px;
  margin-bottom: 28px; align-items: start; }
figure { position: relative; margin: 0; border: 1px solid var(--line); border-radius: 6px;
  background: var(--card); }
figure img { width: 100%; display: block; border-radius: 6px; }
figcaption { position: absolute; right: 6px; bottom: 6px; background: rgba(0,0,0,.6);
  color: #fff; font-size: 11px; padding: 1px 6px; border-radius: 3px; }
.pin { position: absolute; transform: translate(-12px, -12px); display: flex;
  align-items: center; text-decoration: none; z-index: 2; }
.pin.left { flex-direction: row-reverse; transform: translate(calc(-100% + 12px), -12px); }
.pin b { width: 24px; height: 24px; border-radius: 50%; color: #fff; display: flex;
  align-items: center; justify-content: center; font-size: 12px; flex: none;
  box-shadow: 0 0 0 2px #fff, 0 1px 4px rgba(0,0,0,.4); }
.pin span { display: none; margin-left: 6px; background: rgba(20,20,20,.88); color: #fff;
  font-size: 11px; padding: 3px 7px; border-radius: 4px; width: max-content; max-width: 200px; }
.pin.left span { margin: 0 6px 0 0; }
.pin:hover span, body.labels .pin span { display: block; }
.pin:hover { z-index: 4; }
.notes { list-style: none; margin: 0; padding: 0; }
.note { background: var(--card); border: 1px solid var(--line); border-radius: 6px;
  padding: 8px 10px; margin-bottom: 8px; scroll-margin-top: 100px; }
.note:target { outline: 3px solid #f59e0b; }
.n { display: inline-flex; width: 20px; height: 20px; border-radius: 50%; color: #fff;
  align-items: center; justify-content: center; font-size: 11px; margin-right: 4px;
  vertical-align: 1px; }
.h { font-weight: 600; }
.st { font-weight: 400; font-size: 12px; color: var(--muted); margin-left: 4px; }
.note blockquote { margin: 6px 0 4px; font-style: italic; }
.t { color: var(--muted); font-style: normal; font-size: 12px; }
.w { font-size: 12px; }
.open b, .open .n { background: var(--open); } .filed b, .filed .n { background: var(--filed); }
.fixed b, .fixed .n { background: var(--fixed); }
.undecided b, .undecided .n { background: var(--undecided); }
.keep b, .keep .n { background: var(--keep); }
.unpinned li { margin-bottom: 8px; }
@media (max-width: 900px) { .shot { grid-template-columns: 1fr; } }
"""


def esc(s):
    return html.escape(str(s or ""))


def links_html(s):
    """Escape s, then turn Markdown links in it into anchors."""
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
                  r'<a href="\2" target="_blank">\1</a>', esc(s))


def as_list(v):
    if not v:
        return []
    return v if isinstance(v, list) else [v]


def seconds(mmss):
    parts = [int(p) for p in str(mmss).split(":")]
    total = 0
    for p in parts:
        total = total * 60 + p
    return total


def mmss(total):
    return f"{total // 60:02d}:{total % 60:02d}"


class Session:
    """Finds each screenshot's crop and its time on the session's combined timeline."""

    def __init__(self, data):
        self.crop = data.get("crop")
        self.recordings = []
        for r in as_list(data.get("recordings")):
            frames = Path(r["frames"]).expanduser().resolve()
            self.recordings.append((frames, seconds(r.get("offset") or "0:00"), r.get("crop")))

    def recording(self, shot):
        shot = Path(shot).expanduser().resolve()
        for frames, offset, crop in self.recordings:
            if shot.is_relative_to(frames):
                return offset, crop
        return 0, None

    def crop_for(self, shot, override=None):
        return override or self.recording(shot)[1] or self.crop

    def time(self, shot):
        m = re.search(r"(\d+)m(\d+)s", Path(shot).name)
        if not m:
            return None
        return int(m.group(1)) * 60 + int(m.group(2)) + self.recording(shot)[0]


def crop_image(src, crop, dest):
    cmd = ["magick", str(src)]
    if crop:
        cmd += ["-crop", crop, "+repage"]
    cmd += ["-quality", "82", str(dest)]
    subprocess.run(cmd, check=True)


def status_of(item):
    return (item.get("outcome") or {}).get("status")


def short(text, n=60):
    text = str(text or "")
    return text if len(text) <= n else text[: n - 3].rsplit(" ", 1)[0] + "…"


def collect(data, session):
    """Group pins into screens, then screenshots. Returns (screens, unpinned)."""
    screens = {}  # name -> {(path, crop): [pin, ...]}
    unpinned = []
    entries = [("item", i, it) for i, it in enumerate(data.get("items", []), 1)]
    entries += [("keep", i, k) for i, k in enumerate(as_list(data.get("keep")), 1)
                if isinstance(k, dict)]
    for kind, n, entry in entries:
        pins = as_list(entry.get("pins"))
        if kind == "item" and status_of(entry) in ("dropped", "merged"):
            continue
        if not pins:
            if kind == "item":
                unpinned.append((n, entry))
            continue
        for p in pins:
            shot = Path(p["screenshot"]).expanduser()
            if not shot.is_file():
                print(f"Screenshot not found: {shot}", file=sys.stderr)
                continue
            key = (str(shot.resolve()), session.crop_for(shot, p.get("crop")))
            screens.setdefault(p.get("screen") or "Other", {}).setdefault(key, []).append(
                {"kind": kind, "n": n, "entry": entry, "x": p["x"], "y": p["y"]})
    order = as_list(data.get("screens"))

    def first_time(name):
        times = [session.time(path) for path, _ in screens[name]]
        times = [t for t in times if t is not None]
        return min(times) if times else 10 ** 9

    names = sorted(screens, key=lambda s: (order.index(s) if s in order else len(order),
                                           first_time(s)))
    result = []
    for name in names:
        shots = sorted(screens[name].items(),
                       key=lambda kv: (session.time(kv[0][0]) or 0))
        result.append((name, shots))
    return result, unpinned


def note_html(pin, anchor):
    e = pin["entry"]
    when = ", ".join(as_list(e.get("when")))
    when = f' <span class="t">({esc(when)})</span>' if when else ""
    if pin["kind"] == "keep":
        return (f'<li id="{anchor}" class="note keep"><div class="h"><b class="n">✓</b> '
                f'Worked well</div><div>{esc(e.get("text"))}{when}</div></li>')
    o = e.get("outcome") or {}
    tone, label = STATUS.get(o.get("status"), STATUS[None])
    out = [f'<li id="{anchor}" class="note {tone}"><div class="h"><b class="n">{pin["n"]}</b> '
           f'{esc(e.get("title"))} <span class="st">{esc(label)}</span></div>']
    if e.get("quote"):
        out.append(f'<blockquote>“{esc(e["quote"])}”{when}</blockquote>')
    elif when:
        out.append(f"<div>{when}</div>")
    links = [u for u in [o.get("url")] + as_list(o.get("links")) if u]
    if links:
        out.append('<div class="w">' + " · ".join(
            f'<a href="{esc(u)}" target="_blank">{esc(u)}</a>' for u in links) + "</div>")
    if o.get("note"):
        out.append(f'<div class="w">{links_html(o["note"])}</div>')
    out.append("</li>")
    return "".join(out)


def pin_html(pin, anchor):
    e = pin["entry"]
    side = " left" if pin["x"] > 60 else ""
    style = f'left:{pin["x"]}%;top:{pin["y"]}%'
    if pin["kind"] == "keep":
        return (f'<a class="pin keep{side}" href="#{anchor}" style="{style}"><b>✓</b>'
                f'<span>{esc(short(e.get("text")))}</span></a>')
    tone = STATUS.get(status_of(e), STATUS[None])[0]
    text = e.get("quote") or e.get("title")
    return (f'<a class="pin {tone}{side}" href="#{anchor}" style="{style}"><b>{pin["n"]}</b>'
            f'<span>{esc(short(text))}</span></a>')


def slug(s):
    return re.sub(r"\W+", "-", s.lower()).strip("-") or "screen"


def render(data, session, media_dir, html_dir):
    screens, unpinned = collect(data, session)
    media_dir.mkdir(parents=True, exist_ok=True)
    crops = {}
    sections = []
    for name, shots in screens:
        blocks = []
        for (path, crop), pins in shots:
            if (path, crop) not in crops:
                dest = media_dir / f"{len(crops) + 1:03d}-{Path(path).stem}.jpg"
                crop_image(path, crop, dest)
                crops[(path, crop)] = dest.relative_to(html_dir).as_posix()
            rel = crops[(path, crop)]
            key = Path(rel).stem
            t = session.time(path)
            cap = f"<figcaption>{mmss(t)}</figcaption>" if t is not None else ""
            pins = sorted(pins, key=lambda p: (p["kind"] != "item", p["n"]))
            anchors = [f'{"k" if p["kind"] == "keep" else "p"}{p["n"]}-{key}' for p in pins]
            blocks.append(
                f'<div class="shot"><figure><img src="{esc(rel)}" loading="lazy" '
                f'alt="{esc(name)}">{cap}'
                + "".join(pin_html(p, a) for p, a in zip(pins, anchors))
                + '</figure><ol class="notes">'
                + "".join(note_html(p, a) for p, a in zip(pins, anchors)) + "</ol></div>")
        sections.append((slug(name), name, "".join(blocks)))
    title = data.get("title") or "Screencast feedback"
    nav = "".join(f'<a href="#{sid}">{esc(n)}</a>' for sid, n, _ in sections)
    if unpinned:
        nav += '<a href="#not-on-a-screen">Not on a screen</a>'
    legend = "".join(f'<span><i class="{c}" style="background:var(--{c})"></i>{esc(l)}</span>'
                     for c, l in LEGEND)
    intro = ("Each screenshot is from the moment the person spoke, cropped to the app. "
             "Numbers match the items in <a href=\"report.html\">report.html</a>. Hover a pin "
             "to read the quote, or click it to jump to its note.")
    recs = session.recordings
    if len(recs) > 1:
        starts = "; ".join(f"recording {i} starts at {mmss(off)}"
                           for i, (_, off, _) in enumerate(recs, 1) if i > 1)
        intro += f" Times run from the start of the first recording; {starts}."
    out = [f"<!doctype html><html><head><meta charset='utf-8'><title>{esc(title)}: by screen"
           f"</title><meta name='viewport' content='width=device-width, initial-scale=1'>"
           f"<style>{CSS}</style></head><body>",
           f"<header><h1>{esc(title)}: by screen <label><input type='checkbox' "
           "onchange=\"document.body.classList.toggle('labels', this.checked)\"> "
           "Show every quote on the screenshots</label></h1>"
           f'<div class="legend">{legend}</div><nav>{nav}</nav></header>',
           f'<section><p class="intro">{intro}</p></section>']
    for sid, name, body in sections:
        out.append(f'<section id="{sid}"><h2>{esc(name)}</h2>{body}</section>')
    if unpinned:
        out.append('<section id="not-on-a-screen"><h2>Not on a screen</h2><ul class="unpinned">')
        for n, it in unpinned:
            label = STATUS.get(status_of(it), STATUS[None])[1]
            out.append(f"<li><b>{n}.</b> {esc(it.get('title'))} "
                       f"<span class='st'>{esc(label)}</span></li>")
        out.append("</ul></section>")
    out.append("</body></html>")
    return "\n".join(out), unpinned


GRID_STEP = 10


def grid(args):
    data = json.loads(args.feedback.read_text())
    session = Session(data)
    out = args.out.expanduser()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    tiles = []
    for i, frame in enumerate(args.frames, 1):
        frame = frame.expanduser()
        tile = out / f"tile-{i:03d}.png"
        crop = session.crop_for(frame, args.crop)
        base = ["magick", str(frame)] + (["-crop", crop, "+repage"] if crop else []) + ["-resize", "900x"]
        size = subprocess.run(base + ["-format", "%w %h", "info:"],
                              capture_output=True, text=True, check=True).stdout.split()
        w, h = int(size[0]), int(size[1])
        cmd = base + ["-stroke", "#ff0066", "-strokewidth", "1", "-fill", "none"]
        for pct in range(GRID_STEP, 100, GRID_STEP):
            x, y = round(w * pct / 100), round(h * pct / 100)
            cmd += ["-draw", f"line {x},0 {x},{h}", "-draw", f"line 0,{y} {w},{y}"]
        cmd += ["-stroke", "none", "-fill", "#ff0066", "-pointsize", "13"]
        for pct in range(GRID_STEP, 100, GRID_STEP):
            x, y = round(w * pct / 100), round(h * pct / 100)
            cmd += ["-draw", f"text {x + 2},13 '{pct}'", "-draw", f"text 2,{y - 2} '{pct}'"]
        cmd.append(str(tile))
        subprocess.run(cmd, check=True)
        tiles.append((tile, frame.name))
    sheets = []
    for s in range(0, len(tiles), 4):
        sheet = out / f"sheet-{s // 4 + 1:02d}.png"
        cmd = ["magick", "montage"]
        for tile, name in tiles[s:s + 4]:
            cmd += ["-label", name, str(tile)]
        cmd += ["-tile", "2x", "-geometry", "+8+8", "-pointsize", "14", str(sheet)]
        subprocess.run(cmd, check=True)
        sheets.append(sheet)
    for tile, _ in tiles:
        tile.unlink()
    for sheet in sheets:
        print(sheet)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "grid":
        ap = argparse.ArgumentParser(prog="screens.py grid",
                                     description="Write gridded contact sheets of frames.")
        ap.add_argument("feedback", type=Path)
        ap.add_argument("frames", type=Path, nargs="+")
        ap.add_argument("--crop", help="crop these frames this way instead, as WxH+L+T")
        ap.add_argument("--out", type=Path, default=Path("/tmp/screencast-feedback-grid"))
        grid(ap.parse_args(sys.argv[2:]))
        return
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("feedback", type=Path)
    ap.add_argument("--html-dir", type=Path)
    args = ap.parse_args()
    if not shutil.which("magick"):
        sys.exit("screens.py needs magick (brew install imagemagick)")
    data = json.loads(args.feedback.read_text())
    html_dir = (args.html_dir or args.feedback.parent).expanduser().resolve()
    html_dir.mkdir(parents=True, exist_ok=True)
    media_dir = html_dir / "screens-media"
    if media_dir.exists():
        shutil.rmtree(media_dir)
    page, unpinned = render(data, Session(data), media_dir, html_dir)
    path = html_dir / "annotated-screenshots.html"
    path.write_text(page)
    for n, it in unpinned:
        print(f"No pin: {n}. {it.get('title')}", file=sys.stderr)
    print(path)


if __name__ == "__main__":
    main()
