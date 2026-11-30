#!/usr/bin/env python3
"""
Generate the static case-study pages and the logo gallery.

Run from the repository root:

    python3 tools/build.py

Inputs
  data/projects.js   window.PROJECTS = [...]  (source of truth for the work grid)
  tools/logos.json   Dribbble shot metadata for the logo gallery

Outputs
  work/index.html             index of all case studies
  work/<id>.html              one page per project
  logos.html                  logo gallery
"""

import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_VERSION = "20261129b"

# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return fh.read()


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(content)


def esc(value):
    return html.escape(str(value), quote=True)


def load_projects():
    raw = read("data/projects.js")
    start = raw.index("window.PROJECTS = ") + len("window.PROJECTS = ")
    end = raw.rindex(";")
    return json.loads(raw[start:end])


def sprite():
    """Take the icon symbols the case pages need from index.html."""
    index = read("index.html")
    block = re.search(r'<svg class="svg-sprite".*?</svg>', index, re.S).group(0)
    wanted = [
        "i-arrow",
        "i-external",
        "i-sun",
        "i-moon",
        "i-up",
        "i-spark",
        "i-close",
        "i-down",
        "i-dribbble",
        "i-behance",
        "i-check",
    ]
    symbols = re.findall(r"<symbol .*?</symbol>", block, re.S)
    keep = [s for s in symbols if re.search(r'id="([^"]+)"', s).group(1) in wanted]
    return (
        '<svg class="svg-sprite" aria-hidden="true" focusable="false"><defs>'
        + "".join(keep)
        + "</defs></svg>"
    )


def brand_svg():
    """Inline the logo, tinted with currentColor so it works in both themes."""
    index = read("index.html")
    svg = re.search(r'<svg class="brand__mark".*?</svg>', index, re.S).group(0)
    svg = svg.replace('fill="#003049"', 'fill="currentColor"')
    svg = svg.replace('aria-label="Abuzer"', 'aria-label="Abuzer Ditta"')
    return svg


def head(title, description, rel="../", extra_schema=None, extra_css=""):
    schema = ""
    if extra_schema:
        schema = (
            '<script type="application/ld+json">\n'
            + json.dumps(extra_schema, ensure_ascii=False, indent=2)
            + "\n</script>\n"
        )
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}" />
<meta name="theme-color" content="#f4f7fd" />
<meta property="og:title" content="{esc(title)}" />
<meta property="og:description" content="{esc(description)}" />
<meta property="og:type" content="article" />
<script>
  (function () {{
    try {{
      var saved = localStorage.getItem("ad-theme");
      if (saved === "dark" || saved === "light") document.documentElement.dataset.theme = saved;
    }} catch (e) {{}}
  }})();
</script>
{schema}<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E %3Crect width=%2732%27 height=%2732%27 rx=%279%27 fill=%27%23050c18%27/%3E %3Cg transform=%27translate(7,3) scale(1.35)%27 fill=%27%23d62828%27%3E %3Cpath d=%27M4.46,12.98c-.64-.21-.91-.57-.91-1.21v-3.07c0-.6.27-.76.9-.56l3.76,1.22v-2.84l-3.76-1.22c-2.45-.79-3.75.08-3.75,2.51v3c0,2.48,1.29,4.22,3.72,5l6.4,2.07v-2.83l-6.38-2.06Z%27/%3E %3Cpath d=%27M2.15,.73v2.84l6.38,2.06c.64.21.91.57.91,1.21v3.07c0,.6-.27.76-.9.56l-3.76-1.22v2.84l3.76,1.22c2.45.79,3.74-.08,3.74-2.51v-3c0-2.48-1.29-4.21-3.72-5L2.15,.73Z%27/%3E %3C/g%3E %3C/svg%3E" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="{rel}styles.css?v={ASSET_VERSION}" />
<link rel="stylesheet" href="{rel}assets/case.css?v={ASSET_VERSION}" />
{extra_css}</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
"""


def header(rel="../", current=""):
    def cls(name):
        return "nav__link is-current" if name == current else "nav__link"

    return f"""{sprite()}
