"""Puts a static build of saurabh.log into this site, with its index at /blogs/ and its posts at /blog/<name>/.

The blog is built to live at the root of a site, so its links to "/" have to point to /blogs/ instead.
Usage: python3 tools/add-blog.py PATH_TO_THE_BUILD   (the "out" folder of saurabh-log)
"""
import shutil
import sys
from pathlib import Path

src, site = Path(sys.argv[1]), Path(__file__).resolve().parent.parent
LINKS = [('href="/"', 'href="/blogs/"'), ('href="/?topic=', 'href="/blogs/?topic='),
         ('\\"href\\":\\"/\\"', '\\"href\\":\\"/blogs/\\"'), ('\\"href\\":\\"/?topic=', '\\"href\\":\\"/blogs/?topic='),
         ('"href":"/"', '"href":"/blogs/"'), ('"href":"/?topic=', '"href":"/blogs/?topic=')]
# In the scripts, each of these must be found exactly once. If the blog changes, this stops rather than half-working.
CODE = [('href:"/",className:"font-mono text-sm"', 'href:"/blogs/",className:"font-mono text-sm"'),
        ('"All"===a?"/":`/?topic=', '"All"===a?"/blogs/":`/blogs/?topic='),
        ('"Copy site link","/")', '"Copy site link","/blogs/")')]


def swap(text, pairs):
    for old, new in pairs:
        text = text.replace(old, new)
    return text


chunks = {p: p.read_text() for p in (src / "_next").rglob("*.js")}
for old, _ in CODE:
    n = sum(t.count(old) for t in chunks.values())
    if n != 1:
        sys.exit(f"Stopped, nothing was changed: found {n} times instead of once: {old}")

for name in ("_next", "blog", "blogs"):
    shutil.rmtree(site / name, ignore_errors=True)
shutil.copytree(src / "_next", site / "_next")
shutil.copytree(src / "blog", site / "blog")
(site / "blogs").mkdir()
for f in [src / "index.html", src / "index.txt", *src.glob("__next.*")]:
    shutil.copy(f, site / "blogs" / f.name)
shutil.copy(src / "icon.svg", site / "icon.svg")

for p, text in chunks.items():
    (site / p.relative_to(src)).write_text(swap(text, CODE))
for folder in ("blog", "blogs"):
    for p in (site / folder).rglob("*"):
        if p.suffix in (".html", ".txt"):
            p.write_text(swap(p.read_text(), LINKS))
rss = (src / "rss.xml").read_text()
(site / "rss.xml").write_text(rss.replace(".github.io</link>", ".github.io/blogs/</link>", 1))
print("Added", len(list((site / "blog").iterdir())), "posts")
