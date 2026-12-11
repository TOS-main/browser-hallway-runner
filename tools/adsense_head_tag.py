#!/usr/bin/env python3
"""Puts AdSense's exact code snippet in the <head> of every page of hallwaydash.org.

Run it after adding a page or rebuilding the game (tools/play_page_content.py runs it for play/index.html):
    python3 tools/adsense_head_tag.py
It is safe to run again: the tag sits between ADSENSE-TAG markers and is replaced each time.

Why: AdSense's "Copy and paste the AdSense code in between the <head></head> tags" check reads the raw HTML of the
pages and looks for the adsbygoogle.js <script> with our client id. The google-adsense-account <meta> tag alone does
not satisfy that check, and the game only added the script after the age check, so Google never saw it.

Round 38: ads show BEFORE the age check, and are safe for kids. The AdSense script on every page is marked child-directed
(data-tag-for-child-directed-treatment="1", COPPA) and asks for non-personalized ads only (requestNonPersonalizedAds = 1),
so a visitor whose age we don't know is treated like a child: no personalized ads, no remarketing, no third-party ad
vendors. Guide pages are NOT paused any more, so Auto ads (turned on in AdSense) can show there and AdSense's crawler sees
a working ad tag.

play/index.html (the game) is different:
- Ad requests start paused there, and the game wakes them only for an ad the player picks or a between-runs break, so
  Auto ads never pop over a run.
- The child-directed mark is fixed for the whole page view (Google reads it when the script runs). If the saved game says
  the player is 13-15 or 16+, a one-line script right after the tag switches the mark before the script runs
  (13-15 -> under-age-of-consent, 16+ -> none). Under 13 or no age yet -> it stays child-directed. If that switch ever
  runs too late, the page just stays child-directed, the safe side. The game (AdNet.tagFits) also refuses to ask for an
  ad when the tag is less strict than the player's age group needs.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLIENT = 'ca-pub-9841041313313334'
SKIP = {'adframe.html'}  # the ad frame loads its own ad code and is not a page people visit
# Google's publisher policies don't allow ads on "dead end" screens such as error pages, so the 404 page gets no ad code
# (the verification meta tag can stay). Its tag is taken out each run, so it can't come back.
NO_ADS = {'404.html'}

KID = ' data-tag-for-child-directed-treatment="1"'
SAVE_KEY = 'hallwayRush.save.v1'

def tag(extra='', play=False):
    first = ('(window.adsbygoogle = window.adsbygoogle || []).pauseAdRequests = 1; window.adsbygoogle.requestNonPersonalizedAds = 1;'
             if play else '(window.adsbygoogle = window.adsbygoogle || []).requestNonPersonalizedAds = 1;')
    note = ('Child-directed + non-personalized; on the game page requests stay paused until the player picks an ad.'
            if play else 'Child-directed + non-personalized ads (COPPA-safe for visitors whose age we don\'t know).')
    out = ('<!-- ADSENSE-TAG:START (added by tools/adsense_head_tag.py; edit it there). ' + note + ' -->\n'
           '<script>' + first + '</script>\n'
           '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + CLIENT + '"\n'
           '     crossorigin="anonymous"' + KID + extra + '></script>\n')
    if play:  # the saved age group decides the mark for this page view (13+ only loosens it; anything odd keeps it child-directed)
        out += ('<script>(function () { var t = document.currentScript && document.currentScript.previousElementSibling, a = null;\n'
                "  try { a = (JSON.parse(localStorage.getItem('" + SAVE_KEY + "') || 'null') || {}).age; } catch (e) {}\n"
                "  if (!t || !/adsbygoogle\\.js/.test(t.src) || (a !== 'teen' && a !== 'adult')) return;\n"
                "  t.removeAttribute('data-tag-for-child-directed-treatment'); if (a === 'teen') t.setAttribute('data-tag-for-under-age-of-consent', '1');\n"
                '})();</script>\n')
    return out + '<!-- ADSENSE-TAG:END -->\n'

META = '<meta name="google-adsense-account" content="' + CLIENT + '">'

def add(path, extra='', play=False):
    s = path.read_text(encoding='utf-8')
    s = re.sub(r'<!-- ADSENSE-TAG:START.*?<!-- ADSENSE-TAG:END -->\n?', '', s, flags=re.S)
    head_end = s.find('</head>')
    if head_end < 0: raise SystemExit(f'{path.name}: no </head>')
    i = s.find(META)
    if 0 <= i < head_end:
        j = s.index('>', i) + 1
        if s[j:j + 1] == '\n': j += 1
        s = s[:j] + tag(extra, play) + s[j:]
    else:  # no verification meta tag: put both right after <head>
        k = s.index('>', s.index('<head')) + 1
        s = s[:k] + '\n' + META + '\n' + tag(extra, play) + s[k:]
    path.write_text(s, encoding='utf-8')

def main():
    for n in NO_ADS:
        p = ROOT / n
        if p.exists(): p.write_text(re.sub(r'<!-- ADSENSE-TAG:START.*?<!-- ADSENSE-TAG:END -->\n?', '', p.read_text(encoding='utf-8'), flags=re.S), encoding='utf-8')
    pages = sorted(p for p in ROOT.glob('*.html') if p.name not in SKIP | NO_ADS)
    for p in pages: add(p)
    play = ROOT / 'play' / 'index.html'
    # the game reuses this tag for H5 Games Ads, so it carries the game's between-run ad spacing (WEB_ADS.frequencyHint)
    if play.exists(): add(play, ' data-ad-frequency-hint="30s"', play=True); pages.append(play)
    print('AdSense tag in <head> of', len(pages), 'pages')

if __name__ == '__main__':
    main()
