#!/usr/bin/env python3
"""Adds the crawlable "About Hallway Dash" panel and structured data to play/index.html.

Run it after every game rebuild (tools/web_build_split.py output moved to play/index.html):
    python3 tools/play_page_content.py
It is safe to run again: everything it adds sits between SITE-CONTENT markers and is replaced each time.

Why: Google AdSense / H5 Games Ads review the game page too. The canvas alone is "low value content" to a crawler, so the
page carries real HTML text (overview, controls, tips, links to the guides) in a panel players open with the
"About & help" button on the home screen. The game itself is untouched and still starts immediately.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / 'play' / 'index.html'

LD = {
    '@context': 'https://schema.org', '@type': 'VideoGame', 'name': 'Hallway Dash', 'url': 'https://hallwaydash.org/play/',
    'description': 'A free 3D endless runner set in school hallways: dodge crowds, teachers and bosses on the way to class, in any modern browser.',
    'genre': ['Endless runner', 'Arcade'], 'gamePlatform': ['Web browser', 'Android'], 'applicationCategory': 'Game',
    'operatingSystem': 'Any (web browser)', 'playMode': 'SinglePlayer', 'inLanguage': 'en',
    'image': 'https://hallwaydash.org/img/og-image.jpg', 'isAccessibleForFree': True,
    'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
    'publisher': {'@type': 'Organization', 'name': 'Hallway Dash', 'url': 'https://hallwaydash.org/'},
}

HEAD = '<!-- SITE-CONTENT:HEAD:START -->\n<script type="application/ld+json">' + json.dumps(LD, ensure_ascii=False) + '</script>\n<!-- SITE-CONTENT:HEAD:END -->\n'

BODY = '''<!-- SITE-CONTENT:START (added by tools/play_page_content.py; edit it there) -->
<style>
#siteInfoBtn{display:none;position:fixed;left:max(10px,env(safe-area-inset-left));bottom:calc(max(10px,env(safe-area-inset-bottom)) + 100px);z-index:12;background:rgba(27,31,59,.82);color:#fff;border:2px solid rgba(255,255,255,.55);border-radius:999px;padding:6px 12px;font:700 13px system-ui,sans-serif;text-decoration:none}
body:has(#sMenu.show) #siteInfoBtn{display:block}
#bGetApp{display:none!important} /* no "coming soon" placeholder on the website */
.siteInfo{display:none;position:fixed;inset:0;z-index:200;background:rgba(8,12,34,.7);align-items:center;justify-content:center;padding:14px}
.siteInfo:target{display:flex}
.siteInfo .siBox{position:relative;background:#fffdf6;color:#1b1f3b;border:4px solid #1b1f3b;border-radius:20px;width:min(640px,100%);max-height:92vh;overflow-y:auto;padding:20px 20px 14px;font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif;touch-action:pan-y;user-select:text;-webkit-user-select:text;overscroll-behavior:contain}
.siteInfo h1{font-size:24px;line-height:1.2;margin:0 34px 10px 0}.siteInfo h2{font-size:18px;margin:16px 0 6px}
.siteInfo p,.siteInfo ul,.siteInfo ol{margin:0 0 8px}.siteInfo ul,.siteInfo ol{padding-left:22px}.siteInfo li{margin:3px 0}
.siteInfo a{color:#0b6e99}.siteInfo kbd{background:#eef;border:1px solid #99a;border-radius:4px;padding:0 4px;font-size:13px}
.siteInfo .siX{position:absolute;right:12px;top:10px;font:900 22px system-ui;text-decoration:none;color:#1b1f3b}
.siteInfo .siPlay{display:inline-block;background:#ffd60a;color:#1b1f3b;border:3px solid #1b1f3b;border-radius:12px;padding:8px 16px;font-weight:900;text-decoration:none;margin:6px 0 4px}
.siteInfo nav{display:flex;flex-wrap:wrap;gap:6px 14px;margin:6px 0 10px}.siteInfo footer{border-top:1px solid #ccd;margin-top:12px;padding-top:8px;font-size:13px;display:flex;flex-wrap:wrap;gap:4px 12px}
</style>
<a id="siteInfoBtn" href="#about-hallway-dash" title="About Hallway Dash, controls and help">ⓘ About</a>
<section class="siteInfo" id="about-hallway-dash" aria-labelledby="siTitle">
<div class="siBox">
<a class="siX" href="#" aria-label="Close and keep playing">✕</a>
<h1 id="siTitle">Hallway Dash: a free 3D school hallway runner</h1>
<p><b>Hallway Dash</b> is a free endless runner set in school hallways, made by an independent student developer. The bell is about to ring and the halls are packed: switch lanes around chatting crowds, jump over trash cans and dropped backpacks, slide under spirit banners, and stay ahead of the hall monitor all the way to class. It runs right here in your browser on phones, tablets, Chromebooks and computers, with no download or account.</p>
<p>Between runs, spend your coins on runners, outfits, Heel Wheels, backpacks and sidekick pets, play a 150-stage campaign with a boss chase every tenth stage, race your friends with duel codes, and build your own hallways in the Level Maker.</p>
<a class="siPlay" href="#">▶ Back to the game</a>
<h2>Controls</h2>
<ul>
<li><b>Phone or tablet:</b> swipe left or right to switch lanes, swipe up to jump, swipe down to slide. Double-tap to ride Heel Wheels.</li>
<li><b>Computer:</b> <kbd>←</kbd> <kbd>→</kbd> or <kbd>A</kbd> <kbd>D</kbd> to switch lanes, <kbd>↑</kbd> or <kbd>Space</kbd> to jump, <kbd>↓</kbd> to slide, <kbd>X</kbd> for the combo finisher.</li>
<li><b>Low things</b> (trash cans, wet-floor signs, backpacks) get jumped. <b>High things</b> (banners, posters) get slid under. <b>People, carts and classes in line</b> block the whole lane, so go around them.</li>
</ul>
<h2>Power-ups</h2>
<ul>
<li>🎫 <b>Hall Pass:</b> a few seconds of invincibility. Smash through anything.</li>
<li>✈️ <b>Paper Plane:</b> fly over the hallway and collect the coins below.</li>
<li>🧃 <b>Juice Box:</b> a speed burst with a coin magnet.</li>
<li>👟 <b>Super Sneakers:</b> jumps high enough to clear people.</li>
</ul>
<h2>Quick tips</h2>
<ol>
<li>Look halfway down the hallway, not at your runner.</li>
<li>Stay in the middle lane when you can: it leaves two ways out.</li>
<li>Coin lines always mark a lane a runner can take.</li>
<li>Bump something from the side and it chases you for ten seconds. Play safe until it gives up.</li>
<li>Finish your three Missions to raise your score multiplier for every run after.</li>
</ol>
<h2>Learn more</h2>
<nav aria-label="Guides">
<a href="/how-to-play">How to play</a><a href="/guides">Guides</a><a href="/obstacles">Obstacle guide</a><a href="/power-ups">Power-ups &amp; runners</a><a href="/campaign">Campaign &amp; bosses</a><a href="/game-modes">Game modes</a><a href="/tips">25 tips</a><a href="/updates">Updates</a><a href="/faq">FAQ</a><a href="/parents">Parents &amp; teachers</a>
</nav>
<footer><a href="/">hallwaydash.org</a><a href="/about">About</a><a href="/contact">Contact</a><a href="/privacy">Privacy policy</a><a href="/terms">Terms of service</a><span>© 2026 Hallway Dash</span></footer>
</div>
</section>
<!-- SITE-CONTENT:END -->
'''

def main():
    s = PAGE.read_text(encoding='utf-8')
    s = re.sub(r'<!-- SITE-CONTENT:HEAD:START -->.*?<!-- SITE-CONTENT:HEAD:END -->\n?', '', s, flags=re.S)
    s = re.sub(r'<!-- SITE-CONTENT:START.*?<!-- SITE-CONTENT:END -->\n?', '', s, flags=re.S)
    if '</head>' not in s or '</body>' not in s: sys.exit('play/index.html has no </head> or </body>')
    s = s.replace('</head>', HEAD + '</head>', 1)
    i = s.rindex('</body>'); s = s[:i] + BODY + s[i:]
    PAGE.write_text(s, encoding='utf-8')
    print('added the About panel and structured data to', PAGE.relative_to(ROOT))
    import adsense_head_tag; adsense_head_tag.main()  # AdSense's exact <head> snippet on every page, play/ included

if __name__ == '__main__':
    main()
