#!/usr/bin/env python3
"""Build the GitHub Pages copy at https://tos-main.github.io/browser-hallway-runner/ (run by .github/workflows/pages.yml).

Since 2026-12-13 the GitHub Pages copy is only a set of redirects to hallwaydash.org. A full second copy of every page
on another domain is duplicate content, and AdSense rated the sites "Low value content" while both existed. Every page
here now sends visitors (and search engines, via rel=canonical + noindex) to the same page on hallwaydash.org.

Usage: python3 tools/github_pages_build.py [out_dir] [base_path]
"""
import os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '_site'))
SITE = 'https://hallwaydash.org'


def stub(target, keep_query=True):
    js = 'location.replace(%r + location.search + location.hash)' % target if keep_query else 'location.replace(%r)' % target
    return ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            '<title>Hallway Dash has moved to hallwaydash.org</title>'
            '<meta name="robots" content="noindex, follow">'
            '<link rel="canonical" href="%s">'
            '<meta http-equiv="refresh" content="0; url=%s">'
            '<script>%s</script></head>'
            '<body><p>Hallway Dash lives at <a href="%s">%s</a>.</p></body></html>\n') % (target, target, js, target, target)


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for name in sorted(os.listdir(ROOT)):
        if not name.endswith('.html') or name in ('adframe.html',):
            continue
        slug = name[:-5]
        if name == 'index.html':
            write('index.html', stub(SITE + '/'))
        elif name == '404.html':
            # any other old link: send it to the same path on hallwaydash.org
            write('404.html', stub(SITE + '/').replace(
                "location.replace('https://hallwaydash.org/' + location.search + location.hash)",
                "location.replace('https://hallwaydash.org' + location.pathname.replace(/^\\/browser-hallway-runner/, '') + location.search + location.hash)"))
        else:
            write(name, stub(SITE + '/' + slug))
            write(os.path.join(slug, 'index.html'), stub(SITE + '/' + slug))
    for d in ('play', 'game'):
        write(os.path.join(d, 'index.html'), stub(SITE + '/play/'))
    with open(os.path.join(OUT, 'robots.txt'), 'w') as f:
        f.write('User-agent: *\nAllow: /\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    print('GitHub Pages redirect site written to', OUT)


if __name__ == '__main__':
    main()
