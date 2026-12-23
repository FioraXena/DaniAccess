"""Upload Demos: moves audio files from "Demos to upload" into demos/, keeps the date each was added in
demos/demos.json, writes demos.html (newest first), then commits and pushes the site.
Standard library only. Written by Claude Code for DaniAccess, 2026-12-22."""
import datetime, html, json, os, shutil, subprocess, sys, urllib.parse

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INBOX = os.path.join(SITE, "Demos to upload")
DEMOS = os.path.join(SITE, "demos")
LIST = os.path.join(DEMOS, "demos.json")
AUDIO = {".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".opus": "audio/ogg", ".wav": "audio/wav",
         ".m4a": "audio/mp4", ".aac": "audio/aac", ".flac": "audio/flac"}
MAX_MB = 95  # GitHub refuses files over 100 MB

INTRO = ("This is where you can take a look at what I am working on with audio showcasing initial progress. "
         "This will not have full playthroughs, as it is more meant to convey that projects are under way, "
         "and how they sound from the start.")


def load():
    if os.path.exists(LIST):
        with open(LIST, encoding="utf-8") as f:
            return json.load(f)
    return []


def take_inbox(items):
    known = {i["file"] for i in items}
    added, skipped = [], []
    for name in sorted(os.listdir(INBOX)) if os.path.isdir(INBOX) else []:
        src = os.path.join(INBOX, name)
        ext = os.path.splitext(name)[1].lower()
        if not os.path.isfile(src) or ext not in AUDIO:
            skipped.append((name, "not an audio file"))
            continue
        if os.path.getsize(src) > MAX_MB * 1024 * 1024:
            skipped.append((name, "over %d MB, too big for GitHub" % MAX_MB))
            continue
        dest_name = name
        n = 2
        while dest_name in known:  # same name again: keep both
            dest_name = "%s (%d)%s" % (os.path.splitext(name)[0], n, ext)
            n += 1
        shutil.move(src, os.path.join(DEMOS, dest_name))
        known.add(dest_name)
        items.append({"file": dest_name, "added": datetime.datetime.now().isoformat(timespec="seconds")})
        added.append(dest_name)
    return added, skipped


def page(items):
    head = open(os.path.join(SITE, "downloads.html"), encoding="utf-8").read()
    header = head[head.index("<a class=\"skip\""):head.index("<main id=\"main\">")]
    footer = head[head.index("<footer>"):]
    rows = []
    for it in sorted(items, key=lambda i: i["added"], reverse=True):
        f = it["file"]
        title = html.escape(os.path.splitext(f)[0])
        url = "demos/" + urllib.parse.quote(f)
        day = datetime.datetime.fromisoformat(it["added"]).strftime("%B %d, %Y").replace(" 0", " ")
        mime = AUDIO.get(os.path.splitext(f)[1].lower(), "audio/mpeg")
        rows.append(
            '<li>\n  <h3>%s</h3>\n  <p>Added %s.</p>\n'
            '  <audio controls preload="none" aria-label="%s"><source src="%s" type="%s"></audio>\n'
            '  <p><a href="%s" download>Download %s</a></p>\n</li>' % (title, day, title, url, mime, url, title))
    body = "\n".join(rows) if rows else "<li>No showcases yet. The first ones are on the way.</li>"
    return ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>Demos - DaniAccess</title>\n<link rel="stylesheet" href="style.css">\n</head>\n<body>\n'
            + header + '<main id="main">\n<h1>Showcases</h1>\n<p>' + INTRO + '</p>\n'
            '<h2>Access Showcases</h2>\n<p>Newest first.</p>\n<ul class="demos">\n' + body + '\n</ul>\n</main>\n'
            + footer)


def main():
    os.makedirs(DEMOS, exist_ok=True)
    os.makedirs(INBOX, exist_ok=True)
    items = [i for i in load() if os.path.exists(os.path.join(DEMOS, i["file"]))]
    added, skipped = take_inbox(items)
    with open(LIST, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=1)
    with open(os.path.join(SITE, "demos.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page(items))
    for name in added:
        print("Added: " + name)
    for name, why in skipped:
        print("Left in the folder: %s (%s)" % (name, why))
    if "--no-push" in sys.argv:
        print("Page written, not published.")
        return
    if not added and "--publish" not in sys.argv:
        print("No new audio files in the Demos to upload folder. Nothing published.")
        return
    git = lambda *a: subprocess.run(["git", "-C", SITE] + list(a), capture_output=True, text=True)
    git("add", "demos", "demos.html")
    r = git("commit", "-m", "Demos: " + (", ".join(added) if added else "update the page"))
    p = git("push")
    if p.returncode == 0:
        print("Published. The Demos page updates on the site in a minute or two.")
    else:
        print("Could not publish: " + (p.stderr.strip().splitlines() or ["unknown error"])[-1])


if __name__ == "__main__":
    main()
