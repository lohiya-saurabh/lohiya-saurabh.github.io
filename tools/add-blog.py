"""Puts a static build of saurabh.log into this site, with its index at /blogs/ and its posts at /blog/<name>/.

The blog is built to live at the root of a site, so its links to "/" have to point to /blogs/ instead.
It also gets the portfolio's menu, fonts and colours (css/blog.css).
Usage: python3 tools/add-blog.py PATH_TO_THE_BUILD   (the "out" folder of saurabh-log)
"""
import shutil
import sys
from pathlib import Path

src, site = Path(sys.argv[1]), Path(__file__).resolve().parent.parent
LINKS = [('href="/"', 'href="/blogs/"'), ('href="/?topic=', 'href="/blogs/?topic='),
         ('\\"href\\":\\"/\\"', '\\"href\\":\\"/blogs/\\"'), ('\\"href\\":\\"/?topic=', '\\"href\\":\\"/blogs/?topic='),
         ('"href":"/"', '"href":"/blogs/"'), ('"href":"/?topic=', '"href":"/blogs/?topic=')]
# The portfolio's menu, in place of the blog's name and clock. The page and its script must say the same thing.
BAR, CLOCK_END = 'class="relative z-10 mx-auto flex w-full max-w-3xl items-center', "IST</span>"
MENU = [("/#work", "Work", ""), ("/#about", "About", "wide"), ("/blogs/", "Blog", ""), ("/#contact", "Contact", "wide")]
MENU_HTML = ('<a href="/">Saurabh Lohiya</a><div class="flex items-center gap-4 sm:gap-6"><nav aria-label="Main">'
             + "".join(f'<a href="{h}"' + (f' class="{c}"' if c else "") + (' aria-current="page"' if t == "Blog" else "")
                       + f">{t}</a>" for h, t, c in MENU) + "</nav>")
MENU_JS = ('(0,b.jsx)("nav",{"aria-label":"Main",children:['
           + ",".join(f'(0,b.jsx)("a",{{href:"{h}"' + (f',className:"{c}"' if c else "")
                      + (',"aria-current":"page"' if t == "Blog" else "") + f',children:"{t}"}},"{t}")' for h, t, c in MENU) + "]})")
# Page colour, and the three fonts each page loads early: the first two become the portfolio's.
LOOK = [("#09090b", "#2a2ae0"), ('name="color-scheme" content="dark"', 'name="color-scheme" content="light"'),
        ('\\"color-scheme\\",\\"content\\":\\"dark\\"', '\\"color-scheme\\",\\"content\\":\\"light\\"'),
        ('"color-scheme","content":"dark"', '"color-scheme","content":"light"'),
        ("/_next/static/media/1aa37eb83ecec087-s.p.3cf098qak07_k.woff2", "/fonts/anybody.woff2"),
        ("/_next/static/media/a05d5656aab38bb2-s.p.42r14_4q5vmfj.woff2", "/fonts/schibsted-grotesk.woff2")]
# In the scripts, each of these must be found exactly once. If the blog changes, this stops rather than half-working.
CODE = [('className:"relative z-10 mx-auto flex w-full max-w-3xl items-center', 'className:"top-bar relative z-10 mx-auto flex w-full max-w-3xl items-center'),
        ('(0,b.jsxs)(r.default,{href:"/",className:"font-mono text-sm",children:["saurabh",(0,b.jsx)("span",{className:"text-muted",children:".log"})]})',
         '(0,b.jsx)("a",{href:"/",children:"Saurabh Lohiya"})'),
        ('children:[(0,b.jsx)(v,{}),(0,b.jsxs)("button"', "children:[" + MENU_JS + ',(0,b.jsxs)("button"'),
        ('"All"===a?"/":`/?topic=', '"All"===a?"/blogs/":`/blogs/?topic='),
        ('"Copy site link","/")', '"Copy site link","/blogs/")')]


def swap(text, pairs):
    for old, new in pairs:
        text = text.replace(old, new)
    return text


def menu(html):
    """Swaps the header in one page. Text pages have none, and pass through."""
    if BAR not in html:
        return html
    head, rest = html.split(BAR, 1)
    tag_end = rest.index(">") + 1
    return head + BAR.replace("relative", "top-bar relative", 1) + rest[:tag_end] + MENU_HTML + rest[rest.index(CLOCK_END) + len(CLOCK_END):]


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
            p.write_text(menu(swap(p.read_text(), LINKS + LOOK)))
look = (site / "css/blog.css").read_text()
for p in (site / "_next").rglob("*.css"):
    p.write_text(p.read_text() + "\n" + look)
rss = (src / "rss.xml").read_text()
(site / "rss.xml").write_text(rss.replace(".github.io</link>", ".github.io/blogs/</link>", 1))
print("Added", len(list((site / "blog").iterdir())), "posts")
