#!/usr/bin/env python3
"""Build the GitHub Pages copy of the site into _site/ (run by .github/workflows/pages.yml).

hallwaydash.org (Cloudflare Pages) serves this repo at the domain root, so every page links to
root paths like /play/, /site.css and /faq. GitHub Pages serves the same files one folder down,
at https://tos-main.github.io/browser-hallway-runner/, where those root links point at the wrong
site (tos-main.github.io/play/ is a 404). This script copies the site and rewrites root links to
/browser-hallway-runner/..., and stands in for the Cloudflare-only _redirects rules.

Usage: python3 tools/github_pages_build.py [out_dir] [base_path]
"""
import os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '_site'))
BASE = (sys.argv[2] if len(sys.argv) > 2 else '/browser-hallway-runner').rstrip('/')

COPY_FILES = ['site.css', 'favicon.png', 'robots.txt', 'sitemap.xml', 'ads.txt', 'app-ads.txt']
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


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for name in os.listdir(ROOT):
        if name.endswith('.html'):
            shutil.copy2(os.path.join(ROOT, name), OUT)
    for name in COPY_FILES:
        if os.path.exists(os.path.join(ROOT, name)):
            shutil.copy2(os.path.join(ROOT, name), OUT)
    for name in COPY_DIRS:
        shutil.copytree(os.path.join(ROOT, name), os.path.join(OUT, name))

    # Cloudflare _redirects stand-ins: the game loads game-data/ and adframe.html relative to /play/
    shutil.copytree(os.path.join(ROOT, 'game-data'), os.path.join(OUT, 'play', 'game-data'))
    shutil.copy2(os.path.join(ROOT, 'adframe.html'), os.path.join(OUT, 'play', 'adframe.html'))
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
