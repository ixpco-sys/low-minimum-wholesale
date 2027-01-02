#!/usr/bin/env python3
"""Static site builder. Reads site.json + content/*.html, writes docs/.
Usage: python3 build.py            (uses base_url from site.json)
       BASE_URL=https://x.github.io/repo python3 build.py
No dependencies beyond the standard library."""
import json, os, shutil, html, re, sys
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")
cfg = json.load(open(os.path.join(ROOT, "site.json")))
BASE = os.environ.get("BASE_URL", cfg["base_url"]).rstrip("/")
PREFIX = urlparse(BASE).path.rstrip("/")  # "" or "/repo"
NAME = cfg["name"]
e = html.escape

def href(path):  # path like "about/" or ""
    return f"{PREFIX}/{path}"

def abs_url(path):
    return f"{BASE}/{path}"

def page_path(p):
    return p["slug"] + "/"

pages = cfg["pages"]
cats = {c["slug"]: c for c in cfg["categories"]}

def jsonld(*objs):
    return "".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>\n' for o in objs)

def breadcrumb(trail):  # [(name, path)]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": abs_url(p)}
                                for i, (n, p) in enumerate(trail)]}

def layout(title, desc, path, body, schema="", crumbs=None, noindex=False):
    nav = "".join(f'<a href="{href(h)}">{e(t)}</a>' for t, h in
                  [("Candles", "candles/"), ("Marketplaces", "marketplaces/"), ("Cards", "stationery/"), ("Bath & body", "bath-body/"), ("Jewelry", "jewelry/"), ("Home decor", "home-decor/"), ("Kitchen", "kitchen/"), ("Pet", "pet/"), ("Tea", "tea/"), ("Coffee", "coffee/"), ("Chocolate", "chocolate/"), ("Apparel", "apparel/"), ("Puzzles", "puzzles-games/"), ("Toys", "toys/"), ("About", "about/"), ("Disclosure", "affiliate-disclosure/")])
    crumb_html = ""
    if crumbs:
        parts = [f'<a href="{href(p)}">{e(n)}</a>' for n, p in crumbs[:-1]] + [e(crumbs[-1][0])]
        crumb_html = f'<nav class="crumbs" aria-label="Breadcrumb">{" › ".join(parts)}</nav>'
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    canon = f'<link rel="canonical" href="{abs_url(path)}">\n' if not noindex else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="Afol_Tfkm4VepsTwGd1rq9ayEe6vDJDhjRHgoZbLcc4">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{canon}{robots}<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(NAME)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{abs_url(path)}">
<meta name="theme-color" content="#1f3a34">
<link rel="stylesheet" href="{href('assets/style.css')}">
{schema}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
<a class="brand" href="{href('')}">{e(NAME)}</a>
<nav class="top" aria-label="Main">{nav}</nav>
</div></header>
<main id="main" class="wrap">
{crumb_html}
{body}
</main>
<footer class="site"><div class="wrap">
<p>{e(NAME)} is an independent directory. Terms change; always confirm on the supplier's own page before ordering. <a href="{href('about/')}">How we check</a> · <a href="{href('affiliate-disclosure/')}">Affiliate disclosure</a></p>
</div></footer>
</body>
</html>
"""

def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full) or OUT, exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)

def body_of(p):
    return open(os.path.join(ROOT, "content", p["slug"].replace("/", "__") + ".html"), encoding="utf-8").read()

def aff_banner(p):
    if p.get("affiliate"):
        return ('<p class="notice"><strong>Disclosure:</strong> this page contains affiliate links. '
                'If you sign up or order through them we may earn a commission at no cost to you. '
                f'It does not change what we list or how we rank it. <a href="{href("affiliate-disclosure/")}">Details</a>.</p>')
    return ""

# clean output (keep nothing stale)
if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))

guides = [p for p in pages if p["kind"] == "guide"]
org = {"@context": "https://schema.org", "@type": "Organization", "name": NAME, "url": abs_url("")}
website = {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": abs_url(""),
           "description": cfg["tagline"]}

# home
cards = ""
for c in cfg["categories"]:
    n = len([g for g in guides if g["category"] == c["slug"]])
    cards += (f'<li><a href="{href(c["slug"] + "/")}"><strong>{e(c["title"])}</strong></a>'
              f'<span>{n} guide{"s" if n != 1 else ""} · {e(c["description"])}</span></li>')
planned = ", ".join(e(x) for x in cfg["planned_categories"])
latest = "".join(f'<li><a href="{href(page_path(g))}">{e(g["h1"])}</a>'
                 f'<span>{e(g["summary"])} Checked {e(g["updated"])}.</span></li>'
                 for g in sorted(guides, key=lambda g: g["updated"], reverse=True))
home_body = f"""<section class="hero">
<h1>{e(NAME)}</h1>
<p class="lead">{e(cfg["tagline"])} Each guide lists real suppliers with the opening minimum, reorder minimum, payment terms and resale rules read from the supplier's own wholesale page, with the date we read it.</p>
</section>
<h2>Browse by category</h2>
<ul class="cards">{cards}</ul>
<p class="muted">Coming later, only when there is a researched guide to put in them: {planned}.</p>
<h2>Latest guides</h2>
<ul class="cards">{latest}</ul>
<h2>How this works</h2>
<p>Every number on this site is read from a supplier's own page and dated. If a term is not public we say "not stated" instead of guessing. Read the <a href="{href('about/')}">methodology</a> and the <a href="{href('affiliate-disclosure/')}">affiliate disclosure</a>.</p>"""
write("index.html", layout(f"{NAME}: Wholesale Suppliers for Small Shops",
      "Directory of wholesale suppliers with low order minimums for boutiques, gift shops and Etsy sellers. Terms read on each supplier's own page and dated.",
      "", home_body, jsonld(org, website)))

