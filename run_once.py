#!/usr/bin/env python3
"""One full run: fill the cards, render them, send them to every recipient.

Usage:
    python3 run_once.py data.json [--mode animation|photo|widget|text] [--dry-run]

Mode comes from config.json ("send.mode") unless --mode overrides it:
  animation  cards as seamless looping MP4s (default, works everywhere)
  photo      cards as still PNGs
  widget     live Telegram widgets (Bot API 10.4; currently gated by
             Telegram for most bots, falls back to photo, then animation,
             then the plain-text report)
  text       the plain-text report only

Recipients and the cam link come from config.json. --dry-run renders and
writes everything to out/ without sending.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(cmd: list[str]) -> None:
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", help="forecast JSON file")
    ap.add_argument("--config", default=str(ROOT / "config.json"))
    ap.add_argument("--mode", default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    mode = args.mode or config.get("send", {}).get("mode", "animation")
    out = ROOT / "out"

    run([sys.executable, ROOT / "widget" / "fill.py", args.data,
         "--config", args.config, "--out", out])

    tg = [sys.executable, ROOT / "bin" / "telegram"]
    cam = config.get("cam_url")
    recipients = config.get("recipients", [])
    if not recipients and not args.dry_run:
        raise SystemExit("run_once: no recipients in config.json")

    # Render once, send many. In dry-run mode this is all that happens,
    # so out/ holds a full preview.
    if mode in ("photo", "widget"):
        run(["node", ROOT / "widget" / "render-card.mjs", out / "card-a.html", out / "card-a.png"])
        run(["node", ROOT / "widget" / "render-card.mjs", out / "card-b.html", out / "card-b.png"])
    if mode == "animation":
        run(["node", ROOT / "widget" / "render-anim.mjs", out / "card-a.html", out / "card-a.mp4"])
        run(["node", ROOT / "widget" / "render-anim.mjs", out / "card-b.html", out / "card-b.mp4"])

    def send_file(kind: str, chat_id: int, path: Path, with_cam: bool) -> None:
        cmd = tg + [kind, chat_id, path]
        if with_cam and cam:
            cmd += ["--url-button", f"🎥 Live cam|{cam}"]
        run(cmd)

    for rec in recipients:
        chat_id = rec["chat_id"]
        print(f"== {rec.get('name', chat_id)} ({chat_id}) via {mode}")
        if args.dry_run:
            continue
        if mode == "text":
            report = (out / "report.txt").read_text(encoding="utf-8")
            run(tg + ["send", chat_id, report, "--parse-mode", "HTML"])
            continue
        sent = False
        if mode in ("widget",):
            try:
                for card in ("card-a.html", "card-b.html"):
                    cmd = tg + ["send-widget", chat_id, out / card]
                    run(cmd)
                sent = True
            except subprocess.CalledProcessError:
                print("widget route failed, falling back to photo", file=sys.stderr)
        if not sent and mode in ("widget", "photo"):
            send_file("send-photo", chat_id, out / "card-a.png", False)
            send_file("send-photo", chat_id, out / "card-b.png", True)
            sent = True
        if not sent and mode in ("animation",):
            send_file("send-animation", chat_id, out / "card-a.mp4", False)
            send_file("send-animation", chat_id, out / "card-b.mp4", True)
            sent = True
        if not sent:
            report = (out / "report.txt").read_text(encoding="utf-8")
            run(tg + ["send", chat_id, report, "--parse-mode", "HTML"])

    if args.dry_run:
        print("dry run: rendered to out/, nothing sent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