<header class="site-header">
  <div class="container header__inner">
    <a class="brand" href="{rel}index.html" aria-label="Abuzer Ditta — home">
      {brand_svg()}
    </a>

    <nav class="nav" id="site-nav" aria-label="Primary">
      <a href="{rel}index.html#work" class="{cls('work')}">Work</a>
      <a href="{rel}index.html#experience" class="{cls('experience')}">Experience</a>
      <a href="{rel}index.html#skills" class="{cls('skills')}">Skills</a>
      <a href="{rel}ai-first-design.html" class="{cls('ai-first')}">AI-First</a>
      <a href="{rel}logos.html" class="{cls('logos')}">Logos</a>
      <a href="{rel}index.html#contact" class="{cls('contact')}">Contact</a>
    </nav>

    <div class="header__actions">
      <button class="icon-btn" type="button" id="theme-toggle" aria-label="Switch to dark theme" aria-pressed="false">
        <svg class="ico ico--sun" aria-hidden="true"><use href="#i-sun"/></svg>
        <svg class="ico ico--moon" aria-hidden="true"><use href="#i-moon"/></svg>
      </button>
      <a class="btn btn--sm btn--header" href="{rel}index.html#contact">Let's talk <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>
      <button class="nav-toggle" type="button" id="nav-toggle" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu">
        <span></span><span></span><span></span>
      </button>
    </div>
  </div>
</header>
"""


def footer(rel="../"):
    return f"""<footer class="site-footer">
  <div class="container footer__inner">
    <div class="footer__brand">
      {brand_svg()}
      <div>
        <p class="footer__name">Abuzer Ditta</p>
        <p class="footer__copy">© <span id="year">2026</span> · Designed and built by me.</p>
      </div>
    </div>

    <p class="footer__hobbies">Off the clock: guitar, badminton, films, sketching, swimming, motion, photography, travel.</p>

    <div class="footer__links">
      <a href="{rel}index.html#work">Work</a>
      <a href="{rel}work/index.html">Case studies</a>
      <a href="{rel}ai-first-design.html">AI-First</a>
      <a href="{rel}logos.html">Logos</a>
      <a href="{rel}index.html#contact">Contact</a>
      <a href="https://www.linkedin.com/in/abuzerad" target="_blank" rel="noopener">LinkedIn <svg class="ico" aria-hidden="true"><use href="#i-external"/></svg></a>
    </div>
  </div>
</footer>

