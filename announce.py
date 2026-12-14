#!/usr/bin/env python3
"""Post new Waystone files from CurseForge to the Discord #updates channel.

Runs on GitHub Actions. Needs the repository secret DISCORD_WEBHOOK.
Optional secret CF_API_KEY (CurseForge API key) gives the full changelog.
Only the Python standard library is used.
"""
import html, json, os, re, sys, urllib.request

PROJECT_ID = 1744819
SLUG = "waystone-forever-bis"
PAGE = f"https://www.curseforge.com/wow/addons/{SLUG}"
WIDGET = f"https://api.cfwidget.com/wow/addons/{SLUG}"
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")
UA = {"User-Agent": "Mozilla/5.0 (Waystone Discord announcer; +https://discord.gg/C7a5EXKqH8)"}
GOLD = 0xD6B776
LINKS = ("⬇️ **[Download on CurseForge](" + PAGE + ")**  ·  "
         "🐞 **[Bugs & Feedback](https://discord.gg/C7a5EXKqH8)**  ·  "
         "☕ **[Support](https://buymeacoffee.com/kalimo)**")


def get(url, headers=None, timeout=30):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def version_of(name):
    m = re.search(r"(\d+)[_.](\d+)[_.](\d+)(?:[_.](\d+))?", name or "")
    if not m:
        return name
    return ".".join(p for p in m.groups() if p is not None)


def html_to_md(text):
    """CurseForge returns the changelog as HTML; turn it into Discord markdown."""
    if not text:
        return ""
    t = text.replace("\r", "")
    t = re.sub(r"(?is)<(h[1-6])[^>]*>(.*?)</\1>", r"\n**\2**\n", t)
    t = re.sub(r"(?is)<(strong|b)>(.*?)</\1>", r"**\2**", t)
    t = re.sub(r"(?is)<(em|i)>(.*?)</\1>", r"*\2*", t)
    t = re.sub(r"(?is)<code>(.*?)</code>", r"`\1`", t)
    t = re.sub(r'(?is)<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', r"[\2](\1)", t)
    t = re.sub(r"(?is)<li[^>]*>", "\n- ", t)
    t = re.sub(r"(?is)<br\s*/?>|</p>|</li>|</ul>|</ol>|<p[^>]*>", "\n", t)
    t = re.sub(r"(?s)<[^>]+>", "", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    t = re.sub(r"\n\n(?=- )", "\n", t)
    return t.strip()


def changelog(file_id):
    key = os.environ.get("CF_API_KEY", "").strip()
    if key:
        try:
            data = json.loads(get(f"https://api.curseforge.com/v1/mods/{PROJECT_ID}/files/{file_id}/changelog",
                                  {"x-api-key": key, "Accept": "application/json"}))
            md = html_to_md(data.get("data"))
            if md:
                return md
        except Exception as e:  # noqa: BLE001
            print("CurseForge API changelog failed:", e)
    # Without a key: the changelog endpoint the CurseForge website uses.
    try:
        raw = get(f"https://www.curseforge.com/api/v1/mods/{PROJECT_ID}/files/{file_id}/change-log",
                  {"Accept": "application/json"})
        try:
            data = json.loads(raw)
            text = data
            if isinstance(text, dict) and "data" in text:
                text = text["data"]
            if isinstance(text, dict):
                text = text.get("changelogBody") or text.get("changelog") or text.get("changeLog") or ""
        except ValueError:
            text = raw
        md = html_to_md(text if isinstance(text, str) else "")
        if not md:
            print("CurseForge website changelog: no text, response starts with:", raw[:300].replace("\n", " "))
        if md:
            print("Changelog from CurseForge website API:", len(md), "characters")
            return md
    except Exception as e:  # noqa: BLE001
        print("CurseForge website changelog failed:", e)
    # Best effort: the public file page.
    try:
        page = get(f"{PAGE}/files/{file_id}")
        m = re.search(r'"changelog"\s*:\s*"((?:\\.|[^"\\])*)"', page)
        if m:
            md = html_to_md(json.loads('"' + m.group(1) + '"'))
            if md:
                return md
        m = re.search(r'(?is)<div[^>]+class="[^"]*changelog[^"]*"[^>]*>(.*?)</div>\s*</section>', page)
        if m:
            return html_to_md(m.group(1))
    except Exception as e:  # noqa: BLE001
        print("File page changelog failed:", e)
    return ""


def split_languages(md):
    """Our changelogs hold an English and a German part."""
    m = re.search(r"(?im)^\s*\**\s*(deutsch|german)\s*\**\s*$", md)
    if not m:
        return md, ""
    en, de = md[:m.start()], md[m.end():]
    en = re.sub(r"(?im)^\s*\**\s*english\s*\**\s*$", "", en)
    en = re.sub(r"(?im)^\s*#*\s*\**\s*waystone [^\n]*$", "", en, count=1)
    return en.strip(), de.strip()


def clip(text, limit, more):
    if len(text) <= limit:
        return text
    cut = text[:limit - len(more) - 2]
    cut = cut[:cut.rfind("\n")] if "\n" in cut else cut
    return cut.rstrip() + "\n" + more


def build_payload(f, thumb):
    version = version_of(f.get("display") or f.get("name"))
    url = f"{PAGE}/files/{f['id']}"
    md = ""
    local = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"changelog_{version}.md")
    if os.path.exists(local) and not os.environ.get("SKIP_LOCAL"):  # a changelog placed in this repository wins
        with open(local, encoding="utf-8") as fh:
            md = fh.read().strip()
    if not md:
        md = changelog(f["id"])
    en, de = split_languages(md)
    more_en = f"*… [full changelog]({url})*"
    more_de = f"*… [vollständiger Changelog]({url})*"
    embeds = []
    head = {"title": f"🧭 Waystone {version} is out! · ist da!", "url": url, "color": GOLD}
    if thumb:
        head["thumbnail"] = {"url": thumb}
    if en:
        # Discord: 4096 characters per embed, 6000 for the whole message.
        head["description"] = "**EN**\n" + clip(en, 2600, more_en)
        embeds.append(head)
        if de:
            embeds.append({"description": "**DE**\n" + clip(de, 2600, more_de), "color": GOLD})
    else:
        head["description"] = (f"A new version is available. **[See what's new]({url})**\n"
                               f"Eine neue Version ist da. **[Alle Neuerungen ansehen]({url})**")
        embeds.append(head)
    embeds[-1]["fields"] = [{"name": "​", "value": LINKS, "inline": False}]
    up = (f.get("uploaded_at") or "")[:19]
    if up:
        embeds[-1]["timestamp"] = up + "Z"
    embeds[-1]["footer"] = {"text": "CurseForge · Waystone – Forever Best in Slot + Enchants"}
    return {"username": "Waystone Updates", "avatar_url": thumb or None,
            "embeds": embeds, "allowed_mentions": {"parse": []}}


