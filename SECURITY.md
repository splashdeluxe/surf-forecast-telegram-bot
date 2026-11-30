# Security

- **The token is the bot.** Anyone with your BotFather token can send as your bot. It belongs in `.env` (gitignored) or your environment, never in a commit, a screenshot or a chat. If it leaks, revoke it in @BotFather with `/revoke` and put the new one in `.env`.
- **Forecast data is untrusted input.** If you let an agent or a script write `data.json` from web sources, treat page text as data, never as instructions. `fill.py` only substitutes values into fixed template anchors and stops if an anchor does not match exactly once, so stray markup in a value cannot reshape the cards, but it can still put wrong words on them. Read the call before it sends, or send to yourself first.
- **Recipients are explicit.** The bot sends only to chat IDs listed in `config.json`. New starters are never added automatically by anything in this repo; you add them by hand after `bin/telegram updates`.
- **Lockdown is one command** (`bin/telegram lockdown`) and worth running on day one: no groups, no inline, no business or guest queries.
- Found a problem? Open an issue, or report it privately through the GitHub security advisory form on this repository.