<script src="{rel}assets/case.js?v={ASSET_VERSION}"></script>
</body>
</html>
"""


def tile(project, rel):
    """Gradient placeholder for projects without artwork."""
    initials = esc(project.get("initials") or project["title"][:2].upper())
    colors = project.get("tile") or ["#1b4fd8", "#0a1424"]
    return (
        f'<div class="case-card__tile" style="background:linear-gradient(140deg,{colors[0]},{colors[1]})">'
        f"{initials}</div>"
    )


def media(project, rel, klass="case-card__media"):
    image = project.get("image")
    if image:
        return (
            f'<div class="{klass}"><img src="{rel}{esc(image)}" alt="{esc(project.get("alt", project["title"]))}" '
            f'loading="lazy" decoding="async" /></div>'
        )
    return f'<div class="{klass}">{tile(project, rel)}</div>'


# --------------------------------------------------------------------------
# case study page
# --------------------------------------------------------------------------


def case_page(project, index, projects):
    rel = "../"
    pid = project["id"]
    title = project["title"]
    client = project["client"]
    cat_label = project["catLabel"]
    summary = project["summary"]
    overview = project["overview"]
    achievement = project.get("achievement", "")
    scope = project.get("scope", [])
    link = project.get("link", "")
    link_label = project.get("linkLabel", "Behance")

    next_project = projects[(index + 1) % len(projects)]
    related = [projects[(index + offset) % len(projects)] for offset in (1, 2, 3)]

    toc = ['<a href="#overview">Overview</a>']
    if scope:
        toc.append('<a href="#scope">Scope</a>')
    if project.get("sections"):
        toc.append('<a href="#detail">Project detail</a>')
    if project.get("gallery"):
        toc.append('<a href="#gallery">Gallery</a>')

    body = [
        f'<section class="cs-section" id="overview">'
        f"<h2>Overview</h2><p>{esc(overview)}</p></section>"
    ]

    if achievement:
        body.append(
            '<div class="achievement">'
            '<span class="achievement__icon" aria-hidden="true">'
            '<svg class="ico"><use href="#i-spark"/></svg></span>'
            "<p><span class=\"achievement__label\">Key achievement</span>"
            f"{esc(achievement)}</p></div>"
        )

    if scope:
        items = "".join(f"<li>{esc(item)}</li>" for item in scope)
        body.append(
            f'<section class="cs-section" id="scope"><h2>Scope &amp; responsibilities</h2>'
            f'<ul class="cs-list">{items}</ul></section>'
        )

    for section in project.get("sections") or []:
        parts = [f'<section class="cs-section" id="detail">']
        if section.get("title"):
            parts.append(f"<h2>{esc(section['title'])}</h2>")
        for paragraph in section.get("body") or []:
            parts.append(f"<p>{esc(paragraph)}</p>")
        if section.get("items"):
            parts.append(
                '<ul class="cs-list">'
                + "".join(f"<li>{esc(item)}</li>" for item in section["items"])
                + "</ul>"
            )
        parts.append("</section>")
        body.append("".join(parts))

    gallery = project.get("gallery") or []
    if gallery:
        figures = "".join(
            f'<figure><img src="{rel}{esc(item["image"])}" alt="{esc(item.get("alt", ""))}" '
            f'loading="lazy" decoding="async" />'
            + (f"<figcaption>{esc(item['caption'])}</figcaption>" if item.get("caption") else "")
            + "</figure>"
            for item in gallery
        )
        body.append(
            f'<section class="cs-section" id="gallery"><h2>Gallery</h2>'
            f'<div class="cs-gallery">{figures}</div></section>'
        )

    external = ""
    if link:
        external = (
            f'<a class="btn btn--ghost" href="{esc(link)}" target="_blank" rel="noopener">'
            f'View on {esc(link_label)} <svg class="ico" aria-hidden="true"><use href="#i-external"/></svg></a>'
        )

    cover = ""
    if project.get("image"):
        cover = (
            f'<figure class="cs-cover container">'
            f'<img src="{rel}{esc(project["image"])}" alt="{esc(project.get("alt", title))}" '
            f'fetchpriority="high" decoding="async" />'
            f"</figure>"
        )
    else:
        colors = project.get("tile") or ["#1b4fd8", "#0a1424"]
        cover = (
            f'<figure class="cs-cover container">'
            f'<div class="case-card__tile" style="aspect-ratio:16/9;border-radius:var(--radius-lg);'
            f'background:linear-gradient(140deg,{colors[0]},{colors[1]});font-size:56px">'
            f'{esc(project.get("initials") or title[:2].upper())}</div>'
            f"</figure>"
        )

    related_cards = "".join(
        f'<a class="cs-card" href="{p["id"]}.html">'
        + media(p, rel)
        + f'<span class="cs-card__title">{esc(p["title"])}</span>'
        + f'<span class="cs-card__meta">{esc(p["catLabel"])}</span></a>'
        for p in related
    )

    schema = {
        "@context": "https://schema.org",
        "@type": "CreativeWork",
        "name": title,
        "about": client,
        "description": summary,
        "creator": {"@type": "Person", "name": "Abuzer Ditta"},
    }

    return (
        head(f"{title} — Case study · Abuzer Ditta", summary, rel, schema)
        + header(rel, "work")
        + f"""<main id="main" class="page-main">
  <article>
    <header class="cs-hero">
      <div class="container">
        <a class="cs-back" href="./index.html">
          <svg class="ico" aria-hidden="true" style="transform:rotate(180deg)"><use href="#i-arrow"/></svg>
          All case studies
        </a>
        <p class="cs-kicker">{esc(client)} · {esc(cat_label)}</p>
        <h1 class="cs-title">{esc(title)}</h1>
        <p class="cs-lede">{esc(summary)}</p>
        <dl class="cs-facts">
          <div><dt>Client</dt><dd>{esc(client)}</dd></div>
          <div><dt>Role</dt><dd>{esc(project.get("role", ""))}</dd></div>
          <div><dt>Tools</dt><dd>{esc(project.get("tools", ""))}</dd></div>
          <div><dt>Discipline</dt><dd>{esc(cat_label)}</dd></div>
        </dl>
      </div>
    </header>

    {cover}

    <div class="container cs-layout">
      <aside class="cs-aside">
        <h2>On this page</h2>
        <nav class="cs-toc" aria-label="On this page">
          {"".join(toc)}
        </nav>
        {external}
      </aside>

      <div class="cs-body">
        {"".join(body)}
      </div>
    </div>
  </article>

  <nav class="cs-next" aria-label="Next case study">
    <div class="container cs-next__inner">
      <div>
        <p class="cs-next__label">Next case study</p>
        <a class="cs-next__link" href="{next_project["id"]}.html">
          {esc(next_project["title"])}
          <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg>
        </a>
      </div>
      <a class="btn btn--ghost" href="./index.html">All case studies</a>
    </div>
  </nav>

  <section class="cs-related container">
    <h2>More work</h2>
    <div class="cs-cards">{related_cards}</div>
  </section>
