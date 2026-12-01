#!/usr/bin/env python3
"""
Static site builder: markdown/ -> dist/
Posts:  posts/*.md    -> dist/posts/<slug>/index.html
About:  about/index.md -> dist/about/index.html
Index:  auto-generated  -> dist/index.html
"""

import argparse
import html
import re
import shutil
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path

import markdown as md_lib
from markdown.extensions.codehilite import CodeHiliteExtension

ROOT = Path(__file__).parent
POSTS_DIR = ROOT / "posts"
ABOUT_DIR = ROOT / "about"
CV_DIR = ROOT / "cv"
TALKS_DIR = ROOT / "talks"
DIST_DIR = ROOT / "dist"
STYLES_SRC = ROOT / "src" / "styles" / "main.css"
STATIC_SRC = ROOT / "static"

SITE_TITLE = "ChrisDoesCloud"
CV_PUBLISHED = False  # set in build() based on draft flag
SITE_DESC = "Ramblines of a Cloud Minimalist"
BASE_URL = ""  # empty = relative paths; set to https://chrisdoescloud.com for prod
SITE_URL = "https://chrisdoescloud.com"  # absolute URL, used in the RSS feed
FEED_LIMIT = 20


# ── Frontmatter ──────────────────────────────────────────────────────────────

FM_RE = re.compile(r"\A---[ \t]*\n(?:(.*?)\n)?---[ \t]*(?:\n|\Z)", re.S)


def parse_frontmatter(text: str, path: Path, required: bool = False) -> tuple[dict, str]:
    """Split YAML-ish frontmatter from body. Returns (meta, body).

    Missing frontmatter is an error only when `required`; unclosed frontmatter
    is always an error.
    """
    meta = {}
    if not text.startswith("---"):
        if required:
            raise SystemExit(f"{path}: missing or unclosed frontmatter")
        return meta, text
    m = FM_RE.match(text)
    if not m:
        raise SystemExit(f"{path}: missing or unclosed frontmatter")
    body = text[m.end():].lstrip("\n")
    for line in (m.group(1) or "").splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            meta[key.strip()] = val.strip().strip('"').strip("'")
    return meta, body


# ── Markdown -> HTML ──────────────────────────────────────────────────────────

_md = md_lib.Markdown(extensions=[
    "fenced_code",
    "tables",
    "nl2br",
    CodeHiliteExtension(
        guess_lang=False,
        css_class="highlight",
        pygments_style="monokai"
    )
])

def to_html(text: str) -> str:
    _md.reset()
    return _md.convert(text)


# ── Date parsing ──────────────────────────────────────────────────────────────

def parse_date(raw: str) -> datetime:
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(raw[:len(fmt) + 2].rstrip("Z"), fmt.rstrip("z"))
        except ValueError:
            continue
    return datetime.min


def fmt_date(dt: datetime) -> str:
    return dt.strftime("%B %-d, %Y")


# ── Templates ─────────────────────────────────────────────────────────────────

def _shell(title: str, canonical: str, body: str, active_nav: str = "", description: str = SITE_DESC) -> str:
    def nav_link(href: str, label: str, key: str) -> str:
        cls = ' class="active"' if key == active_nav else ""
        return f'<a href="{BASE_URL}{href}"{cls}>{label}</a>'

    title = html.escape(title)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title + " — " + SITE_TITLE if title != SITE_TITLE else SITE_TITLE}</title>
  <meta name="description" content="{html.escape(description)}">
  <link rel="canonical" href="{BASE_URL}{canonical}">
  <link rel="alternate" type="application/rss+xml" title="{SITE_TITLE}" href="{BASE_URL}/feed.xml">
  <link rel="stylesheet" href="{BASE_URL}/styles/main.css">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
</head>
<body>
  <header>
    <div class="site-header-inner">
      <a class="site-title" href="{BASE_URL}/">{SITE_TITLE}</a>
      <nav>
        {nav_link("/", "Writing", "index")}
        {nav_link("/talks/index.html", "Talks", "talks")}
        {nav_link("/about.html", "About", "about")}
        {nav_link("/cv.html", "CV", "cv") if CV_PUBLISHED else ""}
      </nav>
    </div>
  </header>
  <main class="site-wrapper">
    {body}
  </main>
  <footer>
    <div class="site-footer-inner">
      <p>© 2026 ChrisDoesCloud</p>
      <p>
        <a href="https://github.com/chrismgonzalez" target="_blank" rel="noopener noreferrer">GitHub</a>
        <a href="https://linkedin.com/in/chrismgonzalez" target="_blank" rel="noopener noreferrer">LinkedIn</a>
        <a href="https://x.com/chrisdoescloud" target="_blank" rel="noopener noreferrer">X</a>
      </p>
    </div>
  </footer>
