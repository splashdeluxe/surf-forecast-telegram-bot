# Setup

About 20 minutes, start to first forecast in your own Telegram.

## What you need

- A Telegram account.
- Python 3.10 or newer, Node 18 or newer, and `ffmpeg` (only for animation mode).
- A headless Chromium for rendering: `npx playwright install chromium` covers it, or set `CHROME_BIN` to any Chromium binary.
- A computer that is awake at send time: a laptop, a home server, a small VPS.

## 1. Create the bot

1. In Telegram, open @BotFather, send `/newbot`, pick a name and a username.
2. BotFather replies with a token. Keep it out of chats and repos.
3. Optional: send `/setuserpic` to BotFather and use `assets/avatar.png`, and `/setdescription` with a line about your spot.

## 2. Configure

```bash
git clone https://github.com/splashdeluxe/surf-forecast-telegram-bot
cd surf-forecast-telegram-bot
cp .env.example .env            # paste the token in
cp config.example.json config.json
```

Edit `config.json`: your spot name, coordinates, timezone, energy cap, cam link if you have one. Leave the recipients list for the next step.

## 3. Find the chat IDs

1. Each person who should get the forecast opens your bot in Telegram and taps **Start**.
2. Run `bin/telegram updates`. Each starter appears with their `chat_id`.
3. Put the IDs into `config.json` under `recipients`, with a name for your own logs.
4. Run `bin/telegram lockdown` so nobody else can pull the bot into groups.

## 4. First run, by hand

```bash
python3 widget/fill.py examples/data.example.json --out out
node widget/render-card.mjs out/card-a.html out/card-a.png
```

Open the PNG: that is the card design with the worked-example day in it. Then a full dry run and a live one:

```bash
python3 run_once.py examples/data.example.json --dry-run   # renders, sends nothing
python3 run_once.py examples/data.example.json             # sends to your recipients
```

## 5. Your own data

- Quick path: `python3 examples/fetch-open-meteo.py --out data.json` fills the numbers from Open-Meteo for your coordinates. You add tides, the score and the call (the TODOs in the file, and [docs/DATA-FORMAT.md](docs/DATA-FORMAT.md), explain each one).
- Agent path: give the data format to your AI agent with a short brief. [docs/SCHEDULING.md](docs/SCHEDULING.md) has the brief the original bot runs on.

## 6. Schedule it

Two cron lines, morning and evening, are in [docs/SCHEDULING.md](docs/SCHEDULING.md).

## 7. Optional extras

- **Voice note**: `examples/build-voice-script.py data.json` writes a spoken version. Speak it with any text-to-speech, convert to OGG/Opus, send with `bin/telegram send-voice <chat_id> voice.ogg`.
- **Mini App**: host the filled cards behind the shell in `webapp/` on any HTTPS static host and send the dashboard button. Steps in [webapp/README.md](webapp/README.md).
- **Live widgets**: if Telegram opens `sendWidget` to your bot, `--mode widget` in `run_once.py` uses it, with photo, animation and text as the fallback chain.
