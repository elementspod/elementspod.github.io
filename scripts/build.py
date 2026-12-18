#!/usr/bin/env python3
"""Build the static site for elementspod.com into _site/.

Inputs: data/episodes.json, data/topics.json, data/redirects.json,
data/notes/<youtube id>.txt (show notes), content/*.md (hand-written pages),
static/ (copied as is). Standard library only.
"""
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "_site"
SITE = "https://elementspod.com"
SHOW = "The Elements of Deep Sea Mining"
TAGLINE = "Long conversations with the people inside the deep-sea mining debate."
LINKS = {
    "YouTube": "https://www.youtube.com/@ElementsPod",
    "Spotify": "https://open.spotify.com/show/0cTLvd4CZZ4m4GVgmFrGZS",
    "Apple Podcasts": "https://podcasts.apple.com/podcast/id1796463243",
    "Substack": "https://tradingoff.substack.com",
}
RSS = "https://api.substack.com/feed/podcast/3429720/s/186305.rss"
MORE_PLAYERS = {
    "YouTube Music": "https://music.youtube.com/playlist?list=PLWiS6LSGP2Bv7qORv-Abhqmmal_CicnzO",
    "Pocket Casts": "https://pca.st/itunes/1796463243",
    "Castbox": "https://castbox.fm/channel/id6477985",
}
SUBSCRIBE = ('<section class="subscribe"><h2>Get each new episode by email</h2>'
             '<p>One email when a new episode is out, through our Substack. No spam.</p>'
             '<iframe src="https://tradingoff.substack.com/embed" title="Subscribe by email" loading="lazy" '
             'height="150" scrolling="no"></iframe></section>')
ICONS = {
    "YouTube": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M23 7.2s-.2-1.6-.9-2.3c-.9-.9-1.9-.9-2.3-1C16.6 3.6 12 3.6 12 3.6s-4.6 0-7.8.3c-.4.1-1.4.1-2.3 1C1.2 5.6 1 7.2 1 7.2S.8 9.1.8 11v1.8c0 1.9.2 3.8.2 3.8s.2 1.6.9 2.3c.9.9 2 .9 2.5 1 1.8.2 7.6.2 7.6.2s4.6 0 7.8-.3c.4-.1 1.4-.1 2.3-1 .7-.7.9-2.3.9-2.3s.2-1.9.2-3.8V11c0-1.9-.2-3.8-.2-3.8zM9.7 15.3V8.6l6.2 3.4-6.2 3.3z"/></svg>',
    "Spotify": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 1a11 11 0 1 0 0 22 11 11 0 0 0 0-22zm5 15.9a.7.7 0 0 1-.9.2c-2.6-1.6-5.8-1.9-9.6-1a.7.7 0 1 1-.3-1.3c4.1-.9 7.7-.5 10.6 1.2.3.2.4.6.2.9zm1.3-3a.9.9 0 0 1-1.2.3c-2.9-1.8-7.4-2.3-10.9-1.3a.9.9 0 0 1-.5-1.7c4-1.2 8.9-.6 12.3 1.5.4.2.5.8.3 1.2zm.1-3.1C14.9 8.7 9 8.5 5.6 9.5a1 1 0 1 1-.6-2c3.9-1.2 10.4-1 14.4 1.4a1 1 0 1 1-1 1.8z"/></svg>',
    "Apple Podcasts": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 1a10 10 0 0 0-3.6 19.3l.3-2A8 8 0 1 1 20 12a8 8 0 0 1-4.7 7.3l.3 2A10 10 0 0 0 12 1zm0 4a6 6 0 0 0-3 11.2l.3-2.2a4 4 0 1 1 5.4 0l.3 2.2A6 6 0 0 0 12 5zm0 4.2a1.9 1.9 0 1 0 0 3.8 1.9 1.9 0 0 0 0-3.8zm-1.3 5c-.6 0-.9.4-.9 1l.7 6c.1.6.5.8 1.5.8s1.4-.2 1.5-.8l.7-6c0-.6-.3-1-.9-1h-2.6z"/></svg>',
    "Substack": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M3 3h18v2.5H3zm0 4.7h18v2.5H3zm0 4.8h18V22l-9-5-9 5z"/></svg>',
}
NAV = [("Start here", "/start-here/"), ("Episodes", "/episodes/"), ("Topics", "/topics/"), ("About", "/about/")]

esc = html.escape


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


