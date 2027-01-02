#!/usr/bin/env python3
"""Joins the pages of the series and the docs of mvGPT into one website.

Usage: compose.py <series> <docs> <out>

- The docs have the root, with the home page and the chat, and the pages of the series lie beside them.
- The home page gets the three newest episodes, from the feed.
- The build stops when the two have a file of the same name, or when an address in addresses.txt, which
  the descriptions on YouTube and other websites link to, has no page.
- A link in the docs to a page of the website that isn't there is a warning."""

import re
import shutil
import sys
import xml.etree.ElementTree as xml
from email.utils import parsedate_to_datetime
from html import escape
from pathlib import Path

SITE = "https://mvgpt.nenuadrian.com/"
# Files of the series that the docs have too, or that this script writes.
REPLACED = {"index.html", "404.html", "sitemap.xml", "sitemap-index.xml", "robots.txt"}
# Pages of the docs that were the series' own, and which the visitor statistics count.
COUNTED = ["index.html", "about/index.html", "try/index.html"]
EPISODES = re.compile(r"(<!-- episodes -->).*?(<!-- /episodes -->)", re.S)
GOOGLE = re.compile(r"<script[^>]*googletagmanager.*?</script>\s*<script>.*?</script>", re.S)
LINK = re.compile(rf'<a [^>]*href="{re.escape(SITE)}([^"#?]*)')


def files(root):
    for path in root.rglob("*"):
        name = path.relative_to(root)
        if path.is_file() and not {".git", ".github"} & set(name.parts):
            yield name.as_posix()


def address(name):
    """The address of a file, as links write it."""
    return name.removesuffix("index.html")


def newest(feed, count):
    items = []
    for item in xml.parse(feed).getroot().iter("item"):
        link = item.findtext("link")
        items.append((parsedate_to_datetime(item.findtext("pubDate")), link.removeprefix(SITE).strip("/"), item.findtext("title")))
    return [(name, title) for _, name, title in sorted(items, reverse=True)[:count]]


def episodes(series):
    cards = []
    for name, title in newest(series / "rss.xml", 3):
        picture = f"thumbs/{name}.webp"
        if not (series / picture).exists():
            sys.exit(f"compose: {name} has no {picture}")
        title = re.sub(r"^Episode \d+: ", "", title)
        cards.append(f'<a href="/{name}/"><img src="/{picture}" alt="" width="1280" height="720" loading="lazy">{escape(title)}</a>')
    return "\n".join(cards)


def edit(path, change):
    text = path.read_text(encoding="utf-8")
    changed = change(text)
    if changed == text:
        sys.exit(f"compose: {path} has nothing to change")
    path.write_text(changed, encoding="utf-8")


def sitemap(source, left_out, target):
    space = "http://www.sitemaps.org/schemas/sitemap/0.9"
    xml.register_namespace("", space)
    tree = xml.parse(source)
    for url in list(tree.getroot()):
        if url.findtext(f"{{{space}}}loc").removeprefix(SITE) in left_out:
            tree.getroot().remove(url)
    tree.write(target, encoding="utf-8", xml_declaration=True)


def main(series, docs, out):
    ours, theirs = set(files(series)) - {"README.md"}, set(files(docs))
    if both := sorted((ours & theirs) - REPLACED):
        sys.exit("compose: both the series and the docs have " + ", ".join(both[:10]))
    shutil.rmtree(out, ignore_errors=True)
    for root, names in ((series, ours), (docs, theirs)):
        for name in names:
            (out / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / name, out / name)

    cards = episodes(series)
    edit(out / "index.html", lambda page: EPISODES.sub(lambda m: f"{m[1]}\n{cards}\n{m[2]}", page))
    if google := GOOGLE.search((series / "episodes/index.html").read_text(encoding="utf-8")):
        for name in COUNTED:
            edit(out / name, lambda page: page.replace("</head>", google[0] + "</head>", 1))

    pages = [name for name in theirs if name.endswith(".html") and name != "404.html"]
    sitemap(series / "sitemap.xml", {address(name) for name in pages}, out / "sitemap-series.xml")
    (out / "sitemap-index.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<sitemap><loc>{SITE}{name}</loc></sitemap>" for name in ("sitemap.xml", "sitemap-series.xml"))
        + "</sitemapindex>\n", encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap-index.xml\n", encoding="utf-8")

    for name in sorted(pages):
        for path in sorted(set(LINK.findall((out / name).read_text(encoding="utf-8")))):
            if not (out / path).is_file() and not (out / path / "index.html").is_file():
                print(f"::warning::{name} of the docs links to {SITE}{path}, which isn't there")

    wanted = (Path(__file__).parent / "addresses.txt").read_text(encoding="utf-8").split()
    if missing := [path for path in wanted if not (out / path.strip("/") / "index.html").exists()]:
        sys.exit("compose: no page at " + ", ".join(missing))
    print(f"{len(ours)} files of the series, {len(theirs)} of the docs, {len(wanted)} addresses in use, all there")


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:4]))
