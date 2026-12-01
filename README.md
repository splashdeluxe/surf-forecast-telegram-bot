<p align="center">
  <img src="assets/banner.svg" alt="surf-forecast-telegram-bot. A daily surf forecast on two animated cards, delivered by your own Telegram bot." width="100%">
</p>

<h1 align="center">surf-forecast-telegram-bot</h1>

<p align="center">
  <img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT">
  <img src="https://img.shields.io/badge/Telegram-Bot%20API%2010.5-26A5E4" alt="Telegram Bot API 10.5">
  <img src="https://img.shields.io/badge/Python-3.10+-green" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Node-18+-green" alt="Node 18+">
  <a href="https://github.com/splashdeluxe/surf-forecast-telegram-bot/stargazers"><img src="https://img.shields.io/github/stars/splashdeluxe/surf-forecast-telegram-bot?style=flat" alt="GitHub stars"></a>
</p>

<p align="center">
A surf forecast that arrives like a postcard, not a weather app. Every morning and evening, your own Telegram bot sends two animated cards: the swell, the wind, the tide curve, an energy read against your personal cap, and one plain call with a leave time. Built for one longboard spot in Bali, written so any spot can use it.
</p>

<p align="center">⭐ <strong>If this bot gets you in the water more often, a star helps the next surfer find it.</strong></p>

<p align="center">
<a href="#quick-start">Quick start</a> · <a href="SETUP.md">Setup guide</a> · <a href="docs/DATA-FORMAT.md">Data format</a> · <a href="examples/data.example.json">Example data</a> · <a href="docs/SCHEDULING.md">Scheduling</a> · <a href="PRIVACY.md">Privacy</a> · <a href="#support">Support</a> · <a href="https://github.com/splashdeluxe/surf-forecast-telegram-bot/issues">Issues</a> · <a href="https://github.com/splashdeluxe/surf-forecast-telegram-bot/pulls">Pull requests</a>
</p>

---

<p align="center">
  <img src="assets/example-card-a.png" alt="Card A: hero size, hour strip, swell, wind, energy and sun tiles" width="420">
  <img src="assets/example-card-b.png" alt="Card B: tide curve, leave pill, the call, and a three-day outlook" width="420">
</p>

<p align="center"><em>The two cards, filled with the worked example day from <a href="examples/data.example.json">examples/</a>. In the chat they move: the clouds drift and the sea rolls.</em></p>

## Scan and start

<p align="center">
  <img src="assets/bot-qr.png" alt="QR code that opens Marina's Surf Forecast bot in Telegram" width="240">
</p>

<p align="center">
This is the original bot, live: <strong>Marina's Surf Forecast</strong> for Batu Bolong, Canggu.<br>
Scan, tap Start, and you are on the list: the next forecast, 06:55 or 21:30 Bali time, comes to you, animated cards and the morning radio voice note included.
</p>

