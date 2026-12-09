# Troubleshooting

The failures seen in practice, in the order they usually happen.
SETUP.md covers the happy path; this page is for when it is not happy.

## The bot does not answer at all

- The token in `.env` is wrong or has stray whitespace. BotFather's
  token is the whole line it sent you; re-copy it, restart the run.
- The recipient never tapped **Start** in the bot chat. Telegram bots
  cannot message someone who has not started them; SETUP step 3 exists
  for this.

## `bin/telegram updates` shows nobody

- Each person must open the bot and tap **Start** first; updates only
  lists people who did. If someone started the bot before you ran the
  command and nothing shows, they may have started a different bot:
  check the username against the one BotFather gave you.

## The cards render but nothing sends

- Run the dry run first: `python3 run_once.py examples/data.example.json --dry-run`
  renders and sends nothing. If the dry run fails, the error is in
  rendering, not in Telegram.
- Chromium missing: card rendering needs a headless Chromium
  (`npx playwright install chromium`, or set `CHROME_BIN`).
- The PNG step worked but the send failed: that is the token or the
  chat ID. The IDs in `config.json` must be the numeric `chat_id`
  values from `bin/telegram updates`, not usernames.

## No animation in the cards

- Animation needs `ffmpeg`. Without it the bot sends the still cards;
  that is deliberate, not a bug.

## Nothing arrives in the morning

- The computer was asleep at send time. The bot is two cron lines, not
  a cloud service: the machine in SETUP step 6 has to be awake when
  they fire. A small always-on box or VPS is the usual fix.
- Check the cron lines point at the repo path you actually cloned to.

## The widget mode never engages

- Telegram has not opened `sendWidget` to general bots. `run_once.py
  --mode widget` tries it and falls back to photo, animation, then
  text, in that order. The fallback chain engaging is normal.
