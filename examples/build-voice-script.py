#!/usr/bin/env python3
"""Turn a forecast JSON into a short spoken script for a voice note.

Usage:
    python3 build-voice-script.py data.json > voice-script.txt
    # then speak it with any TTS you like, convert to OGG/Opus, and send:
    ffmpeg -i voice.mp3 -c:a libopus -b:a 48k voice.ogg
    ../bin/telegram send-voice <chat_id> voice.ogg

Numbers are spelled the way they should sound. Keep the note under about
30 seconds; it is a treat next to the cards, not a second report.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def spoken_size(s: str) -> str:
    return s.replace("–", " to ").replace(" m", " metres")


def clean(s: str) -> str:
    return (s.replace("@", "at").replace("~", "about ")
             .replace("–", " to ").replace(" m ", " metres ")
             .replace(" s ", " seconds "))


def main() -> int:
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    r = data["report"]
    print(
        f"Good morning. The surf report for {data['date_label']}. "
        f"Waves {spoken_size(r['size'])}, swell {clean(r['swell'])}. "
        f"Energy {r['energy'].replace('~', 'about ').replace('kJ', 'kilojoules')}. "
        f"Leave at {data['leave_time']} for the {data['push_label'].split(',')[0]}. "
        f"{clean(r['call'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
