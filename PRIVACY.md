# Privacy

This bot runs on your own computer, under your own Telegram bot token.

- **No server of ours exists.** Nothing in this repo phones home. The only network calls are to Telegram's Bot API, to your forecast and tide sources, and to your static host if you use the Mini App.
- **What the bot stores**: your config file (spot, recipients' chat IDs, which Telegram itself assigns), and the forecast files you generate. Chat IDs live in `config.json`, which is gitignored, and never leave your machine except as the destination of messages you send.
- **What Telegram sees**: the messages you send through the Bot API, under Telegram's own terms for bots. Bots cannot read a private chat they were not sent messages in; `bin/telegram lockdown` keeps it that way.
- **Forecast sources** see your spot's coordinates, which is the point of asking them for a forecast.
- If you run the judgment step with an AI agent, your data file goes to that agent's provider under your own account and settings. The repo works without one.

Fork it, read it, change it. It is 4 small programs and two HTML templates; there is nowhere for anything to hide.
