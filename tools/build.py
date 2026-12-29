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
ASSET_VERSION = "20261211a"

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
        "i-trophy",
        "i-close",
        "i-down",
        "i-dribbble",
        "i-behance",
        "i-check",
        "i-download",
        "i-linkedin",
        "i-mail",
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
<script>try {{ localStorage.removeItem("ad-theme"); }} catch (e) {{}}</script>
{schema}<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E %3Crect width=%2732%27 height=%2732%27 rx=%279%27 fill=%27%23050c18%27/%3E %3Cg transform=%27translate(7,3) scale(1.35)%27 fill=%27%23d62828%27%3E %3Cpath d=%27M4.46,12.98c-.64-.21-.91-.57-.91-1.21v-3.07c0-.6.27-.76.9-.56l3.76,1.22v-2.84l-3.76-1.22c-2.45-.79-3.75.08-3.75,2.51v3c0,2.48,1.29,4.22,3.72,5l6.4,2.07v-2.83l-6.38-2.06Z%27/%3E %3Cpath d=%27M2.15,.73v2.84l6.38,2.06c.64.21.91.57.91,1.21v3.07c0,.6-.27.76-.9.56l-3.76-1.22v2.84l3.76,1.22c2.45.79,3.74-.08,3.74-2.51v-3c0-2.48-1.29-4.21-3.72-5L2.15,.73Z%27/%3E %3C/g%3E %3C/svg%3E" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..600&family=Inter+Tight:wght@500;600&family=Instrument+Serif:ital@1&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="{rel}styles.css?v={ASSET_VERSION}" />
<link rel="stylesheet" href="{rel}assets/case.css?v={ASSET_VERSION}" />
{extra_css}</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
"""


def header(rel="../", current="", cta_href=None):
    def cls(name):
        return "nav__link is-current" if name == current else "nav__link"

    return f"""{sprite()}
<header class="site-header">
  <div class="container header__inner">
    <a class="brand" href="{rel}index.html" aria-label="Abuzer Ditta — home">
      {brand_svg()}
    </a>

    <nav class="nav" id="site-nav" aria-label="Primary">
      <a href="{rel}work.html" class="{cls('work')}">Work</a>
      <a href="{rel}about.html" class="{cls('hire')}">About</a>
      <a href="{rel}craft.html" class="{cls('logos')}">Craft</a>
      <a href="{rel}experience.html" class="{cls('experience')}">Experience</a>
      <a href="{rel}approach.html" class="{cls('process')}">Approach</a>
      <a href="{rel}contact.html" class="{cls('contact')}">Contact</a>
    </nav>

    <div class="header__actions">
      <a class="btn btn--sm btn--ghost btn--resume" href="{rel}assets/Abuzer-Ditta-Resume.pdf" download>
        <svg class="ico" aria-hidden="true"><use href="#i-download"/></svg> Resume
      </a>
      <a class="btn btn--sm btn--header" href="{cta_href or rel + 'contact.html'}">Get in touch <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>
      <button class="nav-toggle" type="button" id="nav-toggle" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu">
        <span></span><span></span><span></span>
      </button>
    </div>
  </div>
</header>
"""


def cta_band(rel="../"):
    """Closing call to action shared by every sub-page."""
    return f"""<section class="cta-band" aria-labelledby="cta-band-title">
  <div class="container cta-band__inner">
    <div>
      <p class="cta-band__kicker">Abuzer Ditta · Senior Product Designer</p>
      <h2 id="cta-band-title">Let's build what's <em>next</em>.</h2>
      <p class="cta-band__lede">Open to Senior and Lead Product Designer roles: full-time, contract or contract-to-hire.</p>
    </div>
    <div class="cta-band__actions">
      <a class="btn btn--mint" href="{rel}contact.html">Start a conversation <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>
      <a class="btn btn--ghost" href="{rel}assets/Abuzer-Ditta-Resume.pdf" download><svg class="ico" aria-hidden="true"><use href="#i-download"/></svg> Resume (PDF)</a>
      <a class="btn btn--ghost" href="https://www.linkedin.com/in/abuzerad" target="_blank" rel="noopener"><svg class="ico" aria-hidden="true"><use href="#i-linkedin"/></svg> LinkedIn</a>
    </div>
  </div>
