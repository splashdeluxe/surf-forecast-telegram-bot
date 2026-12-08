# Contributing

Thanks for wanting to improve the bot. It is one person's working surf forecast, published so any spot can run it. Changes that make it more reliable, easier to set up for a new spot, or clearer to read are welcome.

## Before you start

- Open an issue first for anything bigger than a typo: say which part it touches (data format, a card template, a renderer, the sender) and what happens today.
- Ports to other forecast sources and new card designs are explicitly welcome (see the README). A new source needs a worked example day, filled from that source, before it can be reviewed.

## The shape of the repo

- `run_once.py` chains one full run: fill, render once, send to every recipient.
- `widget/fill.py` swaps the day's values into the card templates and redraws the tide curve. Every swap is anchor-checked: a value that does not fit stops the run instead of shipping a broken card. Keep that property.
- `widget/render-card.mjs` and `widget/render-anim.mjs` are plain Node scripts driving headless Chromium.
- `bin/telegram` is a dependency-free Python client for the Bot API. No new runtime dependencies without a strong reason in the pull request.
- `docs/DATA-FORMAT.md` is the contract for `data.json`. If you change a field, change the doc and `examples/data.example.json` in the same pull request.

## How to send a change

1. Branch, make the change, keep it to one topic per pull request.
2. Test with the worked example before you open it:

   ```
   python3 run_once.py examples/data.example.json --dry-run
   ```

   Look at `out/`: both cards and the report must render cleanly. Say in the pull request what you ran and what you checked.
3. No real data, ever: no real tokens, chat IDs, recipient names or forecast pulls from a private spot. Examples use the fictional worked day.

## What usually gets declined

- Changes that send anything without the fallback chain (widget -> photo -> animation -> text) intact.
- Card redesigns that only work for one spot's numbers. The templates have to survive a flat day and a huge day.
- Anything that needs an account with us. There is no us: the bot runs on the owner's machine, with the owner's token.