EPISODES = load("episodes.json")
import hashlib
GC = "https://elementspod.goatcounter.com/count"
GC_JS = "https://gc.zgo.at/count.js"
VERSION = hashlib.sha1(((ROOT / "static" / "style.css").read_bytes() + (ROOT / "static" / "site.js").read_bytes())).hexdigest()[:8]
TOPICS = load("topics.json")
REDIRECTS = load("redirects.json")
TOPIC = {t["slug"]: t for t in TOPICS}
BY_NUM = {e["num"]: e for e in EPISODES}


# ---------- text helpers ----------

URL_RE = re.compile(r"(https?://[^\s<>()]+[^\s<>().,;:!?'\"])|(\b(?:[a-z0-9-]+\.)+(?:com|org|net|io|no|edu|int|gov|uk|de|ca|au|substack\.com)(?:/[^\s<>()]*[^\s<>().,;:!?'\"])?)", re.I)


def linkify(text):
    out, pos = [], 0
    for m in URL_RE.finditer(text):
        out.append(esc(text[pos:m.start()]))
        url = m.group(0)
        href = url if url.lower().startswith("http") else "https://" + url
        out.append(f'<a href="{esc(href)}" rel="nofollow noopener">{esc(url)}</a>')
        pos = m.end()
    out.append(esc(text[pos:]))
    return "".join(out)


def clean_title(t):
    """'#45 Seamount Crusts with Thomas Kuhn' -> 'Seamount Crusts with Thomas Kuhn'."""
    return re.sub(r"^\s*#\d+\s*[:.\-–—]?\s*", "", t).strip()


def duration(secs):
    if not secs:
        return ""
    h, m = divmod(round(secs / 60), 60)
    return f"{h} h {m} min" if h else f"{m} min"


def nice_date(iso):
    y, m, d = map(int, iso.split("-"))
    return date(y, m, d).strftime("%-d %B %Y")


TS_RE = re.compile(r"^\(?((?:\d{1,2}:)?\d{1,2}:\d{2})\)?\s*[-–—:|]?\s*(.+)$")


def to_secs(ts):
    s = 0
    for part in ts.split(":"):
        s = s * 60 + int(part)
    return s


def parse_notes(text):
    """Split YouTube show notes into summary paragraphs, chapters and other blocks."""
    summary, chapters, extra = [], [], []
    block, in_summary = [], True
    for raw in text.replace("\r", "").split("\n"):
        line = raw.strip()
        m = TS_RE.match(line)
        if m:
            in_summary = False
            chapters.append((to_secs(m.group(1)), m.group(1), m.group(2).strip()))
            continue
        if re.match(r"^(chapters|timestamps)\b:?$", line, re.I):
            in_summary = False
            continue
        if re.match(r"^(follow|resources|links|connect|find|guest|more from|subscribe|🎧|📩|website)", line, re.I):
            in_summary = False
        if not line:
            if block:
                (summary if in_summary else extra).append(block)
                block = []
            continue
        block.append(line)
    if block:
        (summary if in_summary else extra).append(block)
    return summary, chapters, extra


# ---------- markdown (small subset) for content/*.md ----------

def md_inline(s):
    s = esc(s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"\{\{ep:(\d+)\}\}", lambda m: ep_link(int(m.group(1))), s)
    return s


