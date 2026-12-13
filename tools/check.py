#!/usr/bin/env python3
"""Quality gate for the built site in public/.

Standard library only, so it runs anywhere (locally and in CI):

    python3 tools/check.py

Fails (exit code 1) on: broken internal links or images, images without alt
text, pages without exactly one <h1>, missing or overlong titles, missing meta
descriptions, invalid JSON-LD, '#' in any link, or redirects that point to a
page that does not exist.
"""
import json
import os
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLIC = os.path.join(ROOT, 'public')
MAX_TITLE = 60


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.images, self.jsonld = [], [], []
        self.h1 = 0
        self.title = None
        self.description = None
        self._in = None
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'a' and 'href' in a:
            self.links.append(a['href'])
        elif tag == 'link' and a.get('rel') in ('stylesheet', 'icon', 'manifest', 'apple-touch-icon', 'canonical', 'preload'):
            self.links.append(a.get('href', ''))
        elif tag == 'script' and a.get('src'):
            self.links.append(a['src'])
        elif tag == 'img':
            self.images.append(a)
        elif tag == 'h1':
            self.h1 += 1
        elif tag == 'meta' and a.get('name') == 'description':
            self.description = a.get('content', '')
        if tag == 'title' or (tag == 'script' and a.get('type') == 'application/ld+json'):
            self._in, self._buf = tag, []

    def handle_data(self, data):
        if self._in:
            self._buf.append(data)

    def handle_endtag(self, tag):
        if tag == self._in:
            text = ''.join(self._buf)
            if tag == 'title':
                self.title = text.strip()
            else:
                self.jsonld.append(text)
            self._in = None


def resolve(url):
    """Map a site-relative URL to a file in public/, or None if it does not exist."""
    path = url.split('?', 1)[0]
    if path.endswith('/'):
        path += 'index.html'
    full = os.path.normpath(os.path.join(PUBLIC, path.lstrip('/')))
    if os.path.isfile(full):
        return full
    if os.path.isfile(full + '.html') or os.path.isfile(os.path.join(full, 'index.html')):
        return full
    return None


def main():
    errors = []
    pages = []
    for base, _, files in os.walk(PUBLIC):
        for f in files:
            if f.endswith('.html'):
                pages.append(os.path.join(base, f))

    for path in sorted(pages):
        rel = os.path.relpath(path, PUBLIC)
        p = Page()
        p.feed(open(path, encoding='utf-8').read())
        is_404 = rel == '404.html'

        if not p.title:
            errors.append(f'{rel}: missing <title>')
        elif len(p.title) > MAX_TITLE:
            errors.append(f'{rel}: title is {len(p.title)} characters (max {MAX_TITLE}): {p.title}')
        if not is_404 and not p.description:
            errors.append(f'{rel}: missing meta description')
        if p.h1 != 1:
            errors.append(f'{rel}: has {p.h1} <h1> elements (expected 1)')

        for href in p.links:
            if '#' in href:
                errors.append(f'{rel}: link contains "#": {href}')
            if href.startswith('/') and not href.startswith('//') and not resolve(href):
                errors.append(f'{rel}: broken internal link {href}')
        for img in p.images:
            src = img.get('src', '')
            if not img.get('alt'):
                errors.append(f'{rel}: image without alt text: {src}')
            if src.startswith('/') and not resolve(src):
                errors.append(f'{rel}: missing image {src}')
        for block in p.jsonld:
            try:
                data = json.loads(block)
                if '@context' not in data:
                    errors.append(f'{rel}: JSON-LD without @context')
            except ValueError as e:
                errors.append(f'{rel}: invalid JSON-LD ({e})')

    vercel = json.load(open(os.path.join(ROOT, 'vercel.json')))
    for r in vercel.get('redirects', []):
        dest = r['destination']
        if dest.startswith('/') and not resolve(dest):
            errors.append(f'vercel.json: redirect {r["source"]} points to missing page {dest}')

    for required in ('robots.txt', 'sitemap.xml', 'llms.txt', '.well-known/security.txt', '404.html'):
        if not os.path.isfile(os.path.join(PUBLIC, required)):
            errors.append(f'missing {required}')

    if errors:
        print(f'{len(errors)} problem(s) found:')
        for e in errors:
            print('  -', e)
        sys.exit(1)
    print(f'All checks passed: {len(pages)} pages, {len(vercel.get("redirects", []))} redirects.')


if __name__ == '__main__':
    main()
