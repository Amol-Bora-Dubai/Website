#!/usr/bin/env python3
"""Builds the Insights section of www.amolbora.ae.

Inputs (not published, because GitHub Pages skips folders that start with "_"):
  _content/posts.json      list of posts (metadata)
  _content/<slug>.html     the body of each post (plain HTML: h2, p, ul, table...)

Outputs:
  insights/<slug>.html     one page per post
  insights/index.html      the Insights listing page
  sitemap.xml              every page and post
  index.html               the "Latest insights" strip between the INSIGHTS markers

Run from the website's root folder:  python3 _tools/build_insights.py
"""
import html, json, os, re, sys
from datetime import date

SITE = "https://www.amolbora.ae"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTHOR = "Amol Bora & Co. team"
ORG = "Amol Bora Real Estate Valuation Services L.L.C."
TYPES = {"News": "news", "Article": "article"}
STATIC_PAGES = [("/", "monthly", "1.0"), ("/insights/", "daily", "0.9"),
                ("/property-valuation-dubai/", "monthly", "0.9"), ("/golden-visa-valuation/", "monthly", "0.8"),
                ("/gifting-inheritance-valuation/", "monthly", "0.8"), ("/reserve-fund-study/", "monthly", "0.8"),
                ("/corporate-tax-valuation/", "monthly", "0.8"), ("/portfolio-valuation/", "monthly", "0.8"),
                ("/business-valuation/", "monthly", "0.8"),
                ("/mortgage-valuation/", "monthly", "0.8"), ("/reinstatement-valuation/", "monthly", "0.8"),
                ("/litigation-valuation/", "monthly", "0.8"), ("/plant-machinery-valuation/", "monthly", "0.8"),
                ("/dld-valuation-certificate/", "monthly", "0.8"), ("/apartment-valuation/", "monthly", "0.8"),
                ("/villa-valuation/", "monthly", "0.8"), ("/land-valuation/", "monthly", "0.8"),
                ("/commercial-property-valuation/", "monthly", "0.8"), ("/hotel-valuation/", "monthly", "0.8"),
                ("/off-plan-valuation/", "monthly", "0.8"), ("/rental-valuation/", "monthly", "0.8"),
                ("/company-profile.pdf", "yearly", "0.6"),
                ("/privacy.html", "yearly", "0.3"), ("/terms.html", "yearly", "0.3")]

e = lambda s: html.escape(str(s), quote=True)


def fail(msg):
    sys.exit("ERROR: " + msg)


def nice_date(d):
    y, m, dd = map(int, d.split("-"))
    return date(y, m, dd).strftime("%-d %B %Y")


def load():
    with open(os.path.join(ROOT, "_content", "posts.json"), encoding="utf-8") as f:
        posts = json.load(f)
    seen = set()
    for p in posts:
        for k in ("slug", "title", "type", "date", "summary"):
            if not p.get(k):
                fail(f"post {p.get('slug','?')} is missing '{k}'")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", p["slug"]):
            fail(f"bad slug {p['slug']} (lowercase letters, numbers and hyphens only)")
        if p["slug"] in seen:
            fail(f"duplicate slug {p['slug']}")
        seen.add(p["slug"])
        if p["type"] not in TYPES:
            fail(f"post {p['slug']}: type must be News or Article")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", p["date"]):
            fail(f"post {p['slug']}: date must be YYYY-MM-DD")
        body_path = os.path.join(ROOT, "_content", p["slug"] + ".html")
        if not os.path.exists(body_path):
            fail(f"missing body file _content/{p['slug']}.html")
        with open(body_path, encoding="utf-8") as f:
            p["body"] = f.read().strip()
        if re.search(r"<\s*(script|iframe|style|form)\b", p["body"], re.I):
            fail(f"post {p['slug']}: body may not contain script, iframe, style or form tags")
        words = len(re.sub(r"<[^>]+>", " ", p["body"]).split())
        p["read_min"] = max(1, round(words / 220))
        p.setdefault("sources", [])
    posts.sort(key=lambda p: (p["date"], p.get("order", 0)), reverse=True)
    return posts


