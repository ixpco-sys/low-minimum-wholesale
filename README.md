# Low Minimum Wholesale: site repo

Static directory site. Plain HTML/CSS, one small Python build script (stdlib only).

```
site.json        registry: site name, base_url, categories, every page's metadata
content/         page bodies (HTML fragments), one file per page: slug with "/" replaced by "__"
assets/          style.css (copied to docs/assets)
build.py         content + site.json -> docs/  (HTML, sitemap.xml, robots.txt, 404.html, JSON-LD)
check.py         QA: broken links, duplicate titles/descriptions, JSON-LD parses, sitemap matches pages
docs/            GENERATED output that gets published. Never hand-edit; rebuild instead.
LOG.md           one row per published page
```

`docs/` is the folder GitHub Pages serves ("main branch, /docs").

## Add a guide page (nightly routine)

1. **Research first.** Read each supplier's own terms page (curl it, convert to text, save snapshots in `/workspace/mogul-research/src/`). Write only what the page says; if a term isn't public, write "not stated". No duplicates of an existing page (check `site.json`). No affiliate links unless one is actually approved.
2. **Body:** copy `content/candles__low-minimum-wholesale-candle-suppliers.html` as a template to `content/<category>__<page-slug>.html` (slug path `a/b` becomes `a__b`). Keep: lead paragraph, side-by-side table, one `<section class="supplier" id="...">` per supplier with a `<p class="src">` source line carrying the date read, "what we could not find", and links to the hub, `../../about/` and `../../affiliate-disclosure/`. Use `rel="nofollow noopener"` on supplier links, `rel="sponsored nofollow noopener"` on affiliate links.
3. **Register it** in `site.json` under `pages`: `slug` (`category/page-slug`), `kind: "guide"`, `category`, `title` (<= ~65 chars, unique), `h1`, `description` (<= ~160 chars, unique), `summary` (one line shown on home and hub), `query` (target search query), `published`, `updated` (YYYY-MM-DD), `affiliate` (list of affiliate URLs on the page, or `[]`), `items` (name + url for every supplier listed; becomes the ItemList schema).
4. **New category?** Add it to `categories` (slug, title, hub_title, description, intro) and add its link to the nav in `build.py` (`nav = ...`). Only create a category when it has a real guide to list. Remove it from `planned_categories` if it was there.
5. **Sitemap, hubs, home** update themselves: `build.py` regenerates `sitemap.xml`, the category hub, the home page's category and latest-guide lists, breadcrumbs and schema from `site.json`. There is nothing to edit by hand.
6. **Build and check:** `BASE_URL=<live base> python3 build.py && BASE_URL=<live base> python3 check.py` (omit `BASE_URL` if `site.json` `base_url` is already the live URL). `check.py` must say `problems 0`.
7. **Log it:** add a row to `LOG.md` (date, URL, target query, affiliate links).
8. **Publish** (see below), then curl the new page URL and `sitemap.xml` on the live site.

## Affiliate links

Not live yet. Put the link inside the relevant supplier section, add the URL to that page's `affiliate` list in `site.json` (the build then shows the disclosure banner at the top of the page), and record it in `LOG.md`. Update `content/affiliate-disclosure.html` ("Current status") and `content/about.html` ("No affiliate links are live at this time") when the first one goes live.

## Publishing

Status as of 2026-12-08: **not published**. Needs GitHub connected plus an empty repo (see below). Once set up:

```
cd /workspace/mogul-site
BASE_URL=https://<github-user>.github.io/<repo> python3 build.py
BASE_URL=https://<github-user>.github.io/<repo> python3 check.py
git add -A && git commit -m "add <page>" && git push origin main
```

GitHub Pages: repo Settings > Pages > Deploy from branch `main`, folder `/docs`. After the first deploy, set `base_url` in `site.json` to the live base URL so a plain `python3 build.py` is correct, and update LOG.md. If a custom domain is bought later, change `base_url` and add a `CNAME` file via `assets/` handling in `build.py`.

## Open items

- Public contact address for corrections (about page says one "will be added"). Kevin's call.
- Affiliate programs: none approved yet (Faire, SaleHoo candidates in `/workspace/mogul-research/niche-shortlist-2026-12-08.md`).