Want the same for your own spot, with your own bot? That takes about 20 minutes with the [Setup guide](SETUP.md). It runs free with Muse: join at [muse.ai/join](https://muse.ai/join) and redeem the code **PDW4CV** within 48 hours for 1 billion free tokens, then open this repo with Muse and say "Read SETUP.md and set this up with me."

No agent? The repo runs fine without one: a free Open-Meteo fetcher fills the numbers and you write the three judgment lines yourself. [SETUP.md](SETUP.md) covers both paths.

## What this is

A small, readable system, not a platform: two HTML card templates, a fill script, two renderers, a Telegram sender, and one JSON file per day. It runs on a laptop, a home server or a small VPS. No database, no account with us, no build step beyond installing Chromium for the renderer.

**Core capabilities:**

- **Two cards, one decision** - Card A is the day at a glance (hero size, hour strip, swell, wind, energy, sun). Card B is the plan (tide curve with the extremes marked, a leave-time pill, the call, a three-day outlook).
- **Animated by default** - The cards are living HTML. The sender delivers them as seamless looping animations, so the sea moves in the chat. Still photos, live Telegram widgets and a plain-text report are built-in fallbacks, in that order.
- **An energy cap that is yours** - One number says whether the day is too much for your board at your spot. Under it, mint. Over it, the outlook turns amber. Set it once, in whatever unit your forecast source uses.
- **The call, in plain words** - Not "conditions are moderate". A decision: which session, what time, when to leave, what ends it. Written by you or your agent from the same numbers.
- **Private by construction** - Your token, your machine, your recipient list. One command locks the bot down (no groups, no inline, no drive-by joins), and people get in only by tapping Start or through your owner invite link.
- **Extras when you want them** - A spoken voice note of the morning call, and a Mini App dashboard that opens the cards full-screen from the bot profile.

## Quick start

```
1. Talk to @BotFather in Telegram, /newbot, keep the token.
2. git clone https://github.com/splashdeluxe/surf-forecast-telegram-bot
3. cp .env.example .env and paste the token. cp config.example.json config.json and set your spot.
4. Have each recipient tap Start on the bot, run bin/telegram updates, put their chat IDs in config.json.
5. python3 run_once.py examples/data.example.json --dry-run, look at out/, then run it without --dry-run.
```

What this gives you:

- **A working bot in about 20 minutes** - The worked example day sends to your recipients as animated cards on the first live run.
- **Your spot from day two** - The Open-Meteo starter fetcher fills tomorrow's numbers for your coordinates; tides and the judgment lines are the only manual part, and both are documented.
- **A routine, not a chore** - Two cron lines or one agent schedule, and the forecast just arrives.

## How it works

```
forecast + tide sources ──► data.json ──► fill.py ──► card-a.html, card-b.html, report.txt
                                                        │
                              render-card.mjs (PNG) ────┤
                              render-anim.mjs (MP4) ────┤
                                                        ▼
                              bin/telegram ──► your recipients, with the cam button under card B
```

- `widget/fill.py` swaps the day's values into the templates and redraws the tide curve from 24 hourly heights. Every swap is anchor-checked: a value that does not fit stops the run instead of shipping a broken card.
- The renderers are plain Node scripts driving headless Chromium. The animation renderer records the cards' own CSS motion and boomerangs it into a seamless loop.
- `bin/telegram` is a dependency-free Python client for the Bot API: send text, photos, animations, voice notes and widgets, read updates, set the bot's name and descriptions, and lock it down.
- `run_once.py` chains it all: fill, render once, send to every recipient in `config.json`.

## Delivery modes

Set `"mode"` under `send` in `config.json`, or pass `--mode`:

- **animation** (default): looping MP4 cards. Works for every bot, everywhere.
- **photo**: still PNG cards, for slow connections or quiet chats.
- **widget**: live Telegram widgets (Bot API 10.4). Telegram currently gates these for most bots; the chain falls back to photo, then animation, then text, and picks widgets up automatically if the gate opens.
- **text**: the plain report only.

## Live cam

Every spot has that one cam you check before you wax the board. Put its link in `config.json` as `cam_url` and card B arrives with a 🎥 Live cam button straight to it, so the forecast and the look at the water sit in the same message. No cam at your spot? Leave it empty and the button simply does not appear.

## The morning voice note

Some mornings you want to hear the surf, not read it. `examples/build-voice-script.py` turns the day's report into a short spoken script: the size, the swell, the energy, the leave time and the call, in that order. Speak it with any text-to-speech voice you like, save it as OGG/Opus, and `bin/telegram send-voice` drops it into the chat right after the cards. Ours goes out as a tiny beach radio station, station ident and all. Yours can sound however your mornings sound.

## Data

One JSON file per day, one worked example with real numbers, every field explained in [docs/DATA-FORMAT.md](docs/DATA-FORMAT.md), including the honest part: energy has no universal unit, so pick one source and set your cap in it.

## Support

This bot is free and stays free. If it earns a place in your mornings:

- ⭐ Star the repo, it is how other surfers find it.
- ☕ [Buy me a coffee](https://ko-fi.com/nils_effmert) if it saved you a forecast subscription. Never expected, always appreciated.

Bugs and ideas: [issues](https://github.com/splashdeluxe/surf-forecast-telegram-bot/issues). Ports to other forecast sources and other card designs are welcome pull requests.

## License

MIT. See [LICENSE](LICENSE). Take it, fork it, run a bot for your home break.
