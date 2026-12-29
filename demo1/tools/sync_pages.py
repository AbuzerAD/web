#!/usr/bin/env python3
"""Build demo1's inner pages from the live site's pages.

Copies every case study (work/*.html), logos.html, ai-first-design.html and
project.html into demo1/, then for each page:
  - repoints shared images, PDFs and base CSS/JS at the live site's assets/
  - adds the Astryx tokens, the Astryx theme, the motion layer and Figtree
  - applies the design-skill HTML fixes used on demo1's homepage
    (no eyebrows, no accented headline words, no middle-dot meta strings,
    no arrows glued to links, no placeholder names)

Links to the one-page anchors (index.html#contact) are repointed at demo1's topic pages.
Re-run after changing any live page:  python3 -I demo1/tools/sync_pages.py
demo1/index.html is edited by hand and is not touched here.
"""
import glob
import os
import re

SITE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEMO = os.path.join(SITE, "demo1")

PAGES = sorted(glob.glob(os.path.join(SITE, "work", "*.html"))) + [
    os.path.join(SITE, n) for n in ("logos.html", "ai-first-design.html", "project.html")
]

FONT = '<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400..700&display=swap" rel="stylesheet" />'


def fix_paths(html, depth):
    """depth 0 = page sits in demo1/, 1 = in demo1/work/."""
    up = "../" * (depth + 1)  # from the demo page back to the live site root
    if depth == 0:
        # assets/... -> ../assets/...  (in attributes, url(), srcset lists)
        html = re.sub(r'(?<=["\'(\s,])assets/', up + "assets/", html)
    else:
        html = re.sub(r'(?<=["\'(\s,])\.\./assets/', up + "assets/", html)
    return html


def add_theme(html, depth):
    pre = "../" * depth
    html = re.sub(r'<link href="https://fonts\.googleapis\.com/css2\?family=Inter[^"]*" rel="stylesheet" />', FONT, html)
    if 'name="robots"' not in html:
        html = re.sub(r'(<meta name="viewport"[^>]*>)', r'\1\n<meta name="robots" content="noindex" />', html, count=1)
    links = (f'<link rel="stylesheet" href="{pre}astryx/tokens.css" />\n'
             f'<link rel="stylesheet" href="{pre}astryx/astryx-theme.css" />\n'
             f'<link rel="stylesheet" href="{pre}astryx/pages.css" />\n'
             f'<link rel="stylesheet" href="{pre}astryx/motion.css" />')
    last_css = list(re.finditer(r'<link rel="stylesheet" href="[^"]+" />', html))[-1]
    html = html[: last_css.end()] + "\n" + links + html[last_css.end():]
    html = html.replace("</body>", f'<script src="{pre}astryx/motion.js"></script>\n</body>', 1)
    html = re.sub(r'<meta name="theme-color" content="[^"]*"', '<meta name="theme-color" content="#F1F4F7"', html)
    return html


def text_only(html, fn):
    """Apply fn to text between tags, leaving tags and attributes alone."""
    parts = re.split(r"(<[^>]+>)", html)
    in_skip = False
    for i, p in enumerate(parts):
        if p.startswith("<"):
            m = re.match(r"<\s*(/?[a-zA-Z]+)", p)
            tag = m.group(1).lower() if m else ""
            if tag in ("script", "style"):
                in_skip = True
            elif tag in ("/script", "/style"):
                in_skip = False
            continue
        if not in_skip:
            parts[i] = fn(p)
    return "".join(parts)


def skill_fixes(html):
    # Eyebrows and kickers above headings (Hallmark 54)
    html = re.sub(r'\s*<p class="(?:eyebrow|cs-kicker|cta-band__kicker|cs-section__kicker|case-card__kicker|af-badge)[^"]*">.*?</p>', "", html, flags=re.S)
    # Accented words inside headings, as <em> or a bare <span> (Hallmark 38iii)
    html = re.sub(r"<h[12][^>]*>.*?</h[12]>", lambda m: re.sub(r"</?em>|<span>|</span>", "", m.group(0)), html, flags=re.S)
    # Hand-drawn window dots on diagrams (Hallmark 47a)
    html = re.sub(r'<span class="af-shape__dots"[^>]*>(?:<i></i>)*</span>', "", html)
    # Arrows glued to links and buttons (Hallmark 63); external-link icons stay
    html = re.sub(r'\s*<svg class="ico"[^>]*><use href="#i-arrow"\s*/></svg>\s*', " ", html)
    # Middle-dot meta strings (Hallmark 63), visible text only
    html = text_only(html, lambda t: t.replace(" · ", ", "))
    # Placeholder names (Hallmark 19)
    html = html.replace('placeholder="Jane Smith"', 'placeholder="First and last name"')
    html = html.replace('placeholder="jane@company.com"', 'placeholder="name@company.com"')
    return html


# demo1 has a page per topic; the live site is one long page with anchors.
TOPIC_PAGES = {"work": "work.html", "hire": "about.html", "skills": "about.html#skills", "craft": "craft.html",
               "experience": "experience.html", "process": "approach.html", "contact": "contact.html"}


def relink(html, depth, rel):
    pre = "../" * depth
    # index.html#section -> the topic's own page
    for anchor, page in TOPIC_PAGES.items():
        html = html.replace(f'href="{pre}index.html#{anchor}"', f'href="{pre}{page}"')
    # Masthead: Work, Craft and Approach open their topic pages, like on the demo home
    html = re.sub(r'href="(?:\.\./)?work/index\.html"(\s+class="nav__link)', rf'href="{pre}work.html"\1', html)
    html = re.sub(r'href="(?:\.\./)?logos\.html"(\s+class="nav__link)', rf'href="{pre}craft.html"\1', html)
    html = re.sub(r'href="(?:\.\./)?ai-first-design\.html"(\s+class="nav__link)', rf'href="{pre}approach.html"\1', html)
    # Highlight the topic this page belongs to
    current = {"logos.html": "craft.html", "ai-first-design.html": "approach.html"}.get(rel, "work.html")
    html = re.sub(r'class="nav__link is-current"( aria-current="[^"]*")?', 'class="nav__link"', html)
    html = re.sub(r'(<a href="(?:\.\./)?%s") class="nav__link"' % re.escape(current), r'\1 class="nav__link is-current" aria-current="page"', html, count=1)
    return html


def main():
    os.makedirs(os.path.join(DEMO, "work"), exist_ok=True)
    for src in PAGES:
        rel = os.path.relpath(src, SITE)
        depth = rel.count("/")
        with open(src, encoding="utf-8") as f:
            html = f.read()
        html = fix_paths(html, depth)
        html = add_theme(html, depth)
        html = skill_fixes(html)
        html = relink(html, depth, rel)
        dst = os.path.join(DEMO, rel)
        with open(dst, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"demo1/{rel}")
    print(f"{len(PAGES)} pages synced")


if __name__ == "__main__":
    main()
