"""Tells the Discord server about new articles and new mod versions. Run by GitHub itself (.github/workflows/announce.yml),
so no computer has to be on. Standard library only. Written by Claude Code for DaniAccess, 2026-12-23.

Articles: every <article id="..."> on the live News page. Mods: the GitHub releases of each project in progress.json that has
a "repo". What was already announced is kept in the file given as the first argument. Nothing is posted twice, and nothing is
marked as announced unless Discord accepted it. The very first run remembers the articles that are already up, silently."""
import datetime, html, json, os, re, sys, urllib.request

SITE = "https://fioraxena.github.io/DaniAccess/"
HERE = os.path.dirname(os.path.abspath(__file__))


def get(url, token=None):
    h = {"User-Agent": "site-announcer"}
    if token and url.startswith("https://api.github.com/"):
        h["Authorization"] = "Bearer " + token
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return r.read().decode("utf-8")


def post(webhook, text):
    data = json.dumps({"username": "DaniAccess", "content": text, "allowed_mentions": {"parse": []}}).encode()
    req = urllib.request.Request(webhook, data=data, headers={"Content-Type": "application/json", "User-Agent": "site-announcer"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status in (200, 204)


def articles(page):
    page = re.sub(r"<!--.*?-->", "", page, flags=re.S)
    out = []
    for m in re.finditer(r"<article([^>]*)>\s*<h2[^>]*>(.*?)</h2>", page, re.S):
        title = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        i = re.search(r'id="([^"]+)"', m.group(1))
        out.append((re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") if not i else i.group(1), bool(i)))
    return out  # newest first on the page


def version(rel):
    v = (rel["tag_name"] or rel["name"] or "").strip()
    return "V" + v[1:] if v[:1] in "vV" else "V" + v


def run(state, projects, hooks, now, get=get, post=post, token=None):
    """state: {"articles": [...], "releases": [...]}, changed in place. Returns the lines posted."""
    sent = []

    def tell(hook, text, where, key):
        if post(hook, text):
            state[where].append(key)
            sent.append(text)

    if hooks.get("announcements"):
        found = articles(get(SITE + "news.html"))
        if "articles" not in state:
            state["articles"] = [k for k, _ in found]
        for key, has_id in reversed(found):
            if key not in state["articles"]:
                tell(hooks["announcements"], "DaniAccess has a new article! View it here: " + SITE + "news.html"
                     + ("#" + key if has_id else ""), "articles", key)
    if hooks.get("updates"):
        first = "releases" not in state
        state.setdefault("releases", [])
        ready = None
        for p in projects:
            if not p.get("repo"):
                continue
            path = p["repo"].split("github.com/")[1].strip("/")
            rels = [r for r in json.loads(get(f"https://api.github.com/repos/{path}/releases", token)) if not r["draft"] and not r["prerelease"]]
            rels.sort(key=lambda r: r["published_at"])
            for n, r in enumerate(rels):
                key = f"{path}@{r['tag_name']}"
                if key in state["releases"]:
                    continue
                age = now - datetime.datetime.fromisoformat(r["published_at"].replace("Z", "+00:00"))
                if first and age > datetime.timedelta(days=3):  # from before the announcer was switched on
                    state["releases"].append(key)
                    continue
                if ready is None:  # the link must work, and the mod must be on the page, before anyone is sent there
                    try:
                        ready = get(SITE + "downloads.html")
                    except Exception as e:
                        ready = ""
                        print("downloads page not up:", e)
                if p["repo"] + "/releases" not in ready:
                    print("waiting for the downloads page to list", p["name"])
                    continue
                name = p["name"] if p["name"].endswith("Access") else p["name"] + " Access"
                text = (f"DaniAccess has just released {name} {version(r)}!" if n == 0
                        else f"DaniAccess has released a new version of {name}: {version(r)}!")
                tell(hooks["updates"], f"{text} {SITE}downloads.html", "releases", key)
    return sent


if __name__ == "__main__":
    path = sys.argv[1]
    state = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    projects = json.load(open(os.path.join(HERE, "progress.json"), encoding="utf-8"))["projects"]
    hooks = {"announcements": os.environ.get("DISCORD_ANNOUNCEMENTS_WEBHOOK"), "updates": os.environ.get("DISCORD_UPDATES_WEBHOOK")}
    if os.environ.get("ANNOUNCER_TEST") == "true":  # started by hand: one plain line to each channel, nothing remembered
        for name, hook in hooks.items():
            if hook:
                print(name, "ok" if post(hook, f"Test from the DaniAccess announcer: this should be in the {'announcements' if name == 'announcements' else 'mod updates'} channel.") else "failed")
        json.dump(state, open(path, "w", encoding="utf-8"), indent=1)
        sys.exit()
    if not any(hooks.values()):
        print("No Discord webhooks set yet: nothing to do.")
    try:
        for line in run(state, projects, hooks, datetime.datetime.now(datetime.timezone.utc), token=os.environ.get("GITHUB_TOKEN")):
            print("posted:", line)
    finally:  # what was posted before an error is still remembered
        json.dump(state, open(path, "w", encoding="utf-8"), indent=1)
