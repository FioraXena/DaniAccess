"""Builds the DaniAccess pages that share the menu and the progress bars (index, downloads, changelog pages,
contact) from tools/progress.json. Standard library only. Written by Claude Code for DaniAccess, 2026-12-22.
Run: python tools/build.py   (then check the pages, then commit and push the site)."""
import html, json, os, re

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(SITE, "tools", "progress.json"), encoding="utf-8"))
MENU = [("news.html", "News"), ("downloads.html", "Downloads"), ("changelog.html", "Access Changelog"),
        ("demos.html", "Showcases"), ("completed.html", "Completed Projects"),
        ("contact.html", "Contact and Support")]
FOOT = ('<footer>\n  <p>DaniAccess: mods by UnboundDara, vibe-coded with Claude Code. Games are never included: '
        'please use your own copy.</p>\n</footer>\n</body>\n</html>\n')


def head(title, first=None):
    # first (the home page): the site name and the current project, before the menu (user, 2026-12-23).
    items = "\n".join(f'    <li><a href="{h}">{t}</a></li>' for h, t in MENU)
    return ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{html.escape(title)}</title>\n<link rel="stylesheet" href="style.css">\n</head>\n<body>\n'
            '<a class="skip" href="#main">Skip to the content</a>\n<header>\n'
            + (first or '  <p><a href="index.html"><strong>DaniAccess</strong></a></p>\n') +
            f'  <nav aria-label="Site"><ul>\n{items}\n  </ul></nav>\n</header>\n<main id="main">\n')


def bar(p, label=None):
    # A real progress element: screen readers say its value; the text after it says the same for everyone.
    n = html.escape(label or p["name"])
    return (f'<p class="progress"><label for="pr-{p["id"]}">{n}</label> '
            f'<progress id="pr-{p["id"]}" max="100" value="{p["percent"]}">{p["percent"]}%</progress> '
            f'{p["percent"]}%{" " + p["percent_word"] if p.get("percent_word") else ""}</p>'
            + (f' <p>{html.escape(p["note"])}</p>' if p.get("note") else ""))