# category hubs
for c in cfg["categories"]:
    items = [g for g in guides if g["category"] == c["slug"]]
    lis = "".join(f'<li><a href="{href(page_path(g))}"><strong>{e(g["h1"])}</strong></a>'
                  f'<span>{e(g["summary"])} Checked {e(g["updated"])}.</span></li>' for g in items)
    body = f'<h1>{e(c["title"])}</h1><p class="lead">{e(c["intro"])}</p><h2>Guides</h2><ul class="cards">{lis}</ul>'
    path = c["slug"] + "/"
    crumbs = [("Home", ""), (c["title"], path)]
    write(path + "index.html", layout(f'{c["hub_title"]} | {NAME}',
          c["description"], path, body, jsonld(breadcrumb(crumbs)), crumbs))

# content pages
for p in pages:
    path = page_path(p)
    body = body_of(p)
    schema = []
    if p["kind"] == "guide":
        c = cats[p["category"]]
        crumbs = [("Home", ""), (c["title"], c["slug"] + "/"), (p["h1"], path)]
        schema.append(breadcrumb(crumbs))
        schema.append({"@context": "https://schema.org", "@type": "ItemList", "name": p["h1"],
                       "numberOfItems": len(p["items"]),
                       "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": it["name"], "url": it["url"]}
                                           for i, it in enumerate(p["items"])]})
        schema.append({"@context": "https://schema.org", "@type": "Article", "headline": p["h1"],
                       "description": p["description"], "datePublished": p["published"],
                       "dateModified": p["updated"], "mainEntityOfPage": abs_url(path),
                       "author": {"@type": "Organization", "name": NAME},
                       "publisher": {"@type": "Organization", "name": NAME}})
        meta = f'<p class="meta">Terms checked {e(p["updated"])}. First published {e(p["published"])}.</p>'
        top = f'<h1>{e(p["h1"])}</h1>{meta}{aff_banner(p)}'
    else:
        crumbs = [("Home", ""), (p["h1"], path)]
        schema.append(breadcrumb(crumbs))
        top = f'<h1>{e(p["h1"])}</h1>'
    write(path + "index.html", layout(p["title"], p["description"], path, top + body, jsonld(*schema), crumbs))

# 404
write("404.html", layout(f"Page not found | {NAME}", "Page not found.", "404.html",
      f'<h1>Page not found</h1><p><a href="{href("")}">Back to the home page</a>.</p>', noindex=True))

# sitemap, robots
urls = [("", max(p["updated"] for p in pages))]
urls += [(c["slug"] + "/", max(g["updated"] for g in guides if g["category"] == c["slug"])) for c in cfg["categories"]]
urls += [(page_path(p), p["updated"]) for p in pages]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for path, d in urls:
    sm.append(f"<url><loc>{abs_url(path)}</loc><lastmod>{d}</lastmod></url>")
sm.append("</urlset>")
write("sitemap.xml", "\n".join(sm) + "\n")
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
open(os.path.join(OUT, ".nojekyll"), "w").close()
print(f"built {len(urls)} urls, base={BASE}")
