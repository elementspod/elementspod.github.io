# elementspod.com

The website for *The Elements of Deep Sea Mining*. It builds itself every night from the YouTube channel, so a new episode appears on the site the morning after it is published on YouTube.

## How it updates

- **New episodes:** any YouTube upload whose title starts with `#<number>` becomes a page at `/episodes/<number>/`, with the video, the show notes and clickable chapters taken from the YouTube description.
- **Topics:** follow the six YouTube topic playlists. Add an episode to a playlist and it appears under that topic the next night.
- **Short links:** `data/redirects.json`, e.g. `elementspod.com/ejn` → episode 54.
- **Hand-written pages:** `content/start-here.md` and `content/about.md`.

To rebuild immediately: Actions tab → "Build and publish site" → Run workflow.

## Files

- `data/episodes.json`: episode list (number, YouTube id, title, date, length, topics)
- `data/topics.json`: the six topics and their YouTube playlist ids
- `data/notes/`: cached show notes, one file per YouTube video
- `scripts/update.py`: refreshes `data/` from YouTube
- `scripts/build.py`: writes the site to `_site/`
- `static/`: stylesheet and icon
