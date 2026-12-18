#!/usr/bin/env python3
"""Refresh data/ from YouTube: new episodes, topic playlists and show notes.

Runs nightly in GitHub Actions before the build. It only adds or fills in
data; it never deletes an episode or a topic, so a failed fetch is harmless.

Sources (no API key needed):
  - the channel's RSS feed (latest 15 uploads)
  - each topic playlist's RSS feed (latest 15 items)
  - an episode's watch page, only if no feed carried its description
An episode is any upload whose title starts with "#<number>". Shorts and
other uploads are ignored.
"""
import json
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
NOTES = DATA / "notes"
CHANNEL_ID = "UC4s2gaWu2u8ZG8bjDPNXb3w"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "media": "http://search.yahoo.com/mrss/"}
UA = {"User-Agent": "Mozilla/5.0 (elementspod.com site builder)", "Accept-Language": "en"}


def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            print(f"  fetch failed ({i + 1}/{tries}) {url}: {e}", file=sys.stderr)
            time.sleep(3 * (i + 1))
    return None


def feed_entries(url):
    text = get(url)
    if not text:
        return []
    out = []
    for e in ET.fromstring(text).findall("a:entry", NS):
        out.append({
            "yt": e.findtext("yt:videoId", namespaces=NS),
            "title": e.findtext("a:title", namespaces=NS) or "",
            "date": (e.findtext("a:published", namespaces=NS) or "")[:10],
            "desc": e.findtext("media:group/media:description", namespaces=NS) or "",
        })
    return out


def watch_page(yt):
    """Return (description, seconds) from a watch page, or (None, None)."""
    html = get(f"https://www.youtube.com/watch?v={yt}&hl=en")
    if not html:
        return None, None
    m = re.search(r'"shortDescription":"((?:[^"\\]|\\.)*)"', html)
    s = re.search(r'"lengthSeconds":"(\d+)"', html)
    desc = json.loads('"' + m.group(1) + '"') if m else None
    return desc, (int(s.group(1)) if s else None)


def main():
    eps = json.loads((DATA / "episodes.json").read_text(encoding="utf-8"))
    topics = json.loads((DATA / "topics.json").read_text(encoding="utf-8"))
    by_yt = {e["yt"]: e for e in eps}
    by_num = {e["num"]: e for e in eps}
    changed = False

    channel = feed_entries(f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}")
    feed_desc = {c["yt"]: c["desc"] for c in channel}
    for c in channel:
        m = re.match(r"\s*#(\d+)", c["title"])
        if c["yt"] in by_yt and c["title"] and by_yt[c["yt"]]["title"] != c["title"]:
            print(f"  title updated: {by_yt[c['yt']]['title']} -> {c['title']}")
            by_yt[c["yt"]]["title"] = c["title"]
            changed = True
        if not m or c["yt"] in by_yt:
            continue
        num = int(m.group(1))
        if num in by_num:  # re-upload of an existing number: keep the first, log it
            print(f"  skipped {c['yt']}: episode #{num} already exists as {by_num[num]['yt']}")
            continue
        ep = {"num": num, "yt": c["yt"], "title": c["title"], "date": c["date"], "secs": 0, "topics": []}
        eps.append(ep)
        by_yt[ep["yt"]] = ep
        by_num[num] = ep
        changed = True
        print(f"  new episode #{num}: {c['title']}")

    for t in topics:
        for item in feed_entries(f"https://www.youtube.com/feeds/videos.xml?playlist_id={t['playlist']}"):
            if item["desc"]:
                feed_desc.setdefault(item["yt"], item["desc"])
            ep = by_yt.get(item["yt"])
            if ep and t["slug"] not in ep["topics"]:
                ep["topics"].append(t["slug"])
                changed = True
                print(f"  #{ep['num']} added to topic {t['slug']}")

    NOTES.mkdir(exist_ok=True)
    for ep in eps:
        note = NOTES / f"{ep['yt']}.txt"
        if note.exists() and ep.get("secs"):
            continue
        desc = feed_desc.get(ep["yt"])
        secs = None
        if not desc or not ep.get("secs"):
            page_desc, secs = watch_page(ep["yt"])
            desc = desc or page_desc
        if desc and not note.exists():
            note.write_text(desc, encoding="utf-8")
            changed = True
            print(f"  notes saved for #{ep['num']}")
        if secs and not ep.get("secs"):
            ep["secs"] = secs
            changed = True
        time.sleep(1)

    eps.sort(key=lambda e: -e["num"])
    if changed:
        (DATA / "episodes.json").write_text(json.dumps(eps, ensure_ascii=False, indent=1), encoding="utf-8")
    print("data changed" if changed else "no data changes")


if __name__ == "__main__":
    main()
