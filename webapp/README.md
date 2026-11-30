# Mini App shell

`index.html` is a Telegram Mini App page that frames the two filled cards. It calls `Telegram.WebApp.ready()` and `expand()`, follows the user's Telegram theme, and sizes the frames to the cards.

To use it:

1. Fill the cards and copy them in: `python3 ../widget/fill.py ../examples/data.example.json --webapp .`
2. Put this folder on any static HTTPS host (Cloudflare Pages, GitHub Pages, Netlify, a $4 VPS with Caddy). Telegram requires HTTPS for Web Apps.
3. Hand out the button: `../bin/telegram send <chat_id> "Today's surf" --webapp-button "🏄 Open the surf dashboard|https://your-host.example"`, or set it as the bot's main app in @BotFather (`/setmenubutton`) so it lives on the bot profile.

The test deployment of the original bot runs on Cloudflare Pages. Nothing about the shell is Cloudflare-specific.
