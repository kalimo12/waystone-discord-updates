# Waystone Discord announcer

Posts every new Waystone file from CurseForge to the #📢-updates channel of the
"Kalimo WoW Forever Addons" Discord server, with the changelog (English and German).

- Runs on GitHub Actions every 15 minutes, no own server or computer needed.
- Secret `DISCORD_WEBHOOK`: the webhook URL of #📢-updates ("Waystone Updates").
- Optional secret `CF_API_KEY`: a CurseForge API key, for the full changelog text.
  Without it the post links to the changelog on CurseForge.
- `state.json` remembers the last announced file, so nothing is posted twice.
- "Run workflow" on the Actions tab checks immediately.
