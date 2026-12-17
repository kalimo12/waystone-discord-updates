#!/usr/bin/env python3
"""Post new files of Kalimo's addons from CurseForge to the Discord #updates channel.

Runs on GitHub Actions. Needs the repository secret DISCORD_WEBHOOK.
Optional secret CF_API_KEY (CurseForge API key) gives the full changelog.
Only the Python standard library is used.
"""
import html, json, os, re, sys, urllib.request

# All of Kalimo's addons on CurseForge. "baseline" is the newest file that
# was already public before an addon was added here, so old versions are
# never announced.
PROJECTS = [
    {"key": "waystone", "id": 1744819, "slug": "waystone-forever-bis", "emoji": "🧭",
     "name": "Waystone", "full": "Waystone – Forever Best in Slot + Enchants", "baseline": 10289438},
    {"key": "hawkstring", "id": 1853681, "slug": "hawkstring-auto-shot-swing-timer-for-hunters", "emoji": "🏹",
     "name": "Hawkstring", "full": "Hawkstring – Auto Shot & Swing Timer for Hunters", "baseline": 10215770},
    {"key": "shadowblades", "id": 1807854, "slug": "shadowblades-hud", "emoji": "🗡️",
     "name": "ShadowBlades HUD", "full": "ShadowBlades HUD – Rogue Energy & Combo Points", "baseline": 10243145},
    {"key": "threat", "id": 1768719, "slug": "kalimo-threat", "emoji": "🛡️",
     "name": "Classic Threat Reworked", "full": "Classic Threat Reworked", "baseline": 9341726},
]
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")
UA = {"User-Agent": "Mozilla/5.0 (Kalimo addon Discord announcer; +https://discord.gg/C7a5EXKqH8)"}
# Individual accent colors, using the existing CurseForge project artwork.
COLORS = {
    "waystone": 0xD6B776,
    "hawkstring": 0x78A56A,
    "shadowblades": 0x9370C2,
    "threat": 0xC45A50,
}



def page(p):
    return f"https://www.curseforge.com/wow/addons/{p['slug']}"


def links(url):
    return ("⬇️ [Download](" + url + ") · "
            "🐞 [Discord](https://discord.gg/C7a5EXKqH8) · "
            "☕ [Support](https://buymeacoffee.com/kalimo)")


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


def changelog(p, file_id):
    key = os.environ.get("CF_API_KEY", "").strip()
    if key:
        try:
            data = json.loads(get(f"https://api.curseforge.com/v1/mods/{p['id']}/files/{file_id}/changelog",
                                  {"x-api-key": key, "Accept": "application/json"}))
            md = html_to_md(data.get("data"))
            if md:
                return md
        except Exception as e:  # noqa: BLE001
            print("CurseForge API changelog failed:", e)
    # Without a key: the changelog endpoint the CurseForge website uses.
    try:
        raw = get(f"https://www.curseforge.com/api/v1/mods/{p['id']}/files/{file_id}/change-log",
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
        html_page = get(f"{page(p)}/files/{file_id}")
        m = re.search(r'"changelog"\s*:\s*"((?:\\.|[^"\\])*)"', html_page)
        if m:
            md = html_to_md(json.loads('"' + m.group(1) + '"'))
            if md:
                return md
        m = re.search(r'(?is)<div[^>]+class="[^"]*changelog[^"]*"[^>]*>(.*?)</div>\s*</section>', html_page)
        if m:
            return html_to_md(m.group(1))
    except Exception as e:  # noqa: BLE001
        print("File page changelog failed:", e)
    return ""


# Accept plain text, HTML-converted bold headings and common Markdown headings.
LANGUAGE = re.compile(
    r"(?im)^[ \t]*(?:#{1,6}[ \t]+)?(?:🇬🇧|🇺🇸|🇩🇪)?[ \t]*"
    r"[*_]*(english|german|deutsch|en|de)[*_]*[ \t]*:?[ \t]*$"
)


def split_languages(md):
    """Handle both EN-first and DE-first releases, including single-language posts."""
    markers = list(LANGUAGE.finditer(md))
    if not markers:
        return md.strip(), "", ""
    parts = {"en": [], "de": []}
    prefix = md[:markers[0].start()].strip()
    for i, marker in enumerate(markers):
        lang = "de" if marker.group(1).lower() in ("german", "deutsch", "de") else "en"
        end = markers[i + 1].start() if i + 1 < len(markers) else len(md)
        body = md[marker.end():end].strip()
        if body:
            parts[lang].append(body)
    return "\n\n".join(parts["en"]), "\n\n".join(parts["de"]), prefix


# Section labels are visual formatting only, never inferred release contents.
SECTION_ICONS = [
    (r"dungeon|raid|beute|loot|boss", "⚔️"),
    (r"pre[- ]?bis|leveling|stufenplan|quest|wegweiser|map|karte|navigation", "🧭"),
    (r"simulation|equipment|ausrüstung|gear|vergleich", "⚙️"),
    (r"consumable|verbrauchsgüter", "🧪"),
    (r"qualität|quality|reliability|performance|stabil|fix|bug", "🛠️"),
    (r"feature|neuerung|new|added", "✨"),
    (r"interface|display|anzeige|design|ui|hud", "🎨"),
]


def format_sections(md):
    """Give existing section headings a consistent hierarchy; leave bullets intact."""
    lines = md.strip().splitlines()
    result = []
    fenced = False
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            fenced = not fenced
        following = next((x.strip() for x in lines[i+1:] if x.strip()), "")
        explicit = re.match(r"^#{1,6}\s+(.+)$", stripped)
        bold = re.fullmatch(r"\*\*(.+)\*\*", stripped)
        label = (explicit or bold).group(1).strip() if explicit or bold else stripped.rstrip(":")
        icon = next((emoji for pattern, emoji in SECTION_ICONS if re.search(pattern, label, re.I)), None)
        plain_heading = (icon and len(label) <= 68 and not label.endswith((".", "!", "?"))
                         and not stripped.startswith(("-", "*", ">", "`", "•"))
                         and re.match(r"^(?:[-*+] |• |\d+[.)] )", following))
        if not fenced and label and len(label) <= 100 and (explicit or bold or plain_heading):
            if result and result[-1] != "":
                result.append("")
            result.append(f"**{icon + ' ' if icon and not any(c in label for _, c in SECTION_ICONS) else ''}{label}**")
        else:
            result.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(result)).strip()


