#!/usr/bin/env python3
"""Build the GitHub Pages copy of the site into _site/ (run by .github/workflows/pages.yml).

hallwaydash.org (Cloudflare Pages) serves this repo at the domain root, so every page links to
root paths like /play/, /site.css and /faq. GitHub Pages serves the same files one folder down,
at https://tos-main.github.io/browser-hallway-runner/, where those root links point at the wrong
site (tos-main.github.io/play/ is a 404). This script copies the site and rewrites root links to
/browser-hallway-runner/..., and stands in for the Cloudflare-only _redirects rules.

Since Dec 2026 the copy is only a backup of the game, not a second website. AdSense marked hallwaydash.org "low value
content" while the same pages, with the same ad tag, were also live here: Google sees that as copied content. So here
every website page is a short forwarding page to the same page on hallwaydash.org (noindex), and the game at /play/ stays
playable (for school networks that block new domains) but with noindex and no Google ad code.

Usage: python3 tools/github_pages_build.py [out_dir] [base_path]
"""
import os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '_site'))
BASE = (sys.argv[2] if len(sys.argv) > 2 else '/browser-hallway-runner').rstrip('/')

COPY_FILES = ['site.css', 'favicon.png']
COPY_DIRS = ['img', 'play', 'game-data']

# root-relative URL in an HTML attribute, a CSS url(), or the JS redirects the pages use
ATTR = re.compile(r'''(\b(?:href|src|action|poster|data-src)=["'])/(?!/)''')
CSSURL = re.compile(r'''(url\(\s*["']?)/(?!/)''')
JSNAV = re.compile(r'''((?:location\.(?:replace|assign)\(|location\.href\s*=\s*|window\.open\()\s*["'])/(?!/)''')


def rewrite(text):
    text = ATTR.sub(lambda m: m.group(1) + BASE + '/', text)
    text = CSSURL.sub(lambda m: m.group(1) + BASE + '/', text)
    text = JSNAV.sub(lambda m: m.group(1) + BASE + '/', text)
    return text


def rewrite_file(path):
    with open(path, encoding='utf-8') as f:
        s = f.read()
    t = rewrite(s)
    if t != s:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(t)


MAIN = 'https://hallwaydash.org'
ADTAG = re.compile(r'<!-- ADSENSE-TAG:START.*?<!-- ADSENSE-TAG:END -->\n?', re.S)
TITLE = re.compile(r'<title>(.*?)</title>', re.S)


def forward_page(name):
    """A tiny page that sends visitors (and search engines) to the same page on hallwaydash.org."""
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        src = f.read()
    m = TITLE.search(src)
    title = m.group(1).strip() if m else 'Hallway Dash'
    slug = '' if name == 'index.html' else name[:-5]
    url = MAIN + '/' + slug
    return ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">\n'
            '<title>' + title + '</title>\n'
            '<meta name="robots" content="noindex">\n'
            '<link rel="canonical" href="' + url + '">\n'
            '<meta http-equiv="refresh" content="0; url=' + url + '">\n'
            '<script>location.replace(' + repr(url) + ' + location.search + location.hash)</script>\n'
            '</head><body><p>Hallway Dash lives at <a href="' + url + '">' + url + '</a>.</p></body></html>\n')


def strip_ads_from_game(path):
    with open(path, encoding='utf-8') as f:
        s = f.read()
    s = ADTAG.sub('', s)
    s = re.sub(r'<meta name="google-adsense-account"[^>]*>\n?', '', s)
    s = s.replace("adsenseClient: 'ca-pub-9841041313313334'", "adsenseClient: ''")
    if '<meta name="robots"' not in s:
        s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">', 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(s)


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for name in os.listdir(ROOT):
        if name == 'adframe.html':
            continue
        if name.endswith('.html'):
            with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
                f.write(forward_page(name))
    for name in COPY_FILES:
        if os.path.exists(os.path.join(ROOT, name)):
            shutil.copy2(os.path.join(ROOT, name), OUT)
    for name in COPY_DIRS:
        shutil.copytree(os.path.join(ROOT, name), os.path.join(OUT, name))

    # Cloudflare _redirects stand-ins: the game loads game-data/ and adframe.html relative to /play/
    shutil.copytree(os.path.join(ROOT, 'game-data'), os.path.join(OUT, 'play', 'game-data'))
    strip_ads_from_game(os.path.join(OUT, 'play', 'index.html'))
    # /game -> /play/
    os.makedirs(os.path.join(OUT, 'game'))
    with open(os.path.join(OUT, 'game', 'index.html'), 'w', encoding='utf-8') as f:
        f.write('<!DOCTYPE html><meta charset="utf-8"><title>Hallway Dash</title>'
                '<meta http-equiv="refresh" content="0; url=../play/">'
                '<link rel="canonical" href="https://hallwaydash.org/play/">'
                '<script>location.replace("../play/" + location.search + location.hash)</script>'
                '<a href="../play/">Play Hallway Dash</a>\n')

    for dirpath, _, files in os.walk(OUT):
        for name in files:
            if name.endswith(('.html', '.css')):
                rewrite_file(os.path.join(dirpath, name))

    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    print('GitHub Pages site written to', OUT, 'with base', BASE)


if __name__ == '__main__':
    main()
