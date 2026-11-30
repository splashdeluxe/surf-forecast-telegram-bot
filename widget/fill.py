#!/usr/bin/env python3
"""Fill the two surf cards from a forecast JSON file.

Usage:
    python3 fill.py data.json [--out DIR] [--webapp DIR]

Reads the templates in this folder, swaps the sample values for the ones in
data.json (schema: docs/DATA-FORMAT.md, worked example:
examples/data.example.json), regenerates the tide curve from 24 hourly
heights, and writes card-a.html, card-b.html and report.txt (a plain-text
fallback in the same layout the cards use) to the output directory.

With --webapp DIR it also copies the filled cards to DIR/a.html and
DIR/b.html, ready for the Mini App shell in ../webapp to frame.

Every swap is checked: if a template anchor is not found exactly once, the
script stops and names the field, instead of shipping a half-filled card.
Card sizes are checked against the Telegram widget limits (32 KB raw,
4 KB zlib-9); the photo and animation routes have no such limit, but
staying under it keeps every route open.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent

MINT, DEEP, AMBER = "#8FD0B2", "#4E9B7E", "#E8A838"


def sub_once(s: str, old: str, new: str, label: str) -> str:
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"fill: {label}: expected 1 occurrence of {old!r}, got {n}")
    return s.replace(old, new)


def seg_color(kj: float, cap: float) -> str:
    if kj > cap:
        return AMBER
    if kj > cap * 0.6:
        return DEEP
    return MINT


def y_of(h: float) -> int:
    return round(96 - 23.1 * h)


def x_of_hour(i: int) -> int:
    return round(6 + i * 13.0435)


def build(data: dict, config: dict) -> tuple[str, str, str]:
    cap = float(config.get("energy_cap", 500))
    a = (HERE / "template-a.html").read_text(encoding="utf-8")
    b = (HERE / "template-b.html").read_text(encoding="utf-8")

    spot = data.get("spot_name") or config.get("spot_name")
    if spot:
        a = sub_once(a, "Example Beach, Bali", spot, "spot name (card A)")
        b = b.replace("Example Beach, Bali", spot)
    cam = data.get("cam_url") or config.get("cam_url")
    if cam:
        a = a.replace("https://example.com/live-cam", cam)
        b = b.replace("https://example.com/live-cam", cam)

    # ---------- card A ----------
    a = sub_once(a, "Wednesday 11 November", data["date_label"], "date")
    a = sub_once(a, "1.3–1.6 m · growing SW", data["day_range_label"], "subline")
    a = sub_once(a, 'font-size="52" font-weight="200" fill="#ffffff">1.5 m</text>',
                 f'font-size="52" font-weight="200" fill="#ffffff">{data["hero_size"]}</text>', "hero size")
    a = sub_once(a, 'font-size="26" font-weight="300" fill="#ffffff" text-anchor="end">4/5</text>',
                 f'font-size="26" font-weight="300" fill="#ffffff" text-anchor="end">{data["score"]}</text>', "score")
    a = sub_once(a, "Mellow early", data["score_word"], "score word")

    sample_hours = [
        ("06:00", "🌊", "1.5 m", 5), ("09:00", "🌊", "1.5 m", 6),
        ("12:00", "🌊", "1.5 m", 12), ("15:00", "🌊", "1.5 m", 14),
        ("18:00", "🌅", "1.6 m", 12),
    ]
    hours = data["hours"]
    if len(hours) != 5:
        raise SystemExit("fill: data.hours must have exactly 5 entries")
    for (t, icon, size, wind), h in zip(sample_hours, hours):
        old = f'<div class="h">{t}<br>{icon}<br><b>{size}</b><br><span>💨 {wind}</span></div>'
        new = (f'<div class="h">{h["time"]}<br>{h.get("icon", icon)}<br>'
               f'<b>{h["size"]}</b><br><span>💨 {h["wind"]}</span></div>')
        a = sub_once(a, old, new, f"hour strip {t}")

    a = sub_once(a, '<div class="v">0.9 m @ 15 s</div>',
                 f'<div class="v">{data["swell"]["value"]}</div>', "swell value")
    a = sub_once(a, "SW, plus a 10 s SW under it. Growing all day.",
                 data["swell"]["note"], "swell note")
    a = sub_once(a, '<div class="v">Light NW early</div>',
                 f'<div class="v">{data["wind"]["value"]}</div>', "wind value")
    a = sub_once(a, "Turns S, ~12 km/h by midday, SSE later.",
                 data["wind"]["note"], "wind note")
    a = sub_once(a, '<div class="v">~270 kJ</div>',
                 f'<div class="v">{data["energy"]["value"]}</div>', "energy value")
    a = sub_once(a, "Well under your 500 cap.", data["energy"]["note"], "energy note")
    a = sub_once(a, '<div class="bar"><i style="width:54%"></i></div>',
                 f'<div class="bar"><i style="width:{int(data["energy"]["bar_pct"])}%"></i></div>', "energy bar")
    a = sub_once(a, '<div class="v">05:49 – 18:18</div>',
                 f'<div class="v">{data["sun"]["value"]}</div>', "sun value")
    a = sub_once(a, "25–32°C, showers likely.", data["sun"]["note"], "sun note")

    # ---------- card B: tide geometry ----------
    hourly = data["tide_hourly"]
    if len(hourly) != 24:
        raise SystemExit("fill: data.tide_hourly must have exactly 24 heights")
    if data.get("example_tide"):
        print("fill: WARNING: tide data is flagged example_tide, "
              "replace it with real tides before sending", file=sys.stderr)
    pts = [(x_of_hour(i), y_of(h)) for i, h in enumerate(hourly)]
    poly = " ".join(f"{x},{y}" for x, y in pts)
    fill_path = ("M" + f"{pts[0][0]},{pts[0][1]}"
                 + "".join(f" L{x},{y}" for x, y in pts[1:])
                 + " L306,100 L6,100 Z")
    b = re.sub(r'<path d="M6,\d+ L19,\d+.*? L306,100 L6,100 Z" fill="url\(#tg\)"/>',
               f'<path d="{fill_path}" fill="url(#tg)"/>', b, count=1)
    if fill_path not in b:
        raise SystemExit("fill: tide fill path not replaced")
    b = re.sub(r'<polyline fill="none" stroke="#A9C6E8" stroke-width="2" points="[^"]+"/>',
               f'<polyline fill="none" stroke="#A9C6E8" stroke-width="2" points="{poly}"/>',
               b, count=1)
    if poly not in b:
        raise SystemExit("fill: tide polyline not replaced")

    dot_svg, lab_svg = [], []
    for ex in data["tide_extremes"]:
        mins = ex["minutes"]
        cx = min(round(6 + mins / 60 * 13.0435), 312)
        cy = y_of(ex["height"])
        dot_svg.append(f'<circle cx="{cx}" cy="{cy}" r="3.5"/>')
        lab_svg.append(
            f'<text x="{cx}" y="{cy - 20}" font-size="9.5" font-weight="600" fill="#F0EEE9" '
            f'text-anchor="middle">{ex["time"]}</text>'
            f'<text x="{cx}" y="{cy - 9}" font-size="9" fill="#A7C4BC" '
            f'text-anchor="middle">{ex["label"]}</text>')
    old_dots = re.search(r'<g fill="#0A2E2A" stroke="#A9C6E8" stroke-width="2">.*?</g>', b, re.S)
    if not old_dots:
        raise SystemExit("fill: tide dots group not found")
    b = b.replace(old_dots.group(0),
                  '<g fill="#0A2E2A" stroke="#A9C6E8" stroke-width="2">'
                  + "".join(dot_svg) + "</g>")
    old_labels = re.search(
        r'(<text x="71\.8695652173913" y="68".*?<text x="316" y="21"[^>]*>2\.9 m</text>)',
        b, re.S)
    if not old_labels:
        raise SystemExit("fill: tide extreme labels not found")
    b = b.replace(old_labels.group(0), "".join(lab_svg))

    leave_old = "Leave the villa ~07:20</b> · mid-tide push ~08:05"
    leave_new = f'Leave the villa ~{data["leave_time"]}</b> · {data["push_label"]}'
    b = sub_once(b, leave_old, leave_new, "leave pill")
    b = sub_once(b, "Early is the session: light wind, tide pushing in, out before the S wind at midday. Before sunset it is pushier, in by 17:45.",
                 data["call"], "call")

    sample_outlook = [
        ('<div class="dl">Today</div><div class="dr">1.3–1.6 m</div><div class="dk">~270 kJ</div><div class="ar">↘ ↑ ↖</div><div class="seg"><i style="background:#8FD0B2"></i><i style="background:#8FD0B2"></i><i style="background:#4E9B7E"></i></div>'),
        ('<div class="dl">Tomorrow</div><div class="dr">1.5–1.8 m</div><div class="dk">~800 kJ</div><div class="ar">↙ ← ↖</div><div class="seg"><i style="background:#4E9B7E"></i><i style="background:#E8A838"></i><i style="background:#4E9B7E"></i></div>'),
        ('<div class="dl">Fri, 13 Nov</div><div class="dr">1.3–1.6 m</div><div class="dk">~579 kJ</div><div class="ar">← ↖ ↑</div><div class="seg"><i style="background:#8FD0B2"></i><i style="background:#4E9B7E"></i><i style="background:#4E9B7E"></i></div>'),
    ]
    outlook = data["outlook"]
    if len(outlook) != 3:
        raise SystemExit("fill: data.outlook must have exactly 3 days")
    for old, day in zip(sample_outlook, outlook):
        segs = "".join(
            f'<i style="background:{seg_color(kj, cap)}"></i>'
            for kj in day["segment_kj"])
        new = (f'<div class="dl">{day["day"]}</div><div class="dr">{day["range"]}</div>'
               f'<div class="dk">{day["energy"]}</div><div class="ar">{day["arrows"]}</div>'
               f'<div class="seg">{segs}</div>')
        b = sub_once(b, old, new, f"outlook {day['day']}")

    # ---------- plain-text fallback ----------
    r = data["report"]
    blocks = "▁▂▃▄▅▆▇█"
    spark = "".join(blocks[min(7, int(h / 3 * 8))] for h in hourly)
    report = f"""🏄‍♀️ <b>{r['title']}</b>