</body>
</html>"""


def render_index(posts: list[dict]) -> str:
    groups = ""
    year = None
    for p in posts:
        if p["date"].year != year:
            if year is not None:
                groups += "\n    </ul>"
            year = p["date"].year
            groups += f'\n    <h2 class="year-heading">{year}</h2>\n    <ul class="post-list">'
        excerpt = html.escape(p["excerpt"])
        groups += f"""
    <li class="post-list-item">
      <p class="post-meta">{p["date_fmt"]}</p>
      <h2 class="post-list-title"><a href="{BASE_URL}/posts/{p["slug"]}.html">{html.escape(p["title"])}</a></h2>
      {"<p class='post-excerpt'>" + excerpt + "</p>" if excerpt else ""}
    </li>"""
    if year is not None:
        groups += "\n    </ul>"

    return _shell(SITE_TITLE, "/", groups, active_nav="index")


def render_post(meta: dict, html_body: str, slug: str, description: str = SITE_DESC) -> str:
    title = meta.get("title", slug)
    date_fmt = fmt_date(parse_date(meta.get("date", ""))) if meta.get("date") else ""
    date_line = f'<p class="post-meta">{date_fmt}</p>' if date_fmt else ""
    body = f"""
    <a class="back-link" href="{BASE_URL}/">← All posts</a>
    <article>
      <header class="post-header">
        {date_line}
        <h1>{html.escape(title)}</h1>
      </header>
      <div class="prose">
        {html_body}
      </div>
    </article>"""
    return _shell(title, f"/posts/{slug}.html", body, description=description)


def render_about(html_body: str) -> str:
    body = f"""
    <p class="page-eyebrow">About</p>
    <div class="prose">
      {html_body}
    </div>"""
    return _shell("About", "/about.html", body, active_nav="about")


def render_cv(html_body: str) -> str:
    body = f"""
    <div class="cv">
      {html_body}
    </div>"""
    return _shell("CV", "/cv.html", body, active_nav="cv")


def render_talks_index(talks: list[dict]) -> str:
    items = ""
    for t in talks:
        desc = html.escape(t.get("description", ""))
        event = html.escape(t.get("event", ""))
        items += f"""
    <li class="post-list-item">
      <h2 class="post-list-title"><a href="{BASE_URL}/talks/{t["slug"]}/index.html">{html.escape(t["title"])}</a></h2>
      {"<p class='talk-event'>" + event + "</p>" if event else ""}
      {"<p class='post-excerpt'>" + desc + "</p>" if desc else ""}
    </li>"""

    body = f"""
    <h1 class="page-title">Talks</h1>
    <ul class="post-list">{items}
    </ul>"""
    return _shell("Talks", "/talks/index.html", body, active_nav="talks")


def render_talk(meta: dict, html_body: str, slug: str, talk_slug: str) -> str:
    title = meta.get("title", slug)
    body = f"""
    <a class="back-link" href="{BASE_URL}/talks/index.html">← All talks</a>
    <article>
      <header class="post-header">
        <h1>{html.escape(title)}</h1>
      </header>
      <div class="prose">
        {html_body}
      </div>
    </article>"""
    return _shell(title, f"/talks/{talk_slug}/{slug}.html", body)


# ── Excerpt extraction ────────────────────────────────────────────────────────

def make_excerpt(html_body: str, words: int = 30) -> str:
    """Plain-text excerpt from the first paragraph of rendered HTML."""
    m = re.search(r"<p>(.*?)</p>", html_body, re.S)
    if not m:
        return ""
    text = html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))
    tokens = text.split()
    excerpt = " ".join(tokens[:words]).rstrip(".,;:")
    return excerpt + "…" if len(tokens) > words else excerpt


# ── RSS feed ──────────────────────────────────────────────────────────────────

def render_feed(posts: list[dict]) -> str:
    esc = html.escape
    items = ""
    for p in posts[:FEED_LIMIT]:
        dt = p["date"] if p["date"].tzinfo else p["date"].replace(tzinfo=timezone.utc)
        link = f"{SITE_URL}/posts/{p['slug']}.html"
        items += f"""
    <item>
      <title>{esc(p["title"])}</title>
      <link>{link}</link>
      <guid>{link}</guid>
      <pubDate>{format_datetime(dt)}</pubDate>
      <description>{esc(p["excerpt"])}</description>
    </item>"""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{esc(SITE_TITLE)}</title>
    <link>{SITE_URL}/</link>
    <description>{esc(SITE_DESC)}</description>
    <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml"/>{items}
  </channel>
</rss>
"""


# ── Build ─────────────────────────────────────────────────────────────────────

