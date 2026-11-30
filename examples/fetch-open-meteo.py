#!/usr/bin/env python3
"""Starter data fetcher: build a forecast JSON from Open-Meteo (free, no key).

Usage:
    python3 fetch-open-meteo.py [--date YYYY-MM-DD] [--out data.json]

Reads latitude, longitude and timezone from ../config.json. Fills the
mechanical fields: the hour strip, swell and wind tiles, sun times, hero
size. Leaves the judgment fields (score, the call, outlook wording) as
clearly marked TODO strings, and copies the tide block from
data.example.json flagged as example data. Open-Meteo has no tide model;
sources for real tides are listed in docs/DATA-FORMAT.md.

Energy: the card's energy tile is a display string plus a cap comparison.
This fetcher uses the textbook wave-power estimate, 0.49 * H^2 * T
(kW per metre of crest), labelled as kW/m. Set "energy_cap" in config.json
in the same unit if you use this source. The original bot uses Surfline
power in kJ with a 500 cap; any consistent source works.
"""
from __future__ import annotations

import argparse
import json
import math
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIRS = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
        "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]


def compass(deg: float) -> str:
    return DIRS[round(deg / 22.5) % 16]


def arrow_to(deg: float) -> str:
    # Wind arrows on the cards point where the wind blows TO.
    arrows = ["↑", "↗", "→", "↘", "↓", "↙", "←", "↖"]
    return arrows[round(((deg + 180) % 360) / 45) % 8]


def get(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def at(hourly: dict, key: str, idx: int):
    return hourly[key][idx]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--date", default=None, help="forecast day (default: tomorrow)")
    ap.add_argument("--out", default="data.json")
    args = ap.parse_args()

    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    lat, lon = config["latitude"], config["longitude"]
    tz = config.get("timezone", "auto")
    day = args.date or (date.today() + timedelta(days=1)).isoformat()

    marine = get(
        "https://marine-api.open-meteo.com/v1/marine"
        f"?latitude={lat}&longitude={lon}"
        "&hourly=wave_height,wave_period,wave_direction"
        f"&timezone={urllib.parse.quote(tz)}&start_date={day}&end_date={day}")
    weather = get(
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&hourly=wind_speed_10m,wind_direction_10m,temperature_2m,precipitation_probability"
        "&daily=sunrise,sunset"
        f"&timezone={urllib.parse.quote(tz)}&start_date={day}&end_date={day}")

    mh, wh = marine["hourly"], weather["hourly"]

    def slot(hour: int) -> dict:
        i = hour
        size = at(mh, "wave_height", i)
        wind = at(wh, "wind_speed_10m", i)
        return {"time": f"{hour:02d}:00",
                "icon": "🌅" if hour == 18 else "🌊",
                "size": f"{size:.1f} m", "wind": round(wind)}

    hours = [slot(h) for h in (6, 9, 12, 15, 18)]
    h6 = at(mh, "wave_height", 6)
    t6 = at(mh, "wave_period", 6)
    d6 = compass(at(mh, "wave_direction", 6))
    power = 0.49 * h6 * h6 * t6
    day_max = max(at(mh, "wave_height", h) for h in range(24))
    day_min = min(at(mh, "wave_height", h) for h in range(6, 19))
    w6 = compass(at(wh, "wind_direction_10m", 6))
    w12 = compass(at(wh, "wind_direction_10m", 12))
    sunrise = weather["daily"]["sunrise"][0][11:16]
    sunset = weather["daily"]["sunset"][0][11:16]
    tmin = min(at(wh, "temperature_2m", h) for h in range(24))
    tmax = max(at(wh, "temperature_2m", h) for h in range(24))
    rain = max(at(wh, "precipitation_probability", h) or 0 for h in range(24))

    example = json.loads((ROOT / "examples" / "data.example.json")
                         .read_text(encoding="utf-8"))
    data = {
        "spot_name": config.get("spot_name"),
        "cam_url": config.get("cam_url"),
        "date_label": date.fromisoformat(day).strftime("%A %d %B"),
        "day_range_label": f"{day_min:.1f}–{day_max:.1f} m · TODO: swell summary",
        "hero_size": f"{h6:.1f} m",
        "score": "–/5",
        "score_word": "TODO",
        "hours": hours,
        "swell": {"value": f"{h6:.2f} m @ {t6:.0f} s",
                  "note": f"{d6} swell. TODO: character note."},
        "wind": {"value": f"Light {w6} early",
                 "note": f"Turns {w12}, ~{round(at(wh, 'wind_speed_10m', 12))} km/h by midday."},
        "energy": {"value": f"~{power:.0f} kW/m",
                   "note": "Wave-power estimate (0.49 * H^2 * T) at 06:00.",
                   "bar_pct": 50},
        "sun": {"value": f"{sunrise} – {sunset}",
                "note": f"{tmin:.0f}–{tmax:.0f}°C, rain chance up to {rain:.0f}%."},
        "tide_hourly": example["tide_hourly"],
        "tide_extremes": example["tide_extremes"],
        "example_tide": True,
        "leave_time": "TODO",
        "push_label": "TODO: mid-tide push time and direction",
        "call": "TODO: write the call in plain words.",
        "outlook": [
            {"day": "Today", "range": f"{day_min:.1f}–{day_max:.1f} m",
             "energy": f"~{power:.0f} kW/m",
             "arrows": " ".join(arrow_to(at(wh, "wind_direction_10m", h)) for h in (6, 12, 18)),
             "segment_kj": [power, power, power]},
            {"day": "TODO +1", "range": "TODO", "energy": "TODO",
             "arrows": "↑ ↑ ↑", "segment_kj": [0, 0, 0]},
            {"day": "TODO +2", "range": "TODO", "energy": "TODO",
             "arrows": "↑ ↑ ↑", "segment_kj": [0, 0, 0]},
        ],
        "report": {
            "title": f"{config.get('spot_name', 'Surf')} longboard report, "
                     f"{date.fromisoformat(day).strftime('%A %d %B')}",
            "size": f"{h6:.1f} m",
            "swell": f"{h6:.2f} m @ {t6:.0f} s {d6}",
            "wind": f"light {w6} early, turns {w12} by midday",
            "energy": f"~{power:.0f} kW/m",
            "extremes_line": "TODO: tide extremes",
            "sunrise": sunrise,
            "weather_line": f"{tmin:.0f}–{tmax:.0f}°C · rain chance up to {rain:.0f}%",
            "wind_line": "TODO: wind summary",
            "call": "TODO: write the call in plain words.",
        },
    }
    Path(args.out).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                              encoding="utf-8")
    print(f"wrote {args.out} for {day}: {h6:.1f} m @ {t6:.0f} s {d6}, "
          f"power ~{power:.0f} kW/m")
    print("TODO fields remain: score, call, outlook days 2-3, tides "
          "(example tide data copied, flagged example_tide)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
