"""Offline: tools/announce.py against a pretend site, GitHub and Discord."""
import datetime, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import announce as A
fails = 0
def check(n, got, want):
    global fails
    fails += got != want; print(("ok   " if got == want else "FAIL ") + n + ("" if got == want else f": {got!r} wanted {want!r}"))
R = "https://github.com/F/PM"
now = datetime.datetime(2026, 12, 25, 18, tzinfo=datetime.timezone.utc)
web = {"news": "", "rels": [], "down": ""}
def get(url, token=None):
    if url.endswith("news.html"): return web["news"]
    if url.endswith("downloads.html"):
        if not web["down"]: raise OSError("404")
        return web["down"]
    return json.dumps(web["rels"])
posts, up = [], [True]
def post(hook, text):
    if up[0]: posts.append((hook, text))
    return up[0]
def art(t, i=None): return f'<article{" id=" + chr(34) + i + chr(34) if i else ""}>\n <h2>{t}</h2></article>'
def rel(tag, at="2026-12-25T17:00:00Z", **k): return dict(tag_name=tag, name=tag, draft=False, prerelease=False, published_at=at) | k
P = [{"name": "Paper Mario Access", "repo": R}, {"name": "EarthBound"}]
H = {"announcements": "A", "updates": "U"}
state = {}
def go(h=H): posts.clear(); A.run(state, P, h, now, get, post); return list(posts)
web["news"] = art("The page is open", "open")
check("no webhooks: nothing, nothing remembered", (go({}), state), ([], {}))
check("first run: old article silent", go(), [])
web["news"] = art("New &amp; big", "new-big") + web["news"]
check("new article", go(), [("A", "DaniAccess has a new article! View it here: https://fioraxena.github.io/DaniAccess/news.html#new-big")])
check("once", go(), [])
web["news"] = "<!-- " + art("Draft", "draft") + " -->" + web["news"]; check("hidden draft", go(), [])
web["rels"] = [rel("v1")]
check("release, downloads page not up: waits", go(), [])
web["down"] = "nothing yet"; check("mod not listed: waits", go(), [])
web["down"] = f'<a href="{R}/releases">'; up[0] = False; go(); up[0] = True
check("Discord was down: tried again", go(), [("U", "DaniAccess has just released Paper Mario Access V1! https://fioraxena.github.io/DaniAccess/downloads.html")])
check("release once", go(), [])
web["rels"] = [rel("V1.1", "2026-12-26T01:00:00Z"), rel("v1"), rel("v2", draft=True), rel("v3", prerelease=True)]
check("new version; no drafts or test builds", go(), [("U", "DaniAccess has released a new version of Paper Mario Access: V1.1! https://fioraxena.github.io/DaniAccess/downloads.html")])
state = {}; web["rels"] = [rel("v1")]; web["news"] = ""
check("switched on just after V1: V1 still said", len(go()), 1)
state = {}; web["rels"] = [rel("v1", "2026-11-01T00:00:00Z")]; check("an old release: silent", go(), [])
print("failures:", fails); sys.exit(bool(fails))