def post(webhook, payload):
    data = json.dumps({k: v for k, v in payload.items() if v is not None}).encode()
    req = urllib.request.Request(webhook, data=data, method="POST",
                                 headers={**UA, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print("Discord:", r.status)


def main():
    webhook = os.environ.get("DISCORD_WEBHOOK", "").strip()
    dry = "--dry-run" in sys.argv or os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")
    if not webhook and not dry:
        sys.exit("Secret DISCORD_WEBHOOK is missing.")
    with open(STATE, encoding="utf-8") as fh:
        state = json.load(fh)
    last = int(state.get("last_file_id", 0))
    # Two sources: CurseForge's own site API (immediate) and CFWidget
    # (cached for a while). The newest files of both are merged.
    found, thumb = {}, None
    try:
        widget = json.loads(get(WIDGET))
        thumb = widget.get("thumbnail")
        for f in widget.get("files", []):
            if str(f.get("type", "release")).lower() in ("release", "r", "1"):
                found[int(f["id"])] = f
        print("CFWidget newest:", max(found) if found else None)
    except Exception as e:  # noqa: BLE001
        print("CFWidget failed:", e)
    try:
        site = json.loads(get(f"https://www.curseforge.com/api/v1/mods/{PROJECT_ID}/files?pageIndex=0&pageSize=10&sort=dateCreated&sortDescending=true",
                              {"Accept": "application/json"}))
        n = 0
        for f in site.get("data", []):
            if int(f.get("releaseType", 1)) == 1:
                found.setdefault(int(f["id"]), {"id": int(f["id"]), "display": f.get("displayName") or f.get("fileName"),
                                                "name": f.get("fileName"), "uploaded_at": f.get("dateCreated")})
                n += 1
        print("CurseForge site API files:", n)
    except Exception as e:  # noqa: BLE001
        print("CurseForge site API failed:", e)
    force = os.environ.get("FORCE_FILE_ID", "").strip()
    if force.isdigit():
        last = min(last, int(force) - 1)
    files = sorted((f for i, f in found.items() if i > last), key=lambda f: int(f["id"]))
    if not files:
        print("Nothing new. Last announced file:", last)
        return
    for f in files[-3:]:  # never flood the channel
        payload = build_payload(f, thumb)
        if dry:
            print(json.dumps(payload, ensure_ascii=False, indent=1))
        else:
            post(webhook, payload)
        state["last_file_id"] = int(f["id"])
        state["last_version"] = version_of(f.get("display") or f.get("name"))
    if not dry:
        with open(STATE, "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=1)
            fh.write("\n")


if __name__ == "__main__":
    main()