def head(title, desc, path, og_type="website", extra=""):
    url = SITE + path
    return f"""<!doctype html>
<html lang="en">
<head>
<!-- Google tag (GTM-WT7T7FNR) -->
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-WT7T7FNR"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
</script>
<link rel="canonical" href="{url}">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#8b1e1e">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Amol Bora &amp; Co.">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/hero.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}/hero.jpg">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="Amol Bora Market Insights" href="{SITE}/insights/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Cormorant+Garamond:ital,wght@0,500;1,500;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" onload="this.onload=null;this.rel='stylesheet'"><noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Cormorant+Garamond:ital,wght@0,500;1,500;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap"></noscript>
<link rel="stylesheet" href="/insights/insights.css">
{extra}</head>
<body>
<nav class="band"><div class="wrap">
  <a class="brand" href="/"><img src="/logo.webp" width="587" height="180" alt="{e(ORG)}"></a>
  <div class="links"><a class="back" href="/">&larr; Website</a>{'' if path == '/insights/' else '<a class="back" href="/insights/">Market Insights</a>'}<a class="cta" href="/#contact" data-track="insights_request">Request a valuation</a></div>
</div></nav>
"""


FOOT = f"""<footer class="band"><div class="wrap">
  <div class="fcol"><h3>Property types</h3><ul><li><a href="/dld-valuation-certificate/">DLD valuation certificate</a></li><li><a href="/apartment-valuation/">Apartment</a></li><li><a href="/villa-valuation/">Villa &amp; townhouse</a></li><li><a href="/land-valuation/">Land &amp; plots</a></li><li><a href="/commercial-property-valuation/">Commercial property</a></li><li><a href="/hotel-valuation/">Hotel</a></li><li><a href="/off-plan-valuation/">Off-plan</a></li><li><a href="/rental-valuation/">Rental valuation</a></li></ul></div>
  <span class="fsoc"><a href="https://wa.me/message/PJZUCC4JEBPLK1" target="_blank" rel="noopener">WhatsApp</a> &middot; <a href="https://www.linkedin.com/company/amolboradubai/" target="_blank" rel="noopener">LinkedIn</a> &middot; <a href="https://www.facebook.com/profile.php?id=61597807593703" target="_blank" rel="noopener">Facebook</a> &middot; <a href="https://www.instagram.com/amolbora.ae/" target="_blank" rel="noopener">Instagram</a> &middot; <a href="https://share.google/dlaczX56ZGOqSp3gW" target="_blank" rel="noopener">Google</a></span>
  <span>&copy; {date.today().year} {e(ORG)} &middot; <b>DLD licence no.</b> 1643876 &middot; <b>RERA registration no.</b> 63756 &middot; <b>RERA valuer card no.</b> 101337</span>
  <span><a href="/privacy.html">Privacy Policy</a> &middot; <a href="/terms.html">Terms of Service</a> &middot; <a href="https://amolbora.com/" target="_blank" rel="noopener" data-track="footer_india">India website ↗</a></span>
</div></footer>
<script>
window.dataLayer=window.dataLayer||[];
document.addEventListener('click',function(e){{var t=e.target.closest('[data-track]');if(t)window.dataLayer.push({{event:'cta_click',cta:t.getAttribute('data-track'),text:t.textContent.trim()}});}});
</script>
</body>
</html>
"""


def card(p):
    t = TYPES[p["type"]]
    return f"""<a class="card" href="/insights/{p['slug']}.html" data-type="{t}">
  <div class="top"><span class="tag {t}">{e(p['type'])}</span><time datetime="{p['date']}">{nice_date(p['date'])}</time></div>
  <div class="body"><h2>{e(p['title'])}</h2><p>{e(p['summary'])}</p><span class="more">Read more &rarr;</span></div>
</a>"""


