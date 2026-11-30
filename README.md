# Hallway Dash: browser version 🎒🏃

**Website:** https://hallwaydash.org/ · **Play:** https://hallwaydash.org/play/

A 3D school-hallway endless runner. Dodge crowds, teachers and bosses on the way to class. It runs in any modern browser on phone or computer. Swipe on a phone, or use the arrow keys / WASD on a computer (Q push, E heel wheels, X combo finisher, P pause, R restart, M menu, L leaderboard, O modes, U duel a friend, 1-4 difficulty, N music, V sound effects).

- `play/index.html` is the game code. The big files live in `game-data/` at the root: `assets-<hash>.js` (runners, pets, animations, voice lines) and `music/*.mp3` (each track loads only when it plays). The game asks for them relative to `/play/`, and `_redirects` serves `/play/game-data/*` from `/game-data/*`. Their names change whenever their contents change, so browsers can keep them cached for a year (see `_headers`). Rebuild it from the source repo with `python3 tools/web_build_split.py <dir>` and copy the result to `play/index.html`, keeping its `/play/` title, description and canonical tags.
- `index.html` and the other `.html` pages at the root are the website: home page, guides (how to play, obstacles, power-ups, campaign, modes, tips, settings & performance, how it's made), updates, FAQ, parents & teachers, about, contact, privacy and terms. They share `site.css`, the pictures in `img/`, and the same header and footer.
- `privacy.html` is the privacy policy (also used by the Google Play listing).
- `sitemap.xml`, `robots.txt` and `404.html` are for search engines; `_redirects` keeps old links working.

**When you publish a new game build, copy it to `play/index.html`, not the root `index.html`.** The root is the home page, which AdSense and search engines review. Add a short entry to `updates.html` for bigger releases.

## How the website goes live
hallwaydash.org is hosted on **Cloudflare Pages**, connected to this repository. Every merge or push to `main` is published automatically within a minute or two, with no build step and no GitHub Actions minutes. (`.github/workflows/pages.yml` only refreshes the old backup copy at tos-main.github.io/browser-hallway-runner/, whose pages point search engines at hallwaydash.org with canonical tags.)

## Where the source lives
The game is built from the source in the main project repository (`src/` + `python3 build.py`). This repo only holds the finished build. To update it, copy the new game `index.html` to `play/index.html` (and `privacy.html` if it changed) and push.

## Credits
All 3D art, animations and voice lines are CC0 (public domain). The fonts are SIL Open Font License. See `CREDITS.md`.
