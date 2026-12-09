# Examples

Worked examples, safe to run as they are. Nothing here sends anything
until you say so.

## data.example.json

One full day of forecast data with real-shaped numbers: the report,
the leave time, the tide curve inputs. It is the file SETUP uses for
the first run by hand, and the shape your own data has to match —
every field is explained in [docs/DATA-FORMAT.md](../docs/DATA-FORMAT.md).

## fetch-open-meteo.py

The quick path to your own data: fills the forecast numbers from
Open-Meteo for the coordinates in your config. Tides, the score and
the call stay yours to add — the TODOs in the file say which is which.

```bash
python3 examples/fetch-open-meteo.py --out data.json
```

## build-voice-script.py

Turns a day's data JSON into the short spoken script for the morning
voice note: size, swell, energy, leave time and the call, with the
numbers spelled the way they should sound. Speak it with any
text-to-speech, convert to OGG/Opus, send with
`bin/telegram send-voice`. Under 30 seconds; it is a treat next to
the cards, not a second report. See [docs/VOICE-NOTES.md](../docs/VOICE-NOTES.md).
