# Data format

One JSON file describes one day at one spot. `widget/fill.py` turns it into the two cards and a plain-text report. `examples/data.example.json` is a full worked example with real numbers; this page explains the fields.

## The split that matters

Fields come in two kinds:

- **Mechanical**: numbers a forecast API gives you directly. Wave height, period, wind, sun times, tide heights. `examples/fetch-open-meteo.py` fills these from Open-Meteo for free, no API key.
- **Judgment**: the score, the call, the leave time. A human or an AI agent reads the numbers, the spot and the surfer, and writes three short things. This is deliberate. A forecast bot that only republishes API numbers is a weather app; the call is the product.

## Fields

| Field | What it is |
| --- | --- |
| `spot_name` | Shown on card A. Falls back to `config.json`. |
| `cam_url` | Live-cam link, used by the in-card button and the report. Falls back to `config.json`. |
| `date_label` | The day the forecast is for, as it should read: "Monday 23 November". |
| `day_range_label` | Subline under the hero size: "0.9–1.8 m · SW swell easing through the day". |
| `hero_size` | The one big number on card A, usually the early-morning size. |
| `score`, `score_word` | "3/5" and the two-word verdict under it, "Mellow dawn". |
| `hours` | Exactly 5 entries: `time`, `icon` (🌊, 🌅 at sunset), `size`, `wind` (km/h, number). |
| `swell` | `value` like "1.35 m @ 14 s", `note` one plain sentence. |
| `wind` | `value` like "Light ENE early", `note` one plain sentence. |
| `energy` | `value` display string, `note` against the cap, `bar_pct` 0–100. See energy below. |
| `sun` | `value` "05:48 – 18:22", `note` temperature and rain in one line. |
| `tide_hourly` | Exactly 24 heights in metres, 00:00 to 23:00. Card B draws the curve from these. |
| `tide_extremes` | The day's highs and lows: `time`, `label` ("1.9 m"), `height` (number), `minutes` (minutes after midnight). |
| `example_tide` | Set `true` while tide data is placeholder. `fill.py` warns loudly whenever it is set. Leave it out for real data. |
| `leave_time` | "05:15". The pill on card B reads "Leave the villa ~05:15". Change the wording in the template if your run starts somewhere else. |
| `push_label` | What the leave time is for: "mid-tide push ~06:00, rising tide". |
| `call` | The paragraph on card B. Two to five sentences, plain words, the decision and the reasoning. |
| `outlook` | Exactly 3 days: `day`, `range`, `energy`, `arrows` (three wind arrows pointing where the wind blows TO, at 06/12/18), `segment_kj` (energy at 06/12/18, coloured against the cap: mint under 60% of cap, deep green under cap, amber over). |
| `report` | The plain-text fallback fields: `title`, `size`, `swell`, `wind`, `energy`, `extremes_line`, `sunrise`, `weather_line`, `wind_line`, `call`. Same facts, typed for a chat message. |

## Energy, honestly

There is no universal surf energy unit. The original bot uses Surfline's power figure in kJ with a personal cap of 500: over the cap is too much for a longboard at that spot, and the outlook segments turn amber. The Open-Meteo example fetcher uses the textbook wave-power estimate, 0.49 · H² · T, in kW per metre of crest. Both are fine. Pick one source, set `energy_cap` in `config.json` in that source's unit, and never mix two sources in one card: a number is only meaningful against its own cap.

## Tides

Open-Meteo has no tide model. Working sources:

- **surf-forecast.com** spot pages publish tide tables and hourly heights.
- **Stormglass** and **WorldTides** offer tide APIs with free tiers.
- Your local hydrographic office, if it publishes tables.

Hourly heights are all the card needs; the extremes are read off the same curve.

## Times and units

Everything is spot-local time, metres, km/h, °C. The templates were tuned for a longboard spot; the score and the cap are yours to define for your spot and your board.
