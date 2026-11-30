#!/usr/bin/env python3
"""Puts AdSense's exact code snippet in the <head> of every page of hallwaydash.org.

Run it after adding a page or rebuilding the game (tools/play_page_content.py runs it for play/index.html):
    python3 tools/adsense_head_tag.py
It is safe to run again: the tag sits between ADSENSE-TAG markers and is replaced each time.

Why: AdSense's "Copy and paste the AdSense code in between the <head></head> tags" check reads the raw HTML of the
pages and looks for the adsbygoogle.js <script> with our client id. The google-adsense-account <meta> tag alone does
not satisfy that check, and the game only added the script after the age check, so Google never saw it.

The snippet is preceded by a one-line script that PAUSES ad requests and makes them non-personalized. While paused,
the AdSense script sends no ad request at all, so guide pages still show no ads and players under 13 still get no ad
requests. The game un-pauses it only when a player 13+ picks "watch an ad" (AdNet.wake in play/index.html).
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLIENT = 'ca-pub-9841041313313334'
SKIP = {'adframe.html'}  # the ad frame loads its own ad code and is not a page people visit

def tag(extra=''):
    return ('<!-- ADSENSE-TAG:START (added by tools/adsense_head_tag.py; edit it there). Ad requests start paused, so this page sends none. -->\n'
            '<script>(window.adsbygoogle = window.adsbygoogle || []).pauseAdRequests = 1; window.adsbygoogle.requestNonPersonalizedAds = 1;</script>\n'
            '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + CLIENT + '"\n'
            '     crossorigin="anonymous"' + extra + '></script>\n'
            '<!-- ADSENSE-TAG:END -->\n')

META = '<meta name="google-adsense-account" content="' + CLIENT + '">'

def add(path, extra=''):
    s = path.read_text(encoding='utf-8')
    s = re.sub(r'<!-- ADSENSE-TAG:START.*?<!-- ADSENSE-TAG:END -->\n?', '', s, flags=re.S)
    head_end = s.find('</head>')
    if head_end < 0: raise SystemExit(f'{path.name}: no </head>')
    i = s.find(META)
    if 0 <= i < head_end:
        j = s.index('>', i) + 1
        if s[j:j + 1] == '\n': j += 1
        s = s[:j] + tag(extra) + s[j:]
    else:  # no verification meta tag: put both right after <head>
        k = s.index('>', s.index('<head')) + 1
        s = s[:k] + '\n' + META + '\n' + tag(extra) + s[k:]
    path.write_text(s, encoding='utf-8')

def main():
    pages = sorted(p for p in ROOT.glob('*.html') if p.name not in SKIP)
    for p in pages: add(p)
    play = ROOT / 'play' / 'index.html'
    # the game reuses this tag for H5 Games Ads, so it carries the game's between-run ad spacing (WEB_ADS.frequencyHint)
    if play.exists(): add(play, ' data-ad-frequency-hint="30s"'); pages.append(play)
    print('AdSense tag in <head> of', len(pages), 'pages')

if __name__ == '__main__':
    main()