def build():
    # Clean dist
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir()

    # Copy styles
    styles_dir = DIST_DIR / "styles"
    styles_dir.mkdir()
    shutil.copy(STYLES_SRC, styles_dir / "main.css")

    # Copy static assets if present
    if STATIC_SRC.exists():
        for item in STATIC_SRC.iterdir():
            dest = DIST_DIR / item.name
            if item.is_dir():
                shutil.copytree(item, dest)
            else:
                shutil.copy(item, dest)

    posts = []

    # Build posts
    posts_out = DIST_DIR / "posts"
    posts_out.mkdir()

    for md_file in sorted(POSTS_DIR.glob("*.md"), reverse=True):
        text = md_file.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text, md_file, required=True)

        if meta.get("draft", "false").lower() == "true":
            continue

        for field in ("title", "date"):
            if not meta.get(field):
                raise SystemExit(f"{md_file}: missing required frontmatter field '{field}'")
        dt = parse_date(meta["date"])
        if dt == datetime.min:
            raise SystemExit(f"{md_file}: unparseable date '{meta['date']}'")

        slug = md_file.stem
        html_body = to_html(body)
        excerpt = meta.get("description") or make_excerpt(html_body)

        (posts_out / f"{slug}.html").write_text(
            render_post(meta, html_body, slug, excerpt or SITE_DESC), encoding="utf-8"
        )

        posts.append({
            "slug": slug,
            "title": meta.get("title", slug),
            "date": dt,
            "date_fmt": fmt_date(dt),
            "excerpt": excerpt,
        })
        print(f"  post: /posts/{slug}.html")

    # Sort posts newest-first
    posts.sort(key=lambda p: p["date"], reverse=True)

    # Build about
    about_md = ABOUT_DIR / "index.md"
    if about_md.exists():
        text = about_md.read_text(encoding="utf-8")
        _, body = parse_frontmatter(text, about_md)
        (DIST_DIR / "about.html").write_text(render_about(to_html(body)), encoding="utf-8")
        print("  page: /about.html")

    # Build CV
    global CV_PUBLISHED
    cv_md = CV_DIR / "index.md"
    if cv_md.exists():
        text = cv_md.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text, cv_md)
        if meta.get("draft", "false").lower() != "true":
            CV_PUBLISHED = True
            (DIST_DIR / "cv.html").write_text(render_cv(to_html(body)), encoding="utf-8")
            print("  page: /cv.html")
        else:
            print("  skip: /cv.html (draft)")

    # Build talks
    talks = []
    if TALKS_DIR.exists():
        talks_out = DIST_DIR / "talks"
        talks_out.mkdir()

        for talk_dir in sorted(TALKS_DIR.iterdir()):
            if not talk_dir.is_dir():
                continue
            
            talk_slug = talk_dir.name
            talk_dist = talks_out / talk_slug
            talk_dist.mkdir()

            # Find index.md for talk metadata
            index_md = talk_dir / "index.md"
            talk_meta = {}
            if index_md.exists():
                text = index_md.read_text(encoding="utf-8")
                talk_meta, _ = parse_frontmatter(text, index_md)

            # Process all markdown files in the talk directory
            for md_file in sorted(talk_dir.glob("*.md")):
                text = md_file.read_text(encoding="utf-8")
                meta, body = parse_frontmatter(text, md_file)

                if meta.get("draft", "false").lower() == "true":
                    continue

                slug = md_file.stem
                html_body = to_html(body)

                (talk_dist / f"{slug}.html").write_text(
                    render_talk(meta, html_body, slug, talk_slug), encoding="utf-8"
                )
                print(f"  talk: /talks/{talk_slug}/{slug}.html")

            # Add to talks list for index
            talks.append({
                "slug": talk_slug,
                "title": talk_meta.get("title", talk_slug.replace("-", " ").title()),
                "description": talk_meta.get("description", ""),
                "event": talk_meta.get("event", ""),
            })

        # Build talks index
        (talks_out / "index.html").write_text(render_talks_index(talks), encoding="utf-8")
        print("  page: /talks/")

    # Build feed
    (DIST_DIR / "feed.xml").write_text(render_feed(posts), encoding="utf-8")
    print("  page: /feed.xml")

    # Build index
    (DIST_DIR / "index.html").write_text(render_index(posts), encoding="utf-8")
    print("  page: /")

    print(f"\nBuild complete -> {DIST_DIR}/")


# ── Scaffold ──────────────────────────────────────────────────────────────────

def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def new_post(title: str, slug: str | None = None) -> Path:
    """Create posts/<slug>.md as a draft and return its path."""
    title = title.strip()
    if not title:
        raise SystemExit("error: a title is required, e.g. build.py new \"My Post\"")
    slug = slugify(slug or title)
    if not slug:
        raise SystemExit("error: could not derive a slug from the title; pass --slug")
    path = POSTS_DIR / f"{slug}.md"
    if path.exists():
        raise SystemExit(f"error: {path} already exists")
    today = datetime.now().strftime("%Y-%m-%d")
    POSTS_DIR.mkdir(exist_ok=True)
    path.write_text(
        f'---\ntitle: "{title}"\ndate: {today}\ndescription:\ndraft: true\n---\n\nWrite your post here.\n',
        encoding="utf-8",
    )
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build the site, or scaffold a post.")
    sub = parser.add_subparsers(dest="cmd")
    new = sub.add_parser("new", help="create a draft post in posts/")
    new.add_argument("title", nargs="?", default="")
    new.add_argument("--slug", help="filename slug (default: derived from the title)")
    args = parser.parse_args()
    if args.cmd == "new":
        print(new_post(args.title, args.slug))
    else:
        build()
