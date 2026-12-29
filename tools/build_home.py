#!/usr/bin/env python3
"""Rebuild the home page from the topic pages.

Home highlights, in order:
  1. Hero banner     kept as it is in index.html
  2. Introduction    the About intro and career arc, from about.html (#hire)
  3. Current job     the current role, from experience.html (the exp--current item)
  4. Skills          the skill cards, from about.html (#skills)
  5. Hobbies         the "Off the clock" list, from the footer

Every word comes from those pages, so edit the topic page and re-run:

    python3 -I tools/build_home.py            # live site
    python3 -I tools/build_home.py demo1      # demo copy

The masthead, footer and the old-link forwarding script in index.html stay as they are.
"""
import html as htmllib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, sys.argv[1]) if len(sys.argv) > 1 else ROOT


def read(name):
    with open(os.path.join(SITE, name), encoding="utf-8") as f:
        return f.read()


def section(page, sid):
    m = re.search(r'\n  <section[^>]*id="%s"[^>]*>.*?\n  </section>' % sid, page, re.S)
    if not m:
        raise SystemExit(f"{sid} not found")
    return m.group(0)


def text(fragment):
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()


index = read("index.html")
about = read("about.html")
experience = read("experience.html")

main_open = index.index('<main id="main">') + len('<main id="main">')
main_close = index.index("</main>")
pre, post = index[:main_open], index[main_close:]
hero = section(index, "home")
# Keep a promo banner (e.g. the Guitary one) that sits right under the hero
_promo = re.search(r'\n  <!-- =+ [A-Z ]+ =+ -->\n  <section class="promo".*?\n  </section>\n', index, re.S)
hero += ("\n" + _promo.group(0).rstrip("\n")) if _promo else ""

uses_eyebrows = '<p class="eyebrow">' in about  # the live design labels sections; the demo does not


def eyebrow(label):
    return f'\n        <p class="eyebrow">{label}</p>' if uses_eyebrows else ""


def head_from(block, level="h2"):
    """The section-head of a topic page, with its title set at the given level."""
    head = re.search(r'<header class="section-head[^"]*">.*?</header>', block, re.S).group(0)
    return re.sub(r"<h1([^>]*)>(.*?)</h1>", rf"<{level}\1>\2</{level}>", head, flags=re.S)


# ---------- 2. Introduction ----------
hire = section(about, "hire")
intro_head = head_from(hire)
arc = re.search(r'<ol class="arc[^"]*">.*?</ol>', hire, re.S).group(0)
intro = f"""

  <section class="section home-intro" id="intro" aria-labelledby="intro-title">
    <div class="container">
      {intro_head.replace("<h2", '<h2 id="intro-title"', 1)}

      {arc}

      <p class="home-more reveal"><a class="section-head__link" href="about.html">More about me</a></p>
    </div>
  </section>"""

# ---------- 3. Current job ----------
job = re.search(r'<li class="exp exp--current.*?\n        </li>', experience, re.S).group(0)
role = text(re.search(r'<span class="exp__role">(.*?)<span class="exp__now"', job, re.S).group(1))
org_html = re.search(r'<span class="exp__org">(.*?)</span>\s*<span class="exp__summary"', job, re.S).group(1)
company = text(org_html.split("<span")[0])
org_line = text(org_html)
dates = text(re.search(r'<span class="exp__dates">(.*?)</span>', job, re.S).group(1))
summary = text(re.search(r'<span class="exp__summary">(.*?)</span>', job, re.S).group(1))
metric = re.search(r'<span class="exp__metric"><strong>(.*?)</strong>(.*?)</span>', job, re.S)
achievement = re.search(r'<span class="achievement__label">[^<]*</span>(.*?)</p>', job, re.S)
achievement = text(achievement.group(1)) if achievement else ""
what = re.findall(r"<li>(.*?)</li>", re.search(r'<div class="exp__what">.*?</ul>', job, re.S).group(0), re.S)[:3]

now = f"""

  <section class="section section--tint home-now" id="now" aria-labelledby="now-title">
    <div class="container">
      <header class="section-head reveal">{eyebrow("Now")}
        <h2 id="now-title">{role} at {company}</h2>
        <p class="section-lede">{summary}</p>
      </header>

      <article class="now-card reveal">
        <div class="now-card__main">
          <p class="now-card__meta"><span>{dates}</span><span>{org_line}</span></p>
          <p class="now-card__achievement"><strong>Key achievement:</strong> {achievement}</p>
          <ul class="now-card__list">
{chr(10).join(f"            <li>{text(w)}</li>" for w in what)}
          </ul>
          <div class="now-card__actions">
            <a class="btn btn--mint" href="experience.html">Full experience</a>
            <a class="btn btn--ghost" href="work.html">See the Ford work</a>
          </div>
        </div>
        <p class="now-card__stat"><strong>{text(metric.group(1))}</strong><span>{text(metric.group(2))}</span></p>
      </article>
    </div>
  </section>"""

# ---------- 4. Skills ----------
skills_block = section(about, "skills")
skills_head = head_from(skills_block)
grid = re.search(r'<div class="skill-grid"[^>]*>.*?\n      </div>', skills_block, re.S).group(0)
grid = grid.replace('id="skill-grid"', "", 1).replace('<div class="skill-grid" >', '<div class="skill-grid">')
skills = f"""

  <section class="section home-skills" id="skills-home" aria-labelledby="skills-title">
    <div class="container">
      {skills_head.replace("<h2", '<h2 id="skills-title"', 1)}

      {grid}

      <p class="home-more reveal"><a class="section-head__link" href="about.html#skills">Skills and toolkit</a></p>
    </div>
  </section>"""

# ---------- 5. Hobbies ----------
hobby_line = text(re.search(r'<p class="footer__hobbies">(.*?)</p>', index, re.S).group(1))
label, _, items = hobby_line.partition(":")
hobbies = [h.strip().rstrip(".") for h in items.split(",") if h.strip()]
hobby_items = "\n".join(f'        <li class="hobby reveal">{h[0].upper() + h[1:]}</li>' for h in hobbies)
hobby_section = f"""

  <section class="section section--tint home-hobbies" id="hobbies" aria-labelledby="hobbies-title">
    <div class="container">
      <header class="section-head reveal">{eyebrow("Hobbies")}
        <h2 id="hobbies-title">{label.strip()}</h2>
      </header>
      <ul class="hobbies">
{hobby_items}
      </ul>
    </div>
  </section>
"""

home = pre + hero + intro + now + skills + hobby_section + post
with open(os.path.join(SITE, "index.html"), "w", encoding="utf-8") as f:
    f.write(home)
print(f"{os.path.relpath(os.path.join(SITE, 'index.html'), ROOT)}: hero, intro, {role} at {company}, "
      f"{grid.count('<article')} skills, {len(hobbies)} hobbies")
