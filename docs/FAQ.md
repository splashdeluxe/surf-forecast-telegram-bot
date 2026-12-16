# Frequently asked questions

Short answers to the questions most people ask when they first set up this bot. For setup, see [SETUP.md](../SETUP.md); for failures and error messages, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## Which spot should I choose?

Pick the spot you actually surf, not the most famous one nearby. The forecast, the wave-height and wind thresholds and the cam all come from that spot's configuration, so a nearby spot with a different swell exposure will give you a different — and for you, wrong — answer. Start with the example configuration in `config.example.json` and change only the spot, the location and the cam URL.

## Do I need a webcam for my spot?

No. The cam is optional. If you leave `cam_url` empty, the bot sends the two forecast cards without a cam snapshot. The cards still show the wave height, wind, swell, tide and the board call. Add a cam later once you know the forecast itself is working.

## How often does the bot send a forecast?

The bot sends its daily forecast at 06:10 local time (Europe/Berlin in the example configuration), with an optional second send at 16:10. The schedule is configured in the workflow, not in the bot code, so change the cron times in `.github/workflows/daily.yml` if you want different times.

## What is a voice note, and do I need it?

A voice note is an optional short spoken summary of the forecast, generated with Kokoro TTS and sent as a Telegram voice message. You do not need it to use the bot: if `VOICE_ENABLED` is not set, or the TTS step fails, the bot still sends the forecast cards. Turn it on only after the cards are working.

## Does the bot cost anything to run?

The forecast data comes from Open-Meteo, which is free, and the bot runs on GitHub Actions, which is free for public repositories within its usual limits. The voice note is the only part that can cost money: it runs on a Hugging Face Space, which is a paid add-on, so leave it off if you do not want that cost.

## Can I run the bot for more than one spot?

Not with a single configuration. One bot instance serves one spot, because the thresholds, the cam and the chat IDs are all per-spot. To cover a second spot, set up a second copy of the repository with its own configuration and its own bot token.

## How do I test a change without sending a forecast to everyone?

Run the bot in dry-run mode first. Dry-run writes the forecast and the cards locally instead of sending them to Telegram, so you can check the output before anyone receives it. See SETUP.md for the dry-run commands. Only send a real test message once the dry-run output looks right.