def md(text):
    out, para, items = [], [], []

    def flush():
        if para:
            out.append("<p>" + md_inline(" ".join(para)) + "</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{md_inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for line in text.split("\n"):
        s = line.rstrip()
        if not s.strip():
            flush()
        elif s.startswith("#"):
            flush()
            level = len(s) - len(s.lstrip("#"))
            out.append(f"<h{level}>{md_inline(s.lstrip('#').strip())}</h{level}>")
        elif re.match(r"^\s*[-*] ", s):
            if para:
                flush()
            items.append(re.sub(r"^\s*[-*] ", "", s))
        else:
            if items:
                flush()
            para.append(s.strip())
    flush()
    return "\n".join(out)


def ep_link(num):
    e = BY_NUM.get(num)
    if not e:
        return f"#{num}"
    return f'<a href="/episodes/{num}/">#{num} {esc(clean_title(e["title"]))}</a>'


# ---------- page shell ----------

def page(path, title, body, description="", extra_head="", canonical=None):
    full_title = f"{title} | {SHOW}" if title != SHOW else SHOW
    canonical = canonical or SITE + path
    desc = esc(description or TAGLINE)
    nav = "".join(
        f'<a href="{href}"{" aria-current=page" if path.startswith(href) else ""}>{label}</a>' for label, href in NAV)
    listen = " · ".join(f'<a href="{u}">{k}</a>' for k, u in LINKS.items())
    more = "".join(f'<a href="{u}" data-goatcounter-click="player/{k.lower().replace(' ', '-')}" data-goatcounter-title="Player: {k}">{k}</a>' for k, u in MORE_PLAYERS.items())
    buttons = "".join(f'<a class="pill" href="{u}" data-goatcounter-click="player/{k.lower().replace(' ', '-')}" data-goatcounter-title="Player: {k}">{ICONS[k]}<span>{k}</span></a>' for k, u in LINKS.items())
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:site_name" content="{SHOW}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<link rel="stylesheet" href="/style.css?v={VERSION}">
<meta property="og:image" content="{SITE}/logo-512.jpg">
<meta name="twitter:card" content="summary">
<link rel="icon" href="/favicon-64.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="{SHOW} (podcast feed)" href="{RSS}">
{extra_head}
<script data-goatcounter="{GC}" async src="{GC_JS}"></script>
</head>
<body>
<header class="site">
  <a class="brand" href="/"><img src="/logo-160.jpg" alt="" width="40" height="40"><span>{SHOW}</span></a>
  <nav>{nav}</nav>
</header>
<div class="listenbar">
  <span class="label">Listen on</span>
  {buttons}
  <details class="more">
    <summary class="pill">More players</summary>
    <div class="more-list">
      {more}
      <p class="rss">Any other app: add the show by its RSS feed.<br><code>{RSS}</code><br><button type="button" class="pill" data-copy-rss="{RSS}">Copy RSS link</button></p>
    </div>
  </details>
  <button type="button" class="pill share" data-share>Send to my phone</button>
  <div id="share-panel" class="share-panel" hidden>
    <p><strong>Scan with your phone's camera</strong> to open this page there.</p>
    <div class="qr"></div>
    <p class="share-url"></p>
    <p><button type="button" class="pill" data-copy>Copy link</button> <button type="button" class="pill ghost" data-close>Close</button></p>
  </div>
</div>
<main>
{body}
</main>
<footer class="site">
  <p>Listen on {listen}</p>
  <p>Hosted by Eric Young. Guests review their episode before it is published. <a href="/about/">About the show</a></p>
</footer>
<script src="/vendor/qrcode.js" defer></script>
<script src="/site.js?v={VERSION}" defer></script>
</body>
</html>
"""
    dest = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
    if path.endswith(".html"):
        dest = OUT / path.strip("/")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(doc, encoding="utf-8")
    return canonical


def facade(e, big=False):
    t = esc(clean_title(e["title"]))
    q = "maxresdefault" if big else "hqdefault"
    return (f'<button type="button" class="yt-facade" data-yt="{e["yt"]}" aria-label="Play #{e["num"]} {t}">'
            f'<img src="https://i.ytimg.com/vi/{e["yt"]}/{q}.jpg" alt="" loading="lazy" '
            f'onerror="this.onerror=null;this.src=\'https://i.ytimg.com/vi/{e["yt"]}/hqdefault.jpg\'">'
            '<span class="play" aria-hidden="true"></span></button>')


def video_card(e):
    return (f'<li class="vcard"><div class="video">{facade(e)}</div>'
            f'<a class="card-link" href="/episodes/{e["num"]}/"><span class="num">#{e["num"]}</span> {esc(clean_title(e["title"]))}</a>'
            f'<span class="meta">{nice_date(e["date"])}{" · " + duration(e["secs"]) if e["secs"] else ""}</span></li>')


def card(e):
    tags = "".join(f'<a class="tag" href="/topics/{t}/">{esc(TOPIC[t]["short"])}</a>' for t in e["topics"] if t in TOPIC)
    return (f'<li class="card"><a class="card-link" href="/episodes/{e["num"]}/">'
            f'<span class="num">#{e["num"]}</span> {esc(clean_title(e["title"]))}</a>'
            f'<span class="meta">{nice_date(e["date"])}{" · " + duration(e["secs"]) if e["secs"] else ""}</span>'
            f'<span class="tags">{tags}</span></li>')


# ---------- pages ----------

def build_episode(e, urls):
    notes_file = DATA / "notes" / f"{e['yt']}.txt"
    summary, chapters, extra = parse_notes(notes_file.read_text(encoding="utf-8")) if notes_file.exists() else ([], [], [])
    t = clean_title(e["title"])
    first = " ".join(summary[0]) if summary else ""
    desc = (first[:157] + "…") if len(first) > 160 else first
    yt = f"https://www.youtube.com/watch?v={e['yt']}"
    body = [f'<p class="kicker">Episode {e["num"]} · {nice_date(e["date"])}{" · " + duration(e["secs"]) if e["secs"] else ""}</p>',
            f"<h1>{esc(t)}</h1>",
            '<div class="tags">' + "".join(
                f'<a class="tag" href="/topics/{s}/">{esc(TOPIC[s]["title"])}</a>' for s in e["topics"] if s in TOPIC) + "</div>",
            f'<div class="video">{facade(e, big=True)}</div>',
            f'<p class="listen">Watch on <a href="{yt}">YouTube</a> · Listen on <a href="{LINKS["Spotify"]}">Spotify</a> · '
            f'<a href="{LINKS["Apple Podcasts"]}">Apple Podcasts</a></p>']
    if summary:
        body.append('<section class="notes">' + "".join(f"<p>{linkify(' '.join(b))}</p>" for b in summary) + "</section>")
    if chapters:
        body.append("<h2>Chapters</h2><ol class=chapters>" + "".join(
            f'<li><a href="{yt}&t={s}s"><span class="ts">{esc(ts)}</span> {esc(label)}</a></li>' for s, ts, label in chapters) + "</ol>")
    if extra:
        body.append('<h2>Links and resources</h2><section class="extra">' + "".join(
            "<p>" + "<br>".join(linkify(l) for l in b) + "</p>" for b in extra) + "</section>")
    # neighbours
    nums = sorted(BY_NUM)
    i = nums.index(e["num"])
    nav = []
    if i > 0:
        nav.append(f'<a href="/episodes/{nums[i - 1]}/">← #{nums[i - 1]}</a>')
    nav.append('<a href="/episodes/">All episodes</a>')
    if i < len(nums) - 1:
        nav.append(f'<a href="/episodes/{nums[i + 1]}/">#{nums[i + 1]} →</a>')
    body.append(SUBSCRIBE)
    body.append('<p class="pager">' + " · ".join(nav) + "</p>")
    ld = {
        "@context": "https://schema.org", "@type": "PodcastEpisode", "episodeNumber": e["num"], "name": t,
        "datePublished": e["date"], "url": f"{SITE}/episodes/{e['num']}/", "description": first[:500],
        "partOfSeries": {"@type": "PodcastSeries", "name": SHOW, "url": SITE},
        "associatedMedia": {"@type": "MediaObject", "contentUrl": yt},
    }
    if e["secs"]:
        ld["timeRequired"] = f"PT{e['secs'] // 60}M"
    head = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    urls.append(page(f"/episodes/{e['num']}/", f"#{e['num']} {t}", "\n".join(body), desc, head))


def build_lists(urls):
    eps = sorted(EPISODES, key=lambda e: -e["num"])
    body = ["<h1>All episodes</h1>", f'<p class="lede">{len(eps)} conversations, newest first. '
            'Browse by <a href="/topics/">topic</a> if you are looking for one strand of the debate.</p>',
            '<ul class="cards">' + "".join(card(e) for e in eps) + "</ul>"]
    urls.append(page("/episodes/", "All episodes", "\n".join(body), f"All {len(eps)} episodes of {SHOW}."))

    tbody = ["<h1>Topics</h1>", '<p class="lede">The debate has several strands. Each topic collects the conversations on one of them.</p>',
             '<ul class="topics">']
    for t in TOPICS:
        n = sum(1 for e in eps if t["slug"] in e["topics"])
        tbody.append(f'<li><a href="/topics/{t["slug"]}/"><strong>{esc(t["title"])}</strong></a>'
                     f'<span class="q">{esc(t["question"])}</span><span class="meta">{n} episodes</span></li>')
        tb = [f"<h1>{esc(t['title'])}</h1>", f'<p class="lede"><em>{esc(t["question"])}</em> {esc(t["blurb"])}</p>',
              f'<p class="listen"><a href="https://www.youtube.com/playlist?list={t["playlist"]}">Play this topic as a YouTube playlist</a></p>',
              '<ul class="cards">' + "".join(card(e) for e in eps if t["slug"] in e["topics"]) + "</ul>"]
        urls.append(page(f"/topics/{t['slug']}/", t["title"], "\n".join(tb), f"{t['question']} {t['blurb']}"))
    tbody.append("</ul>")
    urls.append(page("/topics/", "Topics", "\n".join(tbody), "Episodes of The Elements of Deep Sea Mining by topic."))


def build_home(urls):
    eps = sorted(EPISODES, key=lambda e: -e["num"])
    latest = eps[0]
    body = [f'<section class="hero"><img class="hero-logo" src="/logo-512.jpg" alt="{SHOW} logo" width="180" height="180"><div><h1>{SHOW}</h1><p class="lede">{TAGLINE} Miners, marine scientists, regulators, lawyers, '
            'Pacific communities, campaigners and journalists, each given the time to explain what they know, what they are unsure of, '
            'and which trade-offs they think matter most.</p>'
            '<p class="cta"><a class="button" href="/start-here/">New here? Start here</a> '
            f'<a class="button ghost" href="/episodes/{latest["num"]}/">Latest: #{latest["num"]}</a></p></div></section>',
            f'<h2>Latest: #{latest["num"]} {esc(clean_title(latest["title"]))}</h2>',
            f'<div class="video">{facade(latest, big=True)}</div>',
            f'<p><a href="/episodes/{latest["num"]}/">Show notes and chapters →</a></p>',
            SUBSCRIBE,
            "<h2>Browse by topic</h2>", '<ul class="topics">']
    for t in TOPICS:
        body.append(f'<li><a href="/topics/{t["slug"]}/"><strong>{esc(t["title"])}</strong></a><span class="q">{esc(t["question"])}</span></li>')
    body.append("</ul>")
    body.append("<h2>All episodes</h2>")
    body.append('<ul class="vgrid">' + "".join(video_card(e) for e in eps[1:]) + "</ul>")
    ld = {"@context": "https://schema.org", "@type": "PodcastSeries", "name": SHOW, "url": SITE, "description": TAGLINE,
          "author": {"@type": "Person", "name": "Eric Young"}, "sameAs": list(LINKS.values()), "image": SITE + "/logo-512.jpg"}
    urls.append(page("/", SHOW, "\n".join(body), TAGLINE,
                     f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'))


def build_content(urls):
    for f in sorted((ROOT / "content").glob("*.md")):
        text = f.read_text(encoding="utf-8")
        meta, _, body = text.partition("\n---\n")
        fields = dict(l.split(":", 1) for l in meta.strip().splitlines() if ":" in l)
        title = fields.get("title", f.stem).strip()
        desc = fields.get("description", "").strip()
        urls.append(page(f"/{f.stem}/", title, f'<div class="prose page-{f.stem}">' + md(body) + "</div>", desc))


def build_redirects():
    for src, dest in REDIRECTS.items():
        target = dest if dest.startswith("http") else SITE + dest
        d = OUT / src.strip("/") / "index.html"
        d.parent.mkdir(parents=True, exist_ok=True)
        d.write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Redirecting…</title>'
                     f'<link rel="canonical" href="{target}"><meta name="robots" content="noindex">'
                     f'<meta http-equiv="refresh" content="2; url={dest}">'
                     f'<script>window.goatcounter={{no_onload:true}};function go(){{location.replace("{dest}")}}setTimeout(go,1500)</script>'
                     f'<script data-goatcounter="{GC}" async src="{GC_JS}" '
                     f'onload="try{{goatcounter.count({{path:location.pathname,title:\'Short link {esc(src)}\'}})}}catch(e){{}}setTimeout(go,250)" onerror="go()"></script>'
                     f'</head>'
                     f'<body><p><a href="{dest}">Continue to {esc(dest)}</a></p></body></html>', encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    urls = []
    build_home(urls)
    build_lists(urls)
    for e in EPISODES:
        build_episode(e, urls)
    build_content(urls)
    build_redirects()
    page("/404.html", "Page not found", '<h1>Page not found</h1><p>Try <a href="/episodes/">all episodes</a> or '
         '<a href="/start-here/">start here</a>.</p>')
    today = date.today().isoformat()
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
                                     + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print(f"built {len(urls)} pages, {len(REDIRECTS)} redirects")


if __name__ == "__main__":
    main()