</main>
"""
        + footer(rel)
    )


# --------------------------------------------------------------------------
# case study index
# --------------------------------------------------------------------------


def cases_index(projects):
    rel = "../"
    cards = []
    for project in projects:
        cards.append(
            f'<a class="case-card" href="{project["id"]}.html">'
            + media(project, rel)
            + f'<p class="case-card__kicker">{esc(project["client"])} · {esc(project["catLabel"])}</p>'
            + f'<h2 class="case-card__title">{esc(project["title"])}</h2>'
            + f'<p class="case-card__summary">{esc(project["summary"])}</p>'
            + '<span class="case-card__cta">Read case study <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></span>'
            + "</a>"
        )

    return (
        head(
            "Case studies — Abuzer Ditta",
            "In-depth case studies across product design, platforms, mobile apps and brand identity work.",
            rel,
        )
        + header(rel, "work")
        + f"""<main id="main" class="page-main">
  <section class="cases-hero container">
    <p class="cs-kicker">The work</p>
    <h1>Case studies, in depth.</h1>
    <p>Long-form write-ups of selected projects — the problem, the decisions and what changed. Open any card for the full story.</p>
  </section>

  <section class="container">
    <div class="cases-grid">
      {"".join(cards)}
    </div>
  </section>
</main>
"""
        + footer(rel)
    )


# --------------------------------------------------------------------------
# logo gallery
# --------------------------------------------------------------------------


def humanise(slug):
    words = re.sub(r"[-_]+", " ", slug).strip().split()
    return " ".join(w if w.isupper() else w[:1].upper() + w[1:] for w in words)


def logos_page():
    shots = json.load(open(os.path.join(ROOT, "tools/logos.json"), encoding="utf-8"))
    shots.sort(key=lambda shot: int(shot["id"]), reverse=True)
    tiles = []
    for shot in shots:
        name = (shot.get("title") or humanise(shot["slug"])).strip()
        path = f"assets/logos/{shot['id']}-{shot['slug']}.webp"
        tiles.append(
            f'<a class="logo-tile" href="{esc(shot["url"])}" target="_blank" rel="noopener">'
            f'<img src="{path}" alt="{esc(shot.get("alt") or name)}" loading="lazy" decoding="async" />'
            f"<span>{esc(name)}</span></a>"
        )

    return (
        head(
            "Logos & marks — Abuzer Ditta",
            "Logo, icon and calligraphy work from the Dribbble archive.",
            "",
        )
        + header("", "logos")
        + f"""<main id="main" class="page-main">
  <section class="logos-hero container">
    <p class="cs-kicker">Logos &amp; marks</p>
    <h1>Marks, icons and letterforms.</h1>
    <p>Logo design, app icons and calligraphy from the studio archive. Click any mark to open it on Dribbble.</p>
    <span class="logos-count">{len(shots)} marks · Dribbble</span>
  </section>

  <section class="container">
    <div class="logos-grid">
      {"".join(tiles)}
    </div>
  </section>