def build_post(p, posts):
    path = f"/insights/{p['slug']}.html"
    desc = p.get("description") or p["summary"]
    ld = {"@context": "https://schema.org", "@type": "NewsArticle" if p["type"] == "News" else "Article",
          "headline": p["title"][:110], "description": desc, "datePublished": p["date"],
          "dateModified": p.get("updated", p["date"]), "mainEntityOfPage": SITE + path,
          "image": [SITE + "/hero.jpg"],
          "author": {"@type": "Organization", "name": AUTHOR, "url": SITE},
          "publisher": {"@type": "Organization", "name": ORG, "logo": {"@type": "ImageObject", "url": SITE + "/logo.png"}}}
    extra = ('<meta property="article:published_time" content="%s">\n' % p["date"] +
             ('<meta property="article:modified_time" content="%s">\n' % p["updated"] if p.get("updated") and p["updated"] != p["date"] else "") +
             '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n")
    others = [o for o in posts if o["slug"] != p["slug"]][:4]
    more = "".join(f'<li><a href="/insights/{o["slug"]}.html">{e(o["title"])}</a><span>{nice_date(o["date"])}</span></li>' for o in others)
    srcs = ""
    if p["sources"]:
        items = "".join(f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener nofollow">{e(s["title"])}</a></li>' for s in p["sources"])
        srcs = f'<div class="sources"><h2>Sources</h2><ol>{items}</ol></div>'
    share_url = SITE + path
    from urllib.parse import quote
    share = (f'<div class="share"><a href="https://www.linkedin.com/sharing/share-offsite/?url={quote(share_url, safe="")}" target="_blank" rel="noopener" data-track="share_linkedin">Share on LinkedIn</a>'
             f'<a href="https://wa.me/?text={quote(p["title"] + " " + share_url, safe="")}" target="_blank" rel="noopener" data-track="share_whatsapp">Share on WhatsApp</a></div>')
    out = head(p["title"] + " | Amol Bora Market Insights", desc, path, "article", extra)
    out += f"""<header class="ph band"><div class="wrap">
  <span class="eyebrow">{e(p['type'])} &middot; Market Insights</span>
  <h1>{e(p['title'])}</h1>
  <p>{e(p['summary'])}</p>
  <div class="meta"><span>By {e(AUTHOR)}</span><time datetime="{p['date']}">{nice_date(p['date'])}</time><span>{p['read_min']} min read</span></div>
</div></header>
<main class="post band"><div class="wrap">
  <article>
{p['body']}
<div class="note"><p>This {('brief' if p['type']=='News' else 'article')} is general information, not financial, legal or investment advice. Figures come from the sources listed and may be revised. For a valuation you can rely on, speak to a RERA-registered valuer.</p></div>
{srcs}
{share}
  </article>
  <aside class="side">
    <div class="box"><h3>Need a valuation?</h3><p>RICS and RERA-registered valuers in Business Bay, Dubai. Bank, Golden Visa, court and audit valuations.</p><a class="btn" href="/#contact" data-track="post_request">Request a valuation</a></div>
    {'<div class="box"><h3>More market insights</h3><ul>' + more + '</ul></div>' if more else ''}
  </aside>
</div></main>
"""
    return out + FOOT


def build_index(posts):
    desc = "Dubai real estate news, market briefs and valuation guides from the RICS and RERA-registered valuers at Amol Bora Real Estate Valuation Services, Business Bay."
    ld = {"@context": "https://schema.org", "@type": "Blog", "name": "Amol Bora Market Insights", "url": SITE + "/insights/",
          "publisher": {"@type": "Organization", "name": ORG},
          "blogPost": [{"@type": "BlogPosting", "headline": p["title"][:110], "datePublished": p["date"],
                        "url": f"{SITE}/insights/{p['slug']}.html"} for p in posts[:20]]}
    extra = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    out = head("Market Insights: Dubai Real Estate News & Valuation Guides | Amol Bora", desc, "/insights/", "website", extra)
    cards = "\n".join(card(p) for p in posts) or '<p class="empty">New market insights are on the way.</p>'
    out += f"""<header class="ph band"><div class="wrap">
  <span class="eyebrow">Dubai real estate news &amp; valuation guides</span>
  <h1>Market Insights</h1>
  <p>Market briefs, rule changes and practical guides from our RICS and RERA-registered valuers, written for owners, buyers, banks and businesses in the UAE.</p>
</div></header>
<main class="band"><div class="wrap">
  <div class="filters" role="group" aria-label="Filter market insights">
    <button type="button" aria-pressed="true" data-f="all">All</button><button type="button" aria-pressed="false" data-f="news">News</button><button type="button" aria-pressed="false" data-f="article">Articles</button>
  </div>
  <div class="grid">
{cards}
  </div>
  <div class="vmore-wrap"><button type="button" class="vmore" hidden>View more</button></div>
</div></main>
<script>
(function(){{
var STEP=3, shown=STEP, f='all', more=document.querySelector('.vmore');
var cards=[].slice.call(document.querySelectorAll('.grid .card'));
function draw(){{var match=cards.filter(function(c){{return f==='all'||c.getAttribute('data-type')===f;}});
cards.forEach(function(c){{c.hidden=true;}});
match.forEach(function(c,i){{c.hidden=i>=shown;}});
more.hidden=match.length<=shown;}}
document.querySelectorAll('.filters button').forEach(function(b){{b.addEventListener('click',function(){{f=b.getAttribute('data-f');shown=STEP;
document.querySelectorAll('.filters button').forEach(function(x){{x.setAttribute('aria-pressed',x===b?'true':'false');}});draw();}});}});
more.addEventListener('click',function(){{shown+=STEP;draw();}});
draw();
}})();
</script>
"""
    return out + FOOT


def build_sitemap(posts):
    today = posts[0]["date"] if posts else date.today().isoformat()
    rows = []
    for path, freq, pri in STATIC_PAGES:
        lm = today if path in ("/", "/insights/") else ("2026-12-11" if path in ("/company-profile.pdf", "/privacy.html", "/terms.html") else "2026-12-20")
        rows.append(f"  <url>\n    <loc>{SITE}{path}</loc>\n    <lastmod>{lm}</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{pri}</priority>\n  </url>")
    for p in posts:
        rows.append(f"  <url>\n    <loc>{SITE}/insights/{p['slug']}.html</loc>\n    <lastmod>{p.get('updated', p['date'])}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>")
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n"


def build_feed(posts):
    from email.utils import format_datetime
    from datetime import datetime, timezone, timedelta
    items = []
    for p in posts[:30]:
        y, m, d = map(int, p["date"].split("-"))
        pub = format_datetime(datetime(y, m, d, 8, 0, tzinfo=timezone(timedelta(hours=4))))
        link = f"{SITE}/insights/{p['slug']}.html"
        items.append(f"<item><title>{e(p['title'])}</title><link>{link}</link><guid>{link}</guid><pubDate>{pub}</pubDate><category>{e(p['type'])}</category><description>{e(p['summary'])}</description></item>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Amol Bora Market Insights</title>'
            f"<link>{SITE}/insights/</link><description>Dubai real estate news and valuation insights</description><language>en</language>"
            + "".join(items) + "</channel></rss>\n")


def update_home(posts):
    path = os.path.join(ROOT, "index.html")
    with open(path, encoding="utf-8") as f:
        s = f.read()
    a, b = "<!--INSIGHTS:START-->", "<!--INSIGHTS:END-->"
    if a not in s or b not in s:
        print("note: index.html has no INSIGHTS markers; home page strip not updated")
        return
    cards = "".join(
        f'<a class="ins-card" href="/insights/{p["slug"]}.html" data-track="home_insight"><span class="ins-tag">{e(p["type"])} &middot; {nice_date(p["date"])}</span><b>{e(p["title"])}</b><span class="ins-sum">{e(p["summary"])}</span></a>'
        for p in posts[:3])
    i, j = s.index(a) + len(a), s.index(b)
    s = s[:i] + cards + s[j:]
    # the home insights strip has no "View more" link (owner's request); drop it if it ever comes back
    s = re.sub(r'\n?\s*<div class="ins-vmore">.*?</div>', '', s, flags=re.S)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)


def write(rel, text):
    full = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


# Service landing pages show only posts about their own service (by the post's "service" key).
LANDING = {"golden-visa-valuation": "golden-visa", "business-valuation": "business",
           "gifting-inheritance-valuation": "gifting", "mortgage-valuation": "mortgage", "corporate-tax-valuation": "corporate-tax",
           "portfolio-valuation": "portfolio", "litigation-valuation": "legal", "reserve-fund-study": "reserve-fund",
           "reinstatement-valuation": "reinstatement", "plant-machinery-valuation": "plant-machinery",
           "dld-valuation-certificate": "dld-certificate", "apartment-valuation": "apartment", "villa-valuation": "villa",
           "land-valuation": "land", "commercial-property-valuation": "commercial", "hotel-valuation": "hotel",
           "off-plan-valuation": "off-plan", "rental-valuation": "rental"}
LANDING_TITLES = {"market": "Dubai property market news", "golden-visa": "Golden Visa insights", "business": "Business valuation insights",
                  "gifting": "Gifting and inheritance insights", "mortgage": "Mortgage valuation insights",
                  "corporate-tax": "Corporate tax and IFRS insights", "portfolio": "Portfolio valuation insights",
                  "legal": "Property law and dispute insights", "reserve-fund": "Reserve fund insights",
                  "reinstatement": "Reinstatement and insurance insights", "plant-machinery": "Plant and machinery insights",
                  "dld-certificate": "DLD valuation certificate insights", "apartment": "Apartment valuation insights",
                  "villa": "Villa and townhouse insights", "land": "Land and plot insights", "commercial": "Commercial property insights",
                  "hotel": "Hotel valuation insights", "off-plan": "Off-plan property insights", "rental": "Rental valuation insights"}


SLOT_KEYS = {"golden visa": "golden-visa", "business valuation": "business", "legal insights": "legal", "legal": "legal",
             "gifting & inheritance": "gifting", "gifting and inheritance": "gifting", "mortgage": "mortgage",
             "corporate tax / ifrs": "corporate-tax", "corporate tax": "corporate-tax", "portfolio": "portfolio",
             "reserve fund": "reserve-fund", "reinstatement": "reinstatement", "plant & machinery": "plant-machinery",
             "plant and machinery": "plant-machinery", "dld valuation certificate": "dld-certificate", "dld certificate": "dld-certificate",
             "apartment": "apartment", "villa": "villa", "villa & townhouse": "villa", "land": "land", "land & plots": "land",
             "commercial": "commercial", "commercial property": "commercial", "hotel": "hotel", "off-plan": "off-plan", "rental": "rental",
             "rental valuation": "rental"}


def post_service(p):
    s = (p.get("service") or "").strip().lower()
    s = SLOT_KEYS.get(s, s)
    if s in LANDING_TITLES:
        return s
    return "market" if p.get("type") == "News" else ""


def update_landing_pages(posts):
    a, b = "<!--LP-INSIGHTS:START-->", "<!--LP-INSIGHTS:END-->"
    for folder, svc in LANDING.items():
        path = os.path.join(ROOT, folder, "index.html")
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            s = f.read()
        if a not in s or b not in s:
            continue
        mine = [p for p in posts if post_service(p) == svc or svc in [SLOT_KEYS.get(x.strip().lower(), x.strip().lower()) for x in p.get("also", [])]][:3]
        block = ""
        if mine:
            cards = "".join(
                f'<a class="lpc" href="/insights/{p["slug"]}.html" data-track="lp_insight"><span class="tag">{e(p["type"])} &middot; {nice_date(p["date"])}</span><b>{e(p["title"])}</b><span class="sum">{e(p["summary"])}</span></a>'
                for p in mine)
            block = (f'<section class="sec band lpi" aria-label="Market insights"><div class="wrap"><div class="head"><span class="eyebrow">Market insights</span>'
                     f'<h2>{e(LANDING_TITLES[svc])}</h2></div><div class="grid">{cards}</div>'
                     f'<div class="all"><a href="/insights/" data-track="lp_insights_all">All market insights &rarr;</a></div></div></section>')
        i, j = s.index(a) + len(a), s.index(b)
        s = s[:i] + block + s[j:]
        with open(path, "w", encoding="utf-8") as f:
            f.write(s)


def main():
    posts = load()
    for p in posts:
        write(f"insights/{p['slug']}.html", build_post(p, posts))
    write("insights/index.html", build_index(posts))
    write("insights/feed.xml", build_feed(posts))
    write("sitemap.xml", build_sitemap(posts))
    update_home(posts)
    update_landing_pages(posts)
    print(f"built {len(posts)} post(s); latest: {SITE}/insights/{posts[0]['slug']}.html" if posts else "built 0 posts")


if __name__ == "__main__":
    main()
