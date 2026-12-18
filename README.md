# The Elements of Deep Sea Mining: website

The website for *The Elements of Deep Sea Mining* podcast. It has a page for every episode (the video, the show notes and clickable chapters), a page for each of the six topics, a Start here page and an About page.

The site builds itself every night from the YouTube channel. Nobody has to update it by hand: publish an episode on YouTube, add it to a topic playlist, and it appears on the site the next morning.

•Live site: https://elementspod.github.io

•All episodes: https://elementspod.github.io/episodes/

•Topics: https://elementspod.github.io/topics/

•Start here: https://elementspod.github.io/start-here/

•Short link for the EJN episode: https://elementspod.github.io/ejn

•Repository: https://github.com/elementspod/elementspod.github.io

**Status: preview.** elementspod.com still forwards to Substack. Once Eric approves the preview, elementspod.com will be switched to this site and the links above will change to elementspod.com.

## What to do for each new episode

1. **Title on YouTube starts with the episode number**, for example `#56 Seamount Crusts with Thomas Kuhn`. Uploads without a number at the start (Shorts, trailers) are left off the site on purpose.
2. **Chapters go in the YouTube description**, one per line, time first: `00:00 Intro`. The site turns them into clickable chapter links.
3. **Add the episode to one topic playlist** on YouTube on publish day. The site puts it under that topic.
4. **Wait until the next morning**, or update the site straight away: open the **Actions** tab above, click **Build and publish site** on the left, then **Run workflow**, then the green **Run workflow** button. It takes about two minutes.

That is all. You never need to open the files in this repository to add an episode.

## What is in this folder

You will only ever need to edit the files marked ✏️. Everything else is the machinery that builds the site; leave it alone.

| File or folder | What it is |
| --- | --- |
| `content/start-here.md` ✏️ | The text of the Start here page |
| `content/about.md` ✏️ | The text of the About page |
| `data/redirects.json` ✏️ | Short links, e.g. `ejn` → episode 54 |
| `data/topics.json` | The six topics and the YouTube playlist each one follows |
| `data/episodes.json` | The episode list. Filled in automatically from YouTube every night |
| `data/notes/` | Show notes copied from YouTube, one file per episode. Filled in automatically |
| `static/` | The colours, fonts and icon |
| `scripts/` | The two programs that fetch from YouTube and build the pages |
| `.github/workflows/` | The nightly schedule |
| `README.md` | This file |

## How to change the Start here or About page

1. Click `content`, then the file (`start-here.md` or `about.md`).
2. Click the **pencil icon** (Edit this file), top right.
3. Change the text. Lines starting with `#` or `##` are headings, lines starting with `-` are list items, and `{{ep:45}}` becomes a link to episode 45 with its title.
4. Click **Commit changes…**, then **Commit changes** again. The site updates itself in about two minutes.

## How to add a short link

Open `data/redirects.json`, click the pencil icon and add a line in the same style as the others, for example `"cookislands": "/episodes/49/",`. Commit, and `elementspod.github.io/cookislands` will lead to episode 49.

## If something looks wrong

- **A new episode is missing:** check its YouTube title starts with `#` and a number, and that it is public. Then run the workflow (step 4 above).
- **An episode is under the wrong topic:** move it to the right playlist on YouTube. The site adds new topics automatically but does not remove old ones; to remove one, ask Claude, or edit that episode's `topics` line in `data/episodes.json`.
- **The site did not update:** open the **Actions** tab. A red ✗ means a build failed; click it to see why, or send the link to Claude.