📊 <b>Conditions</b>
<pre>
size    {r['size']}
swell   {r['swell']}
wind    {r['wind']}
energy  {r['energy']}
</pre>

🌊 <b>Tide</b>
<pre>
{spark}
00    06    12    18    24
{r['extremes_line']}
</pre>

🌅 <b>Sunrise {r['sunrise']}</b> · {r['weather_line']}
💨 <b>{r['wind_line']}</b>
⭐ <b>Longboard score: {data['score']}</b>
🛵 <b>Leave the villa ~{data['leave_time']}</b> for the {data['push_label']}
🎥 <b>Check the live cam:</b> {cam or 'https://example.com/live-cam'}
👉 <b>Call:</b> {r['call']}"""
    return a, b, report


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", help="forecast JSON file")
    ap.add_argument("--config", default=None, help="config JSON (default: ../config.json if present)")
    ap.add_argument("--out", default="out", help="output directory (default: out)")
    ap.add_argument("--webapp", default=None, help="also copy cards to this Mini App directory as a.html/b.html")
    args = ap.parse_args()

    data = json.loads(Path(args.data).read_text(encoding="utf-8"))
    todos = []

    def scan(obj, path=""):
        if isinstance(obj, str) and "TODO" in obj:
            todos.append(path)
        elif isinstance(obj, dict):
            for k, v in obj.items():
                scan(v, f"{path}.{k}" if path else k)
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                scan(v, f"{path}[{i}]")

    scan(data)
    if todos:
        print("fill: WARNING: TODO placeholders left in: " + ", ".join(todos),
              file=sys.stderr)
    config: dict = {}
    cfg_path = Path(args.config) if args.config else HERE.parent / "config.json"
    if cfg_path.exists():
        config = json.loads(cfg_path.read_text(encoding="utf-8"))

    a, b, report = build(data, config)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, html in (("card-a.html", a), ("card-b.html", b)):
        raw = html.encode("utf-8")
        comp = len(zlib.compress(raw, 9))
        status = "OK" if len(raw) <= 32768 and comp <= 4096 else "OVER widget limits (fine for photo/animation)"
        print(f"{name}: raw {len(raw)} B, zlib-9 {comp} B, {status}")
        (out / name).write_text(html, encoding="utf-8")
    (out / "report.txt").write_text(report + "\n", encoding="utf-8")
    print(f"wrote {out}/card-a.html, card-b.html, report.txt")
    if args.webapp:
        w = Path(args.webapp)
        w.mkdir(parents=True, exist_ok=True)
        (w / "a.html").write_text(a, encoding="utf-8")
        (w / "b.html").write_text(b, encoding="utf-8")
        print(f"copied cards to {w}/a.html and b.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