def write(name, text):
    with open(os.path.join(SITE, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


projects = P["projects"]
cur = [next(p for p in projects if p["id"] == i) for i in P["current"]]  # in the order they are shown (user, 2026-12-25)
released = [p for p in projects if p.get("released")]
future = [p for p in projects if not p.get("released")]

write("index.html", head("DaniAccess - accessible game mods", f'''  <h1>DaniAccess</h1>
  <p class="tagline">Vibe-coding video game accessibility mods</p>
  <h2>Current projects</h2>
  {chr(10).join("  " + bar(p) for p in cur).strip()}
  <p>Check back often, to see it update!</p>
''') + f'''<h2 id="percentage">Current Project Percentage Calculation</h2>
<p>I have a little percentage bar next to the name of the current project, and this is calculated so that someone can track not how much of the mod is built, but completable.</p>
<p>With Paper Mario, I used my own save file, and playthrough to try and give as accurate a run as possible, so everybody knew it could be done.</p>
<p>As of writing this, future releases may feature a "thanks to" to go with that counter, as testers play through, allowing me to speed up progress in the coding department.</p>
<p>Happy gaming, and if you're like me, keep an eye on those percentages for a complete product, because they will be coming!</p>
<h2>Welcome</h2>
<p>Welcome to DaniAccess, a page dedicated to sharing many projects I am working on, along with updates as I make progress.</p>
<p>Note that while the mods themselves are coded with ClaudeCode, I have been playtesting to ensure they work, and I am intent on making sure they pass the checks of additional tests. That's where you, the public comes in!</p>
</main>
''' + FOOT)

# Each mod has its own public GitHub repository for its downloads (Releases) and bug reports (Issues):
# one repo per mod, as AccessMods, AccessForge, Stardew Access and Factorio Access do (2026-12-23).
def gh_links(p):
    if not p.get("repo"):
        return ""
    return (f' <a href="{p["repo"]}/releases">Download from GitHub Releases</a>,'
            f' <a href="{p["repo"]}/issues">report a bug</a>.')


issue_list = "\n".join(f'  <li><a href="{p["repo"]}/issues">{html.escape(p["name"])} issues</a></li>'
                       for p in released if p.get("repo"))
rel = "\n".join(f'<li><a href="{p["page"]}">{html.escape(p["name"])}</a>{", " + p["version"] if p.get("version") else ""} {bar(p, "Progress")}{gh_links(p)}</li>' for p in released)
fut = "\n".join(f"<li>{bar(p)}</li>" for p in future)
begun = sum(p["percent"] > 0 for p in projects)
write("downloads.html", head("Downloads - DaniAccess") + f'''<h1>Downloads</h1>
<div class="note">
  <p>The mods are, as of yet, considered unfinished. This will require testing from the community. Visit <a href="completed.html">Completed Projects</a> to see what reached 100%! And as always, thank you to everyone who contributed feedback and bug reports!</p>
</div>
<p>Here you can download the needed stuff to run the games. No ROM's or emulators are included.</p>
<div class="note">
  <p>You need your own copy of the game and the emulator. The mods are mainly made for two emulators: Dolphin (GameCube and Wii) and BizHawk (Nintendo 64, Super Nintendo and others). Each mod's page says which one it uses.</p>
</div>
<p>Each percentage shows how much of the game has been playtested. {begun} of the {len(projects)} projects {"is" if begun == 1 else "are"} above 0% so far. <a href="index.html#percentage">How the percentage is calculated</a>.</p>
<ul class="projects">
{rel}
</ul>

<h2 id="updater">Updating a mod</h2>
<p><a href="https://github.com/FioraXena/PaperMarioAccess/releases/latest/download/Update.DaniAccess.Mods.exe">Download Update DaniAccess Mods.exe</a>. It looks here for a newer version of your mod, asks before it changes anything, and keeps your saves and settings.</p>
<ol>
  <li>Close the emulator.</li>
  <li>Put the updater in your mod's folder, beside the mod's own program. From Paper Mario Access Version 1.01 on, it is already there.</li>
  <li>Run it, type y and press Enter.</li>
</ol>

<h2>Future Projects</h2>
<p>These move up to the downloads when a version is ready, with its version number and progress.</p>
<ul class="projects">
{fut}
</ul>
</main>
''' + FOOT)

# Completed Projects (user, 2026-12-23): every project at 100% in progress.json, by itself.
done = "\n".join(f'<li>{html.escape(p["name"]) if not p.get("page") else f"""<a href="{p['page']}">{html.escape(p['name'])}</a>"""}: 100%</li>'
                 for p in P["projects"] if p["percent"] >= 100)
write("completed.html", head("Completed Projects - DaniAccess") + "<h1>Completed Projects</h1>\n<p>The mods that have reached 100% are listed here.</p>\n"
      + (f'<ul class="projects">\n{done}\n</ul>' if done else '<p>None yet. See how far along each one is on the <a href="downloads.html">Downloads</a> page.</p>')
      + "\n</main>\n" + FOOT)

write("changelog.html", head("Access Changelog - DaniAccess") + '''<h1>Access Changelog</h1>
<p>What changed in each public build. Choose a game; its versions are listed newest first.</p>
<ul>
''' + "\n".join(f'  <li><a href="changelog-{p["id"]}.html">{html.escape(p["name"])}</a></li>' for p in released) + '''
</ul>
</main>
''' + FOOT)
for p in released:
    path = f"changelog-{p['id']}.html"
    # The version sections are written by hand in tools/changelog/<id>.html (headings like "V1, 01/31/2027").
    src = os.path.join(SITE, "tools", "changelog", p["id"] + ".html")
    body = open(src, encoding="utf-8").read() if os.path.exists(src) else "<p>Version 1: coming soon.</p>\n"
    write(path, head(f"{p['name']} changelog - DaniAccess") + f"<h1>{html.escape(p['name'])}: changelog</h1>\n"
          + '<p><a href="changelog.html">All changelogs</a></p>\n' + body + "</main>\n" + FOOT)

old = open(os.path.join(SITE, "index.html"), encoding="utf-8").read()
write("contact.html", head("Contact and Support - DaniAccess") + '''<h1>Contact and Support</h1>
<h2 id="contact">Contact and bug reports</h2>
<p>Please report bugs on GitHub. Each mod has its own issues page; choose New issue there.</p>
<ul>
''' + issue_list + '''
</ul>
<p>For anything about the site itself, use the <a href="https://github.com/FioraXena/DaniAccess/issues">DaniAccess issues page</a>. You can also join UnboundDara on Discord: <a href="''' + html.escape(P["discord"]) + '''">UnboundDara's Access Mods server</a>.</p>
<div class="note">
  <h3>A note from Claude: what helps in a bug report</h3>
  <ul>
    <li>The mod's name and version.</li>
    <li>Where you were in the game: the area or room the mod named, and roughly how far into the story.</li>
    <li>What you did, in order, and which keys you pressed.</li>
    <li>What the mod said, and what you expected it to say or do.</li>
    <li>Whether it happens every time.</li>
    <li>If the mod has a report key, press it at the moment of the problem and mention it: it saves the details for us.</li>
  </ul>
</div>

<h2 id="support">Supporting the work</h2>
<p>The mods are free, and they stay free. Nothing changes if you don't give anything: work on the mods carries on either way.</p>
<p>The mods are built with an AI coding assistant on a paid subscription. A higher subscription means longer working sessions, so new games and fixes arrive faster. If you'd like to help with that, a contribution towards it is welcome, but it is entirely optional.</p>

<h2 id="thanks">Thank you</h2>
<p>A big thank you to the alpha testers, who play the early builds and report every rough edge, and to everyone playing the public builds and sending feedback.</p>
</main>
''' + FOOT)

# The old Changes page now sends people to the Access Changelog.
write("changes.html", '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
      '<meta http-equiv="refresh" content="0; url=changelog.html">\n<title>Access Changelog - DaniAccess</title>\n'
      '</head>\n<body>\n<p>This page has moved: <a href="changelog.html">Access Changelog</a>.</p>\n</body>\n</html>\n')

# The other hand-written pages get the new menu.
for name in ("news.html", "paper-mario-access.html", "demos.html"):
    t = open(os.path.join(SITE, name), encoding="utf-8").read()
    a, b = t.index('<a class="skip"'), t.index('<main id="main">')
    title = t[t.index("<title>") + 7:t.index("</title>")]
    if name == "news.html":  # each article gets an address of its own, for links and the Discord announcer
        t = re.sub(r"<article>(\s*<h2>(.*?)</h2>)", lambda m: '<article id="%s">%s' % (
            re.sub(r"[^a-z0-9]+", "-", html.unescape(m.group(2)).lower()).strip("-"), m.group(1)), t, flags=re.S)
        a, b = t.index('<a class="skip"'), t.index('<main id="main">')
    t = head(html.unescape(title)) + t[b + len('<main id="main">\n'):]
    write(name, t)
print("built:", ", ".join(["index.html", "downloads.html", "changelog.html", "contact.html", "changes.html"]
      + [f"changelog-{p['id']}.html" for p in released]))