</section>

"""


def footer(rel="../", band=True):
    return (cta_band(rel) if band else "") + f"""<footer class="site-footer">
  <div class="container footer__inner">
    <div class="footer__brand">
      {brand_svg()}
      <div>
        <p class="footer__name">Abuzer Ditta</p>
        <p class="footer__copy">© <span id="year">2026</span> · Designed and built by Abuzer Ditta.</p>
      </div>
    </div>

    <p class="footer__hobbies">Off the clock: guitar, badminton, films, sketching, swimming, motion, photography, travel.</p>

    <div class="footer__links">
      <a href="{rel}work.html">Work</a>
      <a href="{rel}work/index.html">Case studies</a>
      <a href="{rel}about.html">About</a>
      <a href="{rel}craft.html">Craft</a>
      <a href="{rel}logos.html">Logos</a>
      <a href="{rel}experience.html">Experience</a>
      <a href="{rel}approach.html">Approach</a>
      <a href="{rel}ai-first-design.html">AI-first process</a>
      <a href="{rel}project.html">Freelance projects</a>
      <a href="{rel}contact.html">Contact</a>
      <a href="{rel}assets/Abuzer-Ditta-Resume.pdf" download>Resume</a>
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


def flow_diagram(flow):
    """Workflow diagram for long-form case studies: a numbered rail of stages."""

    def nodes(items):
        return '<ul class="flow__nodes">' + "".join(f"<li>{esc(n)}</li>" for n in items) + "</ul>"

    stages = []
    for n, stage in enumerate(flow.get("stages") or [], 1):
        inner = [
            f'<p class="flow__label"><span>{n:02d}</span> {esc(stage["label"])}</p>',
            f'<h3 class="flow__title">{esc(stage["title"])}</h3>',
        ]
        if stage.get("nodes"):
            inner.append(nodes(stage["nodes"]))
        if stage.get("paths"):
            inner.append(
                '<div class="flow__paths">'
                + "".join(
                    f'<div class="flow__path flow__path--{esc(p.get("tone", "yes"))}">'
                    f'<p class="flow__path-title">{esc(p["title"])}</p>{nodes(p.get("nodes") or [])}</div>'
                    for p in stage["paths"]
                )
                + "</div>"
            )
        if stage.get("exception"):
            ex = stage["exception"]
            inner.append(
                '<div class="flow__exception"><p class="flow__path-title">'
                f'<span>If</span> {esc(ex["title"])}</p>{nodes(ex.get("nodes") or [])}</div>'
            )
        cls = "flow__stage flow__stage--decision" if stage.get("paths") else "flow__stage"
        stages.append(f'<li class="{cls}">' + "".join(inner) + "</li>")

    anytime = ""
    if flow.get("anytime"):
        a = flow["anytime"]
        anytime = (
            f'<div class="flow__anytime"><p class="flow__path-title">{esc(a["title"])}</p>'
            + nodes(a.get("nodes") or [])
            + "</div>"
        )
    return f'<figure class="flow" aria-label="Workflow diagram"><ol class="flow__rail">{"".join(stages)}</ol>{anytime}</figure>'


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
        toc.append('<a href="#scope">What I did</a>')
    for n, section in enumerate(project.get("sections") or []):
        if section.get("title"):
            sid = section.get("id") or f"detail-{n + 1}"
            toc.append(f'<a href="#{sid}">{esc(section.get("toc") or section["title"])}</a>')
    if project.get("gallery"):
        toc.append('<a href="#gallery">Gallery</a>')

    body = [
        f'<section class="cs-section" id="overview">'
        f"<h2>Overview</h2><p>{esc(overview)}</p></section>"
    ]

    outcome = ""
    if achievement:
        outcome = (
            '<div class="cs-outcome">'
            '<span class="achievement__icon" aria-hidden="true">'
            '<svg class="ico"><use href="#i-trophy"/></svg></span>'
            '<p><span class="cs-outcome__label">Outcome</span>'
            f"{esc(achievement)}</p></div>"
        )

    if scope:
        items = "".join(f"<li>{esc(item)}</li>" for item in scope)
        body.append(
            f'<section class="cs-section" id="scope"><h2>What I did</h2>'
            f'<ul class="cs-list">{items}</ul></section>'
        )

    for n, section in enumerate(project.get("sections") or []):
        sid = section.get("id") or f"detail-{n + 1}"
        parts = [f'<section class="cs-section" id="{sid}">']
        if section.get("kicker"):
            parts.append(f'<p class="cs-section__kicker">{esc(section["kicker"])}</p>')
        if section.get("title"):
            parts.append(f"<h2>{esc(section['title'])}</h2>")
        for paragraph in section.get("body") or []:
            parts.append(f"<p>{esc(paragraph)}</p>")
        if section.get("cards"):
            parts.append(
                ('<ul class="cs-cards cs-cards--2">' if len(section["cards"]) % 2 == 0 else '<ul class="cs-cards">')
                + "".join(
                    f'<li><p class="cs-cards__label">{esc(c["label"])}</p>'
                    f"<h3>{esc(c['title'])}</h3><p>{esc(c['text'])}</p></li>"
                    for c in section["cards"]
                )
                + "</ul>"
            )
        if section.get("stats"):
            parts.append(
                '<dl class="cs-stats">'
                + "".join(
                    f'<div><dt>{esc(s["label"])}</dt><dd>{esc(s["value"])}</dd></div>'
                    for s in section["stats"]
                )
                + "</dl>"
            )
        if section.get("compare"):
            cmp_ = section["compare"]
            rows = "".join(
                (f'<li class="is-main">' if r.get("main") else "<li>")
                + f'<div class="cs-compare__pain"><span class="cs-compare__tag">{esc(cmp_["from"])}</span>'
                + ('<span class="cs-compare__badge">Main finding</span>' if r.get("main") else "")
                + f'<h3>{esc(r["pain"])}</h3>'
                + (f"<p>{esc(r['detail'])}</p>" if r.get("detail") else "")
                + f'</div><div class="cs-compare__answer"><span class="cs-compare__tag">{esc(cmp_["to"])}</span><p>{esc(r["answer"])}</p></div></li>'
                for r in cmp_["rows"]
            )
            parts.append(
                '<div class="cs-compare">'
                f'<div class="cs-compare__head" aria-hidden="true"><span>{esc(cmp_["from"])}</span>'
                f'<span>{esc(cmp_["to"])}</span></div>'
                f'<ol class="cs-compare__rows">{rows}</ol></div>'
            )
        if section.get("lanes"):
            parts.append(
                '<div class="cs-lanes">'
                + "".join(
                    f'<div class="cs-lane"><p class="cs-lane__title">{esc(lane["title"])}</p>'
                    + (f'<p class="cs-lane__note">{esc(lane["note"])}</p>' if lane.get("note") else "")
                    + '<ol class="cs-lane__steps">'
                    + "".join(
                        "<li>" + (
                            '<span class="cs-lane__group">' + "".join(f"<span>{esc(x)}</span>" for x in step) + "</span>"
                            if isinstance(step, list) else esc(step)
                        ) + "</li>"
                        for step in lane["steps"]
                    )
                    + "</ol></div>"
                    for lane in section["lanes"]
                )
                + "</div>"
            )
        if section.get("swatches"):
            parts.append(
                '<ul class="cs-swatches">'
                + "".join(
                    f'<li><span class="cs-swatch" style="background:{esc(sw["hex"])}"></span>'
                    f'<span class="cs-swatch__name">{esc(sw["name"])}</span>'
                    f'<code>{esc(sw["hex"].upper())}</code></li>'
                    for sw in section["swatches"]
                )
                + "</ul>"
            )
        if section.get("type"):
            parts.append(
                '<ul class="cs-type">'
                + "".join(
                    f'<li><span class="cs-type__sample" style="font-size:{int(t["size"])}px;font-weight:{int(t.get("weight", 600))}">{esc(t["name"])}</span>'
                    f'<span class="cs-type__spec">{esc(t["spec"])}</span></li>'
                    for t in section["type"]
                )
                + "</ul>"
            )
        if section.get("figure"):
            fig = section["figure"]
            parts.append(
                f'<figure class="cs-figure"><img src="{rel}{esc(fig["image"])}" alt="{esc(fig.get("alt", ""))}" '
                + (f'style="max-width:{int(fig["maxWidth"])}px" ' if fig.get("maxWidth") else "")
                + 'loading="lazy" decoding="async" />'
                + (f"<figcaption>{esc(fig['caption'])}</figcaption>" if fig.get("caption") else "")
                + "</figure>"
            )
        if section.get("flow"):
            parts.append(flow_diagram(section["flow"]))
        if section.get("pointsTitle"):
            parts.append(f'<h3 class="cs-subhead">{esc(section["pointsTitle"])}</h3>')
        if section.get("points"):
            parts.append(
                '<ol class="cs-points">'
                + "".join(
                    f"<li><h3>{esc(pt['title'])}</h3><p>{esc(pt['text'])}</p></li>"
                    for pt in section["points"]
                )
                + "</ol>"
            )
        if section.get("link"):
            lk = section["link"]
            parts.append(
                f'<p><a class="cs-inline-link" href="{esc(lk["href"])}">{esc(lk["label"])} '
                f'<svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a></p>'
            )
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
    if project.get("coverHtml"):
        with open(os.path.join(ROOT, project["coverHtml"]), encoding="utf-8") as fh:
            snippet = fh.read().strip()
        cover = (
            f'<figure class="cs-cover cs-cover--html container" role="img" '
            f'aria-label="{esc(project.get("alt", title))}">{snippet}</figure>'
        )
    elif project.get("image"):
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
        {outcome}
        <dl class="cs-facts">
          <div><dt>Client</dt><dd>{esc(client)}</dd></div>
          <div><dt>My role</dt><dd>{esc(project.get("role", ""))}</dd></div>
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
    counts = {"all": len(projects)}
    for project in projects:
        for cat in project.get("cats", []):
            counts[cat] = counts.get(cat, 0) + 1
    labels = [("all", "All"), ("product", "Product"), ("mobile", "Mobile"), ("web", "Web"), ("brand", "Brand")]
    chips = "".join(
        f'<button class="chip{" is-active" if key == "all" else ""}" type="button" data-case-filter="{key}" '
        f'aria-pressed="{"true" if key == "all" else "false"}">{label} <span class="chip__count">{counts.get(key, 0)}</span></button>'
        for key, label in labels
        if counts.get(key)
    )
    for project in projects:
        role = project.get("role", "").split(" — ")[0]
        cards.append(
            f'<a class="case-card" href="{project["id"]}.html" data-cats="{esc(" ".join(project.get("cats", [])))}">'
            + media(project, rel)
            + f'<p class="case-card__kicker">{esc(project["client"])} · {esc(project["catLabel"])}</p>'
            + f'<h2 class="case-card__title">{esc(project["title"])}</h2>'
            + f'<p class="case-card__summary">{esc(project["summary"])}</p>'
            + (f'<p class="case-card__role">{esc(role)}</p>' if role else "")
            + '<span class="case-card__cta">Read case study <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></span>'
            + "</a>"
        )

    words = {14: "Fourteen", 15: "Fifteen", 16: "Sixteen", 17: "Seventeen", 18: "Eighteen", 19: "Nineteen", 20: "Twenty"}
    count = words.get(len(projects), str(len(projects)))
    return (
        head(
            "Case studies — Abuzer Ditta, Senior Product Designer",
            f"{count} product, mobile, web and brand projects: the problem, my role, what I did and the outcome.",
            rel,
        )
        + header(rel, "work")
        + f"""<main id="main" class="page-main">
  <section class="cases-hero container">
    <p class="cs-kicker">Case studies</p>
    <h1>{count} projects, from dashboards to brands.</h1>
    <p>Each case study covers the problem, my role, what I did and the outcome. Filter by discipline, or start with the dashboards if you're hiring for complex B2B products.</p>
    <div class="chips cases-filters" role="group" aria-label="Filter case studies">{chips}</div>
  </section>

  <section class="container">
    <p class="cases-empty" id="cases-empty" hidden>No projects in this category yet.</p>
    <div class="cases-grid" id="cases-grid">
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
    <p>Logos, app icons and Arabic and English letterforms from my Dribbble archive. Select any mark to see it on Dribbble.</p>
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
    stages = [
        ("01", "Discover", "Interview users and stakeholders, review analytics and support tickets.",
         "Clusters notes and tickets into themes I can challenge.", "Problem statement"),
        ("02", "Define", "Map journeys, task flows and IA; agree scope and success measures.",
         "Drafts edge cases and alternative flows to stress-test the map.", "Flow map &amp; success measures"),
        ("03", "Design", "Wireframe the flow, then high-fidelity UI and reusable components.",
         "Generates layout and copy options so I curate instead of starting blank.", "UI &amp; component library"),
        ("04", "Validate", "Put a working prototype in front of real users and stakeholders.",
         "Builds prototypes with real content and states; summarises sessions.", "Tested prototype &amp; findings"),
        ("05", "Deliver", "Write specs, pair with engineers and QA the build.",
         "Drafts specs, component docs and decision logs that stay current.", "Dev-ready specs &amp; QA"),
    ]
    stage_rows = "".join(
        f'<li class="af-stage">'
        f'<div class="af-stage__name"><span class="af-stage__num">{n}</span><h3>{t}</h3></div>'
        f'<div class="af-stage__cell"><span class="af-cell-label">I do</span><p>{do}</p></div>'
        f'<div class="af-stage__cell af-stage__cell--ai"><span class="af-cell-label"><svg class="ico" aria-hidden="true"><use href="#i-spark"/></svg>AI helps</span><p>{ai}</p></div>'
        f'<div class="af-stage__cell"><span class="af-cell-label">Output</span><p class="af-stage__out">{out}</p></div>'
        f"</li>"
        for n, t, do, ai, out in stages
    )

    shifts = [
        ("Exploration", "One or two directions, limited by drawing time.",
         "Many directions explored early, then cut down by evidence and judgement."),
        ("Prototypes", "Static screens reviewed in a design file.",
         "Working prototypes with real content and states, on real devices."),
        ("Research", "A phase at the start that ends before design begins.",
         "Continuous synthesis — summarised, re-checked and challenged throughout."),
        ("Handoff", "Redlines and a spec document at the end.",
         "Tokens, components and decisions that live alongside the code."),
    ]
    shift_cards = "".join(
        f'<article class="af-shift"><h3>{name}</h3>'
        f'<div class="af-shift__row af-shift__row--old"><span>Before</span><p>{old}</p></div>'
        f'<div class="af-shift__row af-shift__row--new"><span>AI-first</span><p>{new}</p></div>'
        f"</article>"
        for name, old, new in shifts
    )

    return (
        head(
            "How I work: AI-first product design — Abuzer Ditta",
            "How Abuzer Ditta uses AI in product design: faster exploration and research, working prototypes, and human judgement on every decision.",
            "",
            extra_css=f'<link rel="stylesheet" href="assets/ai-first.css?v={ASSET_VERSION}" />\n',
        )
        + header("", "process")
        + f"""<main id="main" class="page-main af">
  <section class="af-hero">
    <div class="container af-hero__grid">
      <div>
        <p class="af-badge"><svg class="ico" aria-hidden="true"><use href="#i-spark"/></svg> How I work · AI-first</p>
        <h1 class="af-hero__title">Faster to a <span>tested</span> answer.</h1>
        <p class="af-hero__lede">
          Same design craft, different order of work. I use AI to explore more options and make sense of
          research faster, then spend the time saved on what AI can't do: choosing the right problem,
          making the call, and testing with real people.
        </p>
        <div class="af-hero__cta">
          <a class="btn btn--mint" href="#stages">See how a project runs <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>
          <a class="btn btn--ghost" href="assets/Abuzer-Ditta-Resume.pdf" download>Download resume</a>
        </div>
        <ul class="af-proof">
          <li><svg class="ico" aria-hidden="true"><use href="#i-check"/></svg>Human review on every decision</li>
          <li><svg class="ico" aria-hidden="true"><use href="#i-check"/></svg>Working prototypes, not pictures</li>
          <li><svg class="ico" aria-hidden="true"><use href="#i-check"/></svg>Company data stays private</li>
        </ul>
      </div>

      <figure class="af-shape" aria-label="Illustration: the traditional process runs in strict sequence; the AI-first process overlaps research, exploration and prototyping, leaving more time for testing.">
        <figcaption class="af-shape__head"><span class="af-shape__dots" aria-hidden="true"><i></i><i></i><i></i></span><span>Process shape</span><small>Illustrative</small></figcaption>
        <div class="af-shape__row">
          <p>Traditional</p>
          <div class="af-track">
            <span style="--s:0;--w:12">Brief</span>
            <span style="--s:12;--w:16">Research</span>
            <span style="--s:28;--w:14">Define</span>
            <span style="--s:42;--w:18">Design</span>
            <span style="--s:60;--w:14">Test</span>
            <span style="--s:74;--w:16">Handoff</span>
          </div>
        </div>
        <div class="af-shape__row af-shape__row--new">
          <p>AI-first</p>
          <div class="af-track">
            <span style="--s:0;--w:11">Frame</span>
            <span style="--s:11;--w:24">Research + explore</span>
            <span style="--s:27;--w:22;--row:1">Prototype</span>
            <span class="is-test" style="--s:49;--w:30">Test with users</span>
            <span style="--s:79;--w:11">Ship</span>
          </div>
        </div>
        <p class="af-shape__note">More of the timeline goes to testing, while change is still cheap.</p>
      </figure>
    </div>
  </section>

  <section class="af-section">
    <div class="container">
      <header class="af-head">
        <p class="eyebrow">What changes</p>
        <h2>Four things that work differently.</h2>
        <p>The quality bar stays the same. What changes is how quickly the team gets something real to react to.</p>
      </header>
      <div class="af-shifts">{shift_cards}</div>
    </div>
  </section>

  <section class="af-section af-section--tint" id="stages">
    <div class="container">
      <header class="af-head">
        <p class="eyebrow">Stage by stage</p>
        <h2>How a project runs.</h2>
        <p>The same five stages as any solid product process — with AI doing the groundwork at each one, and me making every decision.</p>
      </header>
      <ol class="af-stages">{stage_rows}</ol>
    </div>
  </section>

  <section class="af-section">
    <div class="container">
      <header class="af-head">
        <p class="eyebrow">Where I draw the line</p>
        <h2>What AI does, and what stays with me.</h2>
      </header>
      <div class="af-split">
        <article class="af-split__card af-split__card--ai">
          <h3><svg class="ico" aria-hidden="true"><use href="#i-spark"/></svg>AI does the groundwork</h3>
          <ul>
            <li>Generates flows, layouts, copy and edge states to react to</li>
            <li>Clusters interviews, tickets and analytics into themes</li>
            <li>Builds working prototypes with real content and states</li>
            <li>Drafts token sets, component variants and specs</li>
            <li>Keeps decision logs and handover notes current</li>
          </ul>
        </article>
        <article class="af-split__card af-split__card--me">
          <h3><svg class="ico" aria-hidden="true"><use href="#i-check"/></svg>I make the calls</h3>
          <ul>
            <li>Which problem is worth solving</li>
            <li>Which option is right, and why</li>
            <li>Reading stakeholders and organisational constraints</li>
            <li>Owning and defending what ships</li>
            <li>Human review on health, money and safety flows</li>
          </ul>
        </article>
      </div>

      <div class="af-guards">
        <p class="af-guards__title">Guardrails on every project</p>
        <ul>
          <li><strong>Human review</strong> Everything that reaches the team or the codebase is reviewed and owned by me.</li>
          <li><strong>Company data stays private</strong> No confidential material goes into a model without the team's approval.</li>
          <li><strong>Honest provenance</strong> Generated work is directed and disclosed, never passed off as found.</li>
          <li><strong>Accessibility</strong> Tested against WCAG and on real devices before it ships.</li>
        </ul>
      </div>
    </div>
  </section>

  <section class="af-section af-section--tint">
    <div class="container">
      <header class="af-head">
        <p class="eyebrow">What it means for you</p>
        <h2>Why it matters.</h2>
      </header>
      <div class="af-benefits">
        <article class="af-benefit">
          <p class="af-benefit__kicker">If you're hiring</p>
          <h3>A senior designer who's already working this way</h3>
          <p>20 years of design craft plus a working AI workflow — so I can help your team adopt AI in design without lowering the bar.</p>
          <a class="btn btn--ghost" href="assets/Abuzer-Ditta-Resume.pdf" download><svg class="ico" aria-hidden="true"><use href="#i-download"/></svg> Resume (PDF)</a>
        </article>
        <article class="af-benefit">
          <p class="af-benefit__kicker">If you lead a product team</p>
          <h3>Something real to react to, early</h3>
          <p>Your team sees working prototypes sooner, reviews real behaviour instead of static pictures, and changes direction while it's still cheap.</p>
          <a class="btn btn--ghost" href="work/index.html">See case studies <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>
        </article>
      </div>
    </div>
  </section>
</main>
"""
        + footer("")
    )


def project_page():
    """The one page that offers freelance design work."""
    services = [
        ("UX audit &amp; redesign plan", "Find where users struggle and what to fix first."),
        ("Product design, idea to launch", "Flows, UI and prototypes your developers can build from."),
        ("Dashboards &amp; data-heavy tools", "Make dense data scannable and actionable."),
        ("Design system setup", "Components, tokens and docs for consistent UI."),
        ("Mobile app design", "iOS and Android, including English and Arabic layouts."),
    ]
    steps = [
        ("Intro call", "You share the product, the problem and what success looks like."),
        ("Written scope", "Deliverables, timeline and cost agreed in writing before work starts."),
        ("Design in short cycles", "Regular work-in-progress reviews and prototypes your team can react to."),
        ("Handoff &amp; build support", "Dev-ready files and specs, plus QA while your engineers build."),
    ]
    proof = [
        ("hyke-distributor", "HYKE · Distributor dashboard", "Data-heavy B2B tool"),
        ("roundmenu-ios", "RoundMenu · iOS app", "Consumer mobile, acquired by Careem"),
        ("elgrocer", "elGrocer · Grocery app", "Brand and mobile product"),
    ]
    service_html = "".join(
        f'<li class="pj-service"><h3>{t}</h3><p>{d}</p></li>' for t, d in services
    )
    step_html = "".join(
        f'<li class="pj-step"><span class="pj-step__num">{i:02d}</span><h3>{t}</h3><p>{d}</p></li>'
        for i, (t, d) in enumerate(steps, 1)
    )
    proof_html = "".join(
        f'<a class="pj-proof" href="work/{slug}.html"><img src="assets/hero/{slug}.jpg" alt="" loading="lazy" decoding="async" />'
        f'<span><strong>{title}</strong><small>{note}</small></span></a>'
        for slug, title, note in proof
    )
    options = "".join(f"<option>{t.replace('&amp;', '&amp;')}</option>" for t, _ in services) + "<option>Something else</option>"

    return (
        head(
            "Hire me for a project — Abuzer Ditta",
            "Freelance product design: UX audits, dashboards, design systems and mobile apps, with a senior designer who works directly with your engineers.",
            "",
        )
        + header("", "", cta_href="#project-brief")
        + f"""<main id="main" class="page-main pj">
  <section class="pj-hero container">
    <p class="cs-kicker">Freelance projects</p>
    <h1>Hire me for a project.</h1>
    <p class="pj-lede">Focused engagements with a clear outcome. You work directly with me, a senior product designer with 20 years
      on enterprise tools, data products and mobile apps, alongside your engineers.</p>
    <div class="pj-cta">
      <a class="btn btn--mint" href="#project-brief">Tell me about your project <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>
      <a class="btn btn--ghost" href="work/index.html">See case studies</a>
    </div>
  </section>

  <section class="container pj-section">
    <h2 class="pj-title">What I can help with</h2>
    <ul class="pj-services">{service_html}</ul>
  </section>

  <section class="container pj-section">
    <h2 class="pj-title">How a project works</h2>
    <ol class="pj-steps">{step_html}</ol>
  </section>

  <section class="container pj-section">
    <h2 class="pj-title">Recent work</h2>
    <div class="pj-proofs">{proof_html}</div>
  </section>

  <section class="container pj-section" id="project-brief">
    <div class="pj-form-wrap">
      <div>
        <h2 class="pj-form-title">Tell me about your project</h2>
        <p class="pj-form-lede">A few details help me reply with something useful: what you're building, where it's stuck and when you need it.</p>
        <p class="pj-form-alt">Prefer email? <a href="mailto:abuzer@me.com">abuzer@me.com</a></p>
      </div>
      <form class="brief pj-form" action="https://formsubmit.co/abuzer.ad@gmail.com" method="POST" data-ajax-form>
        <input type="hidden" name="_subject" value="New project enquiry from portfolio" />
        <input type="hidden" name="_captcha" value="false" />
        <input type="hidden" name="_template" value="table" />
        <div class="field">
          <label for="pj-name">Your name</label>
          <input id="pj-name" name="name" type="text" autocomplete="name" required placeholder="Jane Smith" />
        </div>
        <div class="field">
          <label for="pj-email">Email</label>
          <input id="pj-email" name="email" type="email" autocomplete="email" required placeholder="jane@company.com" />
        </div>
        <div class="field">
          <label for="pj-company">Company <span class="pj-optional">(optional)</span></label>
          <input id="pj-company" name="company" type="text" autocomplete="organization" />
        </div>
        <div class="field">
          <label for="pj-type">What do you need?</label>
          <select id="pj-type" name="type">{options}</select>
        </div>
        <div class="field">
          <label for="pj-message">Project details</label>
          <textarea id="pj-message" name="message" rows="5" required placeholder="What you're building, what's not working, and your timeline."></textarea>
        </div>
        <div class="field field--trap" aria-hidden="true">
          <label for="pj-website">Leave this empty</label>
          <input id="pj-website" name="_honey" type="text" tabindex="-1" autocomplete="off" />
        </div>
        <button class="btn btn--mint btn--full" type="submit">Send project details <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></button>
        <p class="form-status" role="status" aria-live="polite"></p>
      </form>
    </div>
  </section>
</main>
"""
        + footer("", band=False)
    )


def main():
    projects = load_projects()

    for i, project in enumerate(projects):
        write(f"work/{project['id']}.html", case_page(project, i, projects))

    write("work/index.html", cases_index(projects))
    write("logos.html", logos_page())
    write("ai-first-design.html", ai_first_page())
    write("project.html", project_page())

    print(f"generated {len(projects)} case studies + index + logo gallery ({len(json.load(open(os.path.join(ROOT, 'tools/logos.json'))))} logos) + AI-first page + project page")


if __name__ == "__main__":
    main()