def units(text):
    # Conservative counting for Discord's character limits, including emoji.
    return len(text.encode("utf-16-le")) // 2


def clip(text, limit, more):
    if units(text) <= limit:
        return text
    budget = max(0, limit - units(more) - 2)
    kept = []
    used = 0
    for line in text.splitlines():
        size = units(line) + (1 if kept else 0)
        if used + size > budget:
            break
        kept.append(line)
        used += size
    # Avoid a dangling section header or an unclosed fenced code block.
    while kept and (not kept[-1].strip() or re.fullmatch(r"\*\*.+\*\*", kept[-1].strip())):
        kept.pop()
    fences = [i for i, line in enumerate(kept) if line.lstrip().startswith(("```", "~~~"))]
    if len(fences) % 2:
        kept = kept[:fences[-1]]
    body = "\n".join(kept).rstrip()
    return (body + "\n\n" if body else "") + more


def description_budgets(texts, budget):
    """Share the message budget fairly, giving unused space to the longer language."""
    sizes = [min(4096, units(t)) for t in texts]
    if sum(sizes) <= budget:
        return sizes
    if len(sizes) == 1:
        return [min(sizes[0], budget)]
    a = min(sizes[0], budget // 2)
    b = min(sizes[1], budget - a)
    a = min(sizes[0], budget - b)
    return [a, b]


def build_payload(p, f, thumb):
    version = version_of(f.get("display") or f.get("name"))
    url = f"{page(p)}/files/{f['id']}"
    md = ""
    here = os.path.dirname(os.path.abspath(__file__))
    names = [f"changelog_{p['key']}_{version}.md"] + ([f"changelog_{version}.md"] if p["key"] == "waystone" else [])
    for name in names:  # a changelog placed in this repository wins
        local = os.path.join(here, name)
        if os.path.exists(local) and not os.environ.get("SKIP_LOCAL"):
            with open(local, encoding="utf-8") as fh:
                md = fh.read().strip()
            break
    if not md:
        md = changelog(p, f["id"])
    en, de, prefix = split_languages(md)
    color = COLORS.get(p["key"], COLORS["waystone"])
    head = {
        "title": f"{p['emoji']} {p['name']} · v{version}"[:256],
        "url": url,
        "color": color,
        "description": "**New release · Neues Update**",
    }
    if thumb:
        head["thumbnail"] = {"url": thumb}
    embeds = [head]
    bodies = []
    for language, body in (("en", en), ("de", de)):
        if not body:
            continue
        label = "🇬🇧 English" if language == "en" else "🇩🇪 Deutsch"
        more = (f"*… [Read the full changelog]({url})*" if language == "en"
                else f"*… [Vollständigen Changelog lesen]({url})*")
        if not LANGUAGE.search(md):
            label = "📋  Changelog"
        # Shared preamble (e.g. changes since a previous version) is preserved once.
        text = format_sections(body)
        embeds.append({"title": label, "color": color})
        bodies.append((text, more))
    if bodies and prefix:
        # The exact release title already appears above. Keep any other preamble.
        title_line, _, remainder = prefix.partition("\n")
        if (p["name"].lower() in title_line.lower() and version in title_line
                and f.get("uploaded_at")):
            prefix = remainder.strip()
        if prefix:
            head["description"] += "\n" + clip(prefix, 300, f"[Changelog]({url})")
    if not bodies:
        head["description"] += (f"\n\n**[See what's new / Alle Neuerungen]({url})**")
    embeds[-1]["fields"] = [{"name": "Download & Community", "value": links(url), "inline": False}]
    up = (f.get("uploaded_at") or "")[:19]
    if up:
        embeds[-1]["timestamp"] = up + "Z"
    embeds[-1]["footer"] = {"text": "Kalimo · WoW Forever Addons"}
    # Discord counts titles, descriptions, footer and field text across all embeds.
    # Reserve a small margin rather than risk a 400 response on a live release.
    used = sum(units(e.get("title", "")) + units(e.get("description", ""))
               + units(e.get("footer", {}).get("text", ""))
               + sum(units(x["name"]) + units(x["value"]) for x in e.get("fields", []))
               for e in embeds)
    budgets = description_budgets([text for text, _ in bodies], max(0, 5980 - used))
    for embed, (text, more), limit in zip(embeds[1:], bodies, budgets):
        embed["description"] = clip(text, limit, more)
    return {"username": "Kalimo Addon Updates", "avatar_url": thumb or None,
            "embeds": embeds, "allowed_mentions": {"parse": []}}



def post(webhook, payload):
    data = json.dumps({k: v for k, v in payload.items() if v is not None}).encode()
    req = urllib.request.Request(webhook, data=data, method="POST",
                                 headers={**UA, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print("Discord:", r.status)


def newest_files(p):
    """Released files of one project: CurseForge's own site API (immediate)
    merged with CFWidget (cached for a while)."""
    found, thumb = {}, None
    try:
        widget = json.loads(get(f"https://api.cfwidget.com/wow/addons/{p['slug']}"))
        thumb = widget.get("thumbnail")
        for f in widget.get("files", []):
            if str(f.get("type", "release")).lower() in ("release", "r", "1"):
                found[int(f["id"])] = f
    except Exception as e:  # noqa: BLE001
        print(p["name"], "CFWidget failed:", e)
    try:
        site = json.loads(get(f"https://www.curseforge.com/api/v1/mods/{p['id']}/files?pageIndex=0&pageSize=10&sort=dateCreated&sortDescending=true",
                              {"Accept": "application/json"}))
        for f in site.get("data", []):
            if int(f.get("releaseType", 1)) == 1:
                found.setdefault(int(f["id"]), {"id": int(f["id"]), "display": f.get("displayName") or f.get("fileName"),
                                                "name": f.get("fileName"), "uploaded_at": f.get("dateCreated")})
    except Exception as e:  # noqa: BLE001
        print(p["name"], "CurseForge site API failed:", e)
    print(p["name"], "newest file:", max(found) if found else None)
    return found, thumb


def main():
    webhook = os.environ.get("DISCORD_WEBHOOK", "").strip()
    dry = "--dry-run" in sys.argv or os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")
    if not webhook and not dry:
        sys.exit("Secret DISCORD_WEBHOOK is missing.")
    with open(STATE, encoding="utf-8") as fh:
        state = json.load(fh)
    last_ids = state.setdefault("projects", {})
    # Older state files only knew Waystone.
    if "last_file_id" in state and "waystone" not in last_ids:
        last_ids["waystone"] = int(state["last_file_id"])
    force = os.environ.get("FORCE_FILE_ID", "").strip()
    changed = False
    for p in PROJECTS:
        last = int(last_ids.get(p["key"], p["baseline"]))
        found, thumb = newest_files(p)
        limit = last
        if force.isdigit() and int(force) in found:
            limit = min(limit, int(force) - 1)
        files = sorted((f for i, f in found.items() if i > limit), key=lambda f: int(f["id"]))
        for f in files[-3:]:  # never flood the channel
            payload = build_payload(p, f, thumb)
            if dry:
                print(json.dumps(payload, ensure_ascii=False, indent=1))
                continue
            post(webhook, payload)
            if int(f["id"]) > last:
                last_ids[p["key"]] = int(f["id"])
                last = int(f["id"])
                changed = True
    if changed:
        state.pop("last_file_id", None)
        state.pop("last_version", None)
        with open(STATE, "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=1)
            fh.write("\n")


if __name__ == "__main__":
    main()