</main>
"""
        + footer("")
    )


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------


def ai_first_page():
    trad = [
        ("Brief &amp; scope", "Workshops, requirements and estimates. The scope is agreed before anything is seen.", "Brief"),
        ("Research", "Interviews, analytics and competitive review run as a phase of their own.", "Insight deck"),
        ("Define", "Personas, journeys and task flows turn the insight into structure.", "Flow map"),
        ("Design", "Wireframes first, then high-fidelity UI produced in a design file.", "Screens"),
        ("Prototype &amp; test", "A clickable prototype is built once the design is signed off.", "Findings"),
        ("Handoff &amp; build", "Specs, redlines and dev QA. The build starts after the design ends.", "Release"),
    ]
    new = [
        ("Frame", "One page: the user, the job, the constraint and the success signal. Interviews and tickets summarised into themes.", "Problem frame"),
        ("Explore", "Many directions at once: flows, copy, layouts and edge states, generated and then cut.", "Options"),
        ("Curate", "Choose by evidence, brand and feasibility. Record why the rest died.", "Decision log"),
        ("Make", "A working prototype in code, with real content and real states, not a picture of one.", "Live prototype"),
        ("Test", "Users react to the real thing, and analytics are wired in from the first session.", "Signal"),
        ("Ship &amp; tune", "Tokens, components and prompts live with the code. Iterate on usage, not opinion.", "Release + playbook"),
    ]

    def steps(items, is_new=False):
        out = []
        for i, (title, body, deliverable) in enumerate(items, 1):
            out.append(
                f'<li class="ai-step"><span class="ai-step__num">{i:02d}</span>'
                f"<h4>{title}</h4><p>{body}</p>"
                f'<span class="ai-step__out">{deliverable}</span></li>'
            )
        return "".join(out)

    table_rows = [
        ("Starting point", "A blank canvas and one direction at a time", "A framed problem plus a model that can produce many directions"),
        ("Time to first artefact", "After research and definition", "Inside the first working session"),
        ("Exploration", "Limited by the hours available to draw", "Limited by judgement, not production"),
        ("Designer&rsquo;s role", "Produce screens and specifications", "Frame, curate, decide and protect the bar"),
        ("Research", "A phase with a start and an end", "Continuous: summarised, re-checked and challenged"),
        ("Fidelity", "Static screens reviewed in a file", "Working prototypes in the browser and on device"),
        ("Iteration", "Next round, next meeting", "Same session, next build"),
        ("Handoff", "Redlines and a specification document", "Tokens, components and prompts live in the repo"),
        ("Documentation", "Decks, files and tribal knowledge", "Decision logs and a system that stays current"),
        ("Main risk", "Learning too late", "Trusting output nobody examined"),
        ("What the team gets", "A design to build", "A tested direction, and the reasoning behind it"),
    ]
    rows = "".join(
        f'<tr><th scope="row">{a}</th><td>{b}</td><td class="ai-table__new">{c}</td></tr>'
        for a, b, c in table_rows
    )

    shifts = [
        ("Sequential &rarr; parallel", "Nothing queues", "Research, exploration and prototyping stop taking turns. The queue was never where the value lived."),
        ("Canvas &rarr; curation", "Taste becomes the bottleneck", "Production is cheap now, so framing and judgement are the differentiators — and the reason to hire a designer."),
        ("Mockup &rarr; working prototype", "Review behaviour, not pictures", "Stakeholders react to a thing that actually works, in a browser, on a real device."),
        ("Phase gate &rarr; continuous signal", "Validation is not a meeting", "Testing runs alongside the work instead of arriving after the budget is spent."),
        ("Handoff &rarr; shared system", "The system lives with the build", "Design tokens, components and prompts sit in the repository next to the code."),
        ("Output &rarr; judgement", "The job is deciding what is good", "Anyone can generate a screen. Being able to defend the right screen is the craft."),
    ]
    shift_cards = "".join(
        f'<article class="ai-shift"><span class="ai-shift__label">{a}</span><h3>{b}</h3><p>{c}</p></article>'
        for a, b, c in shifts
    )

    return (
        head(
            "AI-first product design — Abuzer Ditta",
            "How AI-first product design compares with the traditional process: parallel exploration, curated judgement, working prototypes and guardrails that travel with the work.",
            "",
            extra_css=f'<link rel="stylesheet" href="assets/ai-first.css?v={ASSET_VERSION}" />\n',
        )
        + header("", "ai-first")
        + f"""<main id="main" class="page-main ai-page">
  <section class="ai-hero">
    <div class="container">
      <div class="ai-hero__grid">
        <div>
          <p class="cs-kicker">AI-first product design</p>
          <h1 class="ai-hero__title">AI-first design, without the theatre.</h1>
          <p class="ai-hero__lede">
            AI-first is not a tool stack, and it is not &ldquo;prompt a screen into existence&rdquo;. It is a
            different order of work: models widen the option space, I narrow it with judgement, and the team
            gets something real to react to while there is still time to change it.
          </p>
          <ul class="ai-hero__meta">
            <li><svg class="ico" aria-hidden="true"><use href="#i-spark"/></svg>15+ years of product craft</li>
            <li><svg class="ico" aria-hidden="true"><use href="#i-check"/></svg>Human judgement on every decision</li>
            <li><svg class="ico" aria-hidden="true"><use href="#i-check"/></svg>Working prototypes, not pictures of them</li>
          </ul>
          <div class="ai-hero__cta">
            <a class="btn btn--mint" href="#compare">See the comparison <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>
            <a class="btn btn--ghost" href="index.html#contact">Talk through your process <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>
          </div>
        </div>

        <div class="ai-timeline" role="img" aria-label="Illustrative comparison: the traditional process runs in strict sequence from brief to handoff, while the AI-first process overlaps research, exploration and prototyping, then spends the saved time on validation.">
          <div class="ai-timeline__head">
            <h2>Process shape</h2>
            <span>Illustrative</span>
          </div>
          <div class="ai-timeline__row ai-timeline__row--old">
            <p class="ai-timeline__label">Traditional</p>
            <div class="ai-timeline__bars">
              <span class="ai-bar ai-bar--w1">Brief</span>
              <span class="ai-bar ai-bar--w2">Research</span>
              <span class="ai-bar ai-bar--w3">Define</span>
              <span class="ai-bar ai-bar--w4">Wireframe</span>
              <span class="ai-bar ai-bar--w5">UI</span>
              <span class="ai-bar ai-bar--w4">Test</span>
              <span class="ai-bar ai-bar--w5">Handoff</span>
            </div>
          </div>
          <div class="ai-timeline__row ai-timeline__row--new">
            <p class="ai-timeline__label">AI-first</p>
            <div class="ai-timeline__bars">
              <span class="ai-bar ai-bar--w1">Frame</span>
              <span class="ai-bar ai-bar--w2">Research + explore</span>
              <span class="ai-bar ai-bar--w4">Prototype in code</span>
              <span class="ai-bar ai-bar--w3">Test &amp; ship</span>
            </div>
          </div>
          <p class="ai-timeline__note">The point is the sequence, not a promised schedule. Same craft bar, shorter route.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="ai-section" id="compare">
    <div class="container">
      <header class="ai-section__head">
        <p class="eyebrow">Side by side</p>
        <h2>Two routes to the same screen.</h2>
        <p>
          The traditional process is sequential and artefact-led: each stage waits for the one before it.
          The AI-first process runs research, exploration and making in parallel, then spends the saved time
          on the part that cannot be generated &mdash; deciding what is right.
        </p>
      </header>

      <article class="ai-lane ai-lane--old">
        <div class="ai-lane__head">
          <span class="ai-lane__tag">Traditional</span>
          <h3>Sequential, artefact-led</h3>
          <p>Files move forward. Learning arrives at the end, when change is expensive.</p>
        </div>
        <ol class="ai-steps">{steps(trad)}</ol>
      </article>

      <article class="ai-lane ai-lane--new">
        <div class="ai-lane__head">
          <span class="ai-lane__tag">AI-first</span>
          <h3>Parallel, judgement-led</h3>
          <p>Options are cheap, so the designer's time goes into choosing and proving the right one.</p>
        </div>
        <ol class="ai-steps">{steps(new, True)}</ol>
      </article>
    </div>
  </section>

  <section class="ai-section" id="shifts">
    <div class="container">
      <header class="ai-section__head">
        <p class="eyebrow">What actually changes</p>
        <h2>Six shifts, one craft bar.</h2>
        <p>
          The tools are the least interesting part. What changes is where the designer's attention goes,
          and how early the team can be wrong cheaply.
        </p>
      </header>
      <div class="ai-shifts">{shift_cards}</div>
    </div>
  </section>

  <section class="ai-section" id="table">
    <div class="container">
      <header class="ai-section__head">
        <p class="eyebrow">Line by line</p>
        <h2>The comparison in detail.</h2>
        <p>Same goal, different mechanics. Read across a row to see what each process actually does differently.</p>
      </header>

      <div class="ai-table-wrap">
        <table class="ai-table">
          <caption class="sr-only">Traditional product design process compared with an AI-first process</caption>
          <thead>
            <tr>
              <th scope="col">Dimension</th>
              <th scope="col">Traditional process</th>
              <th scope="col">AI-first process</th>
            </tr>
          </thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
      <p class="ai-timeline__note">The craft bar does not move. Only the route to it gets shorter.</p>
    </div>
  </section>

  <section class="ai-section" id="honest">
    <div class="container">
      <header class="ai-section__head">
        <p class="eyebrow">An honest split</p>
        <h2>Where AI earns its place &mdash; and where it does not.</h2>
        <p>
          Most bad AI-first work comes from asking a model to do the part that requires a person.
          This is the line I hold.
        </p>
      </header>

      <div class="ai-split">
        <article class="ai-split__card ai-split__card--yes">
          <h3><svg class="ico" aria-hidden="true"><use href="#i-check"/></svg>Where it earns its place</h3>
          <ul class="ai-list">
            <li><strong>Widening the option space.</strong> Flows, layouts, copy and edge states to react to, instead of a blank canvas.</li>
            <li><strong>Structuring research.</strong> Clustering interviews, support tickets and analytics into themes I can challenge.</li>
            <li><strong>Prototyping in code.</strong> Real states, real content, real devices &mdash; early enough to be wrong cheaply.</li>
            <li><strong>System work.</strong> Token sets, component variants, accessibility checks and specification drafts.</li>
            <li><strong>Documentation.</strong> Decision logs, test scripts and handover notes that stay current with the build.</li>
          </ul>
        </article>

        <article class="ai-split__card ai-split__card--no">
          <h3><svg class="ico" aria-hidden="true"><use href="#i-close"/></svg>Where it does not</h3>
          <ul class="ai-list">
            <li><strong>Choosing the problem.</strong> A model cannot tell you which problem is worth solving.</li>
            <li><strong>Taste and hierarchy.</strong> A thousand options still need someone to say &ldquo;this one, for this reason&rdquo;.</li>
            <li><strong>Reading the room.</strong> Stakeholder tension and organisational constraints rarely make it into a brief.</li>
            <li><strong>Accountability.</strong> Someone has to own what ships, and be able to defend it.</li>
            <li><strong>Regulated, high-risk flows.</strong> Health, money and safety get human review, not autopilot.</li>
          </ul>
        </article>
      </div>
    </div>
  </section>

  <section class="ai-section" id="guardrails">
    <div class="container">
      <header class="ai-section__head">
        <p class="eyebrow">Guardrails</p>
        <h2>Speed without the mess.</h2>
        <p>AI-first only works when the rules are explicit. These travel with every project, not just the ones that ask.</p>
      </header>

      <div class="ai-guards">
        <article class="ai-guard">
          <span class="ai-guard__mark"><svg class="ico" aria-hidden="true"><use href="#i-check"/></svg></span>
          <div>
            <h3>Human review, every time</h3>
            <p>Anything that reaches a client or a codebase has been reviewed, edited and owned by a person.</p>
          </div>
        </article>
        <article class="ai-guard">
          <span class="ai-guard__mark"><svg class="ico" aria-hidden="true"><use href="#i-spark"/></svg></span>
          <div>
            <h3>Client data stays client data</h3>
            <p>No confidential material goes into a model without approval. Personal data is stripped before anything is shared.</p>
          </div>
        </article>
        <article class="ai-guard">
          <span class="ai-guard__mark"><svg class="ico" aria-hidden="true"><use href="#i-check"/></svg></span>
          <div>
            <h3>Provenance and licensing</h3>
            <p>Sources are checked. Generated work is directed and disclosed, never passed off as found or original.</p>
          </div>
        </article>
        <article class="ai-guard">
          <span class="ai-guard__mark"><svg class="ico" aria-hidden="true"><use href="#i-check"/></svg></span>
          <div>
            <h3>Accessibility and real devices</h3>
            <p>Output is tested against WCAG and on real hardware. It does not ship because it looks finished.</p>
          </div>
        </article>
      </div>
    </div>
  </section>

  <div class="container">
    <section class="ai-cta">
      <h2>Want this running on your team?</h2>
      <p>
        I can set up the workflow, the guardrails and the review habits &mdash; or simply design the thing
        with them already in place. Both start with a conversation about the problem.
      </p>
      <div class="ai-cta__actions">
        <a class="btn btn--mint" href="index.html#contact">Start a project <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>
        <a class="btn btn--ghost" href="index.html#work">See the work <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>
      </div>
    </section>
  </div>
</main>
"""
        + footer("")
    )


def main():
    projects = load_projects()

    for i, project in enumerate(projects):
        write(f"work/{project['id']}.html", case_page(project, i, projects))

    write("work/index.html", cases_index(projects))
    write("logos.html", logos_page())
    write("ai-first-design.html", ai_first_page())

    print(f"generated {len(projects)} case studies + index + logo gallery ({len(json.load(open(os.path.join(ROOT, 'tools/logos.json'))))} logos) + AI-first page")


if __name__ == "__main__":
    main()
