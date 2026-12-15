# Waystone Discord announcer

Posts every new file of Kalimo's addons (Waystone, Hawkstring, ShadowBlades HUD,
Classic Threat Reworked) from CurseForge to the #📢-updates channel of the
"Kalimo WoW Forever Addons" Discord server, with the changelog (English and German).

- Runs on GitHub Actions every 15 minutes, no own server or computer needed.
- Secret `DISCORD_WEBHOOK`: the webhook URL of #📢-updates ("Waystone Updates").
- Changelog: `changelog_<addon>_<version>.md` in this repository if present, otherwise the CurseForge API (optional secret `CF_API_KEY`) or the CurseForge file page; if none is readable, the post links to the changelog.
- `state.json` remembers the last announced file, so nothing is posted twice.
- "Run workflow" on the Actions tab checks immediately.
