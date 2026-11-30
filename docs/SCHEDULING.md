# Scheduling

The bot is two runs a day. Both are one command once your data file exists:

```bash
python3 run_once.py data.json
```

## Plain cron

Build the data file a few minutes before each send. With the Open-Meteo starter fetcher:

```cron
50 6  * * *  cd /path/to/surf-forecast-telegram-bot && python3 examples/fetch-open-meteo.py --date $(date +\%F) --out data.json && python3 run_once.py data.json
25 21 * * *  cd /path/to/surf-forecast-telegram-bot && python3 examples/fetch-open-meteo.py --out data.json && python3 run_once.py data.json
```

The morning run sends today's card pair; the evening run sends tomorrow's. The starter fetcher leaves the judgment fields (score, call, leave time) as TODOs, and `fill.py` prints a warning naming every one. A cron-only setup still works, the cards just carry your TODOs until you fill them, so most people add the step below.

## With an AI agent

The original bot runs under an AI agent (Muse) on a schedule. The agent does the judgment step: it pulls the forecast and tide sources, weighs them against the spot notes and the surfer's cap, writes the score, the call and the leave time into the data file, then runs the same `run_once.py`. Nothing in this repo depends on a specific agent; the data format in [DATA-FORMAT.md](DATA-FORMAT.md) is the whole contract.

A minimal agent brief looks like this:

```text
Read config.json for the spot, the cap and the recipients.
Pull today's (morning run) or tomorrow's (evening run) forecast and tides.
Write data.json in the format of docs/DATA-FORMAT.md: real numbers only,
one consistent energy source, the call in plain words with a leave time.
Run: python3 run_once.py data.json
Report what was sent, to whom, and the one-line call.
```

## Locking the bot down

Once your recipients are in, close the doors with one command (Bot API 10.5):

```bash
bin/telegram lockdown
```

It sets the bot to private use: nobody can add it to groups, read-all privacy stays on, inline, business, guest and join-request queries are off. People join only by tapping Start, or through your owner invite link, `https://t.me/botinvite/<YourBotUsername>`, which lets you add up to 10 people at a time from your own Telegram.
