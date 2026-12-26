#!/usr/bin/env python3
"""Build the Brandables static site from the design files.

Steps: parse each .dc.html into a JSON template, optimise images, pre-render with
Node (render.js), then write SEO-ready HTML pages plus sitemaps, robots, llms.txt.
"""
import json, os, re, shutil, subprocess, hashlib, datetime, tempfile
from bs4 import BeautifulSoup, NavigableString, Comment, Tag
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'source', 'pages')
IMG = os.path.join(ROOT, 'source', 'images')
BRAND = os.path.join(ROOT, 'source', 'brand')
OUT = os.path.join(ROOT, 'public')
TMP = tempfile.mkdtemp(prefix='brandables-build-')
SITE = 'https://brandables.africa'
TODAY = datetime.date(2026, 12, 12).isoformat()

PAGES = {  # design file -> (route path, output file)
    'Main': ('/', 'index.html'),
    'Shop': ('/shop/', 'shop/index.html'),
    'Services': ('/services/', 'services/index.html'),
    'About': ('/about/', 'about/index.html'),
    'Contact': ('/contact/', 'contact/index.html'),
    'Privacy': ('/privacy-policy/', 'privacy-policy/index.html'),
    'Terms': ('/terms/', 'terms/index.html'),
    'Cookies': ('/cookie-policy/', 'cookie-policy/index.html'),
    'NotFound': ('/404.html', '404.html'),
}
ROUTE = {k + '.dc.html': v[0] for k, v in PAGES.items()}

# ---------- images ----------
# blob id (used in the design files) -> original image in source/images
BLOBMAP = {bid: os.path.join(IMG, fn) for bid, fn in json.load(open(os.path.join(IMG, 'manifest.json'))).items()}


def asset_name(path):
    return os.path.splitext(os.path.basename(path))[0]


def build_images():
    os.makedirs(f'{OUT}/assets/img', exist_ok=True)
    m = {}
    for bid, path in BLOBMAP.items():
        name = asset_name(path)
        im = Image.open(path)
        im = im.convert('RGBA') if im.mode in ('RGBA', 'LA', 'P') else im.convert('RGB')
        maxw = 360 if name.startswith('client-') else (520 if 'logo' in name else 1400)
        if im.width > maxw:
            im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
        fn = f'{name}.webp'
        im.save(f'{OUT}/assets/img/{fn}', 'WEBP', quality=82, method=6)
        m[bid] = (f'/assets/img/{fn}', im.width, im.height)
    # logo also as PNG for structured data and social cards
    shutil.copy(os.path.join(IMG, 'brandables-international-logo.png'), f'{OUT}/assets/img/brandables-international-logo.png')
    for f in ['favicon.ico', 'favicon-16.png', 'favicon-32.png', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png']:
        shutil.copy(os.path.join(BRAND, f), f'{OUT}/{f}')
    return m


def rewrite(text, imgs):
    for bid, (url, w, h) in imgs.items():
        text = text.replace('/_blob/' + bid, url)
        text = text.replace("'" + bid + "'", "'" + os.path.basename(url) + "'")
    text = text.replace("'/_blob/' + ", "'/assets/img/' + ")
    for f, r in ROUTE.items():
        text = text.replace('"' + f + '"', '"' + r + '"').replace("'" + f + "'", "'" + r + "'")
        text = text.replace('"' + f + '?', '"' + r + '?')
    text = text.replace('/404.html', '/')  # 404 page is never a link target
    return text


# ---------- template parsing ----------
def to_tree(node):
    out = []
    for ch in node.children:
        if isinstance(ch, Comment):
            continue
        if isinstance(ch, NavigableString):
            s = str(ch)
            if s.strip() == '' and '\n' in s:
                s = '\n'
            out.append(s)
            continue
        if not isinstance(ch, Tag):
            continue
        attrs = {}
        for k, v in ch.attrs.items():
            attrs[k] = ' '.join(v) if isinstance(v, list) else ('' if v is None else v)
        tag = ch.name
        # in-page anchors become buttons: no '#' ever appears in a URL
        if tag == 'a' and attrs.get('href', '').startswith('#'):
            target = attrs.pop('href')[1:]
            tag = 'button'
            attrs = {'type': 'button', 'data-scroll': target or 'top', **attrs}
        out.append([tag, attrs, to_tree(ch)])
    return out


def parse_page(name, imgs):
    raw = open(f'{SRC}/{name}.dc.html').read()
    raw = rewrite(raw, imgs)
    raw = raw.replace('<a href="/cookie-policy/" style="color:#C6CBE6">Cookie settings</a>',
                      '<a href="/cookie-policy/" style="color:#C6CBE6">Cookie settings</a><a href="/sitemap/" style="color:#C6CBE6">Sitemap</a><a href="/ai-info/" style="color:#C6CBE6">At a glance</a>')
    m = re.search(r'<script type="text/x-dc" data-dc-script[^>]*>(.*?)</script>', raw, re.S)
    logic = m.group(1).strip()
    xdc = re.search(r'<x-dc>(.*)</x-dc>', raw, re.S).group(1)
    helm = re.search(r'<helmet>(.*?)</helmet>', xdc, re.S)
    helmet = helm.group(1) if helm else ''
    body = xdc.replace(helm.group(0), '') if helm else xdc
    soup = BeautifulSoup('<div id="__root">' + body + '</div>', 'html.parser')
    tree = to_tree(soup.find(id='__root'))
    styles = re.findall(r'<style>(.*?)</style>', helmet, re.S)
    return {'tree': tree, 'logic': logic, 'css': '\n'.join(styles)}


# ---------- SEO ----------
ORG = {
    'name': 'Brandables International Ltd', 'brand': 'Brandables',
    'phone': '+254737949493', 'phone_display': '+254 737 949 493', 'email': 'sales@brandables.africa',
    'street': '54 Nanyuki Road, Industrial Area (opposite Kenya Pipeline HQ)', 'city': 'Nairobi', 'country': 'KE',
    'lat': -1.306315, 'lng': 36.873143,
    'map': 'https://www.google.com/maps?cid=186753370257870975',
    'social': [('Facebook', 'https://www.facebook.com/boblandempire/'),
               ('Instagram', 'https://www.instagram.com/brandablesinternational/'),
               ('X', 'https://x.com/wearebranding')],
}

META = {
    'Main': ('Branded Uniforms and Merchandise in Nairobi | Brandables',
             'Branded uniforms, corporate gifts and merchandise made in our own Nairobi workshop. Embroidery, screen printing, DTF and laser engraving. Get a free quote.'),
    'Shop': ('Shop Branded Uniforms, Bags and Gifts | Brandables',
             'Browse uniforms, caps, hoodies, bags, stationery and gifts we can brand with your logo. Add items to a quote list and get pricing from our Nairobi team.'),
    'Services': ('Embroidery, Printing and Engraving in Nairobi | Brandables',
                 'Corporate apparel, executive gifts, vehicle and large-format branding, DTF printing, promotional merchandise and an eco-friendly range, all made in Nairobi.'),
    'About': ('About Brandables International | Nairobi Branding Workshop',
              'Meet Brandables International, the Nairobi workshop branding uniforms, merchandise and gifts for banks, universities, NGOs and brands across Africa.'),
    'Contact': ('Contact Brandables | Free Branding Quote in Nairobi',
                'Request a free quote for branded uniforms, gifts or merchandise. Call +254 737 949 493, chat on WhatsApp or visit our workshop on Nanyuki Road, Nairobi.'),
    'Privacy': ('Privacy Policy | Brandables International',
                'How Brandables International collects, uses and protects personal data under the Kenya Data Protection Act, 2019.'),
    'Terms': ('Terms of Service | Brandables International',
              'The terms that apply when you use the Brandables website, request a quote or place an order for branded products in Kenya.'),
    'Cookies': ('Cookie Policy and Settings | Brandables International',
                'Which cookies brandables.africa uses, why, and how to change your cookie settings at any time.'),
    'NotFound': ('Page not found | Brandables International', 'This page does not exist. Head back to the Brandables homepage or contact our team.'),
}
CRUMB = {'Shop': 'Shop', 'Services': 'Services', 'About': 'About us', 'Contact': 'Contact', 'Privacy': 'Privacy policy',
         'Terms': 'Terms of service', 'Cookies': 'Cookie policy'}


def org_node():
    return {
        '@type': ['LocalBusiness', 'Organization'], '@id': SITE + '/#organization',
        'name': ORG['name'], 'alternateName': ORG['brand'], 'url': SITE + '/',
        'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/img/brandables-international-logo.png'},
        'image': SITE + '/assets/img/og-image.png',
        'description': 'Nairobi branding workshop producing branded uniforms, corporate gifts and promotional merchandise using embroidery, screen printing, DTF printing and laser engraving.',
        'telephone': ORG['phone'], 'email': ORG['email'],
        'address': {'@type': 'PostalAddress', 'streetAddress': ORG['street'], 'addressLocality': ORG['city'], 'addressCountry': ORG['country']},
        'geo': {'@type': 'GeoCoordinates', 'latitude': ORG['lat'], 'longitude': ORG['lng']},
        'hasMap': ORG['map'], 'sameAs': [u for _, u in ORG['social']], 'areaServed': [{'@type': 'Country', 'name': 'Kenya'}, {'@type': 'Place', 'name': 'Africa'}],
        'knowsAbout': ['Embroidery', 'Screen printing', 'DTF printing', 'Laser engraving', 'Corporate uniforms', 'Promotional merchandise', 'Corporate gifts', 'Vehicle branding'],
        'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': 'Branding methods', 'itemListElement': [{'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': m}} for m in ['Embroidery', 'Screen printing', 'DTF printing', 'Laser engraving', 'Vehicle branding', 'Large format printing']]},
        'contactPoint': {'@type': 'ContactPoint', 'telephone': ORG['phone'], 'email': ORG['email'], 'contactType': 'sales', 'areaServed': 'KE', 'availableLanguage': ['English', 'Swahili']},
    }


def jsonld(name, path, extra):
    url = SITE + path
    graph = [org_node(), {'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': 'Brandables International', 'publisher': {'@id': SITE + '/#organization'}, 'inLanguage': 'en-KE'}]
    ptype = {'About': 'AboutPage', 'Contact': 'ContactPage', 'Shop': 'CollectionPage'}.get(name, 'WebPage')
    page = {'@type': ptype, '@id': url + '#webpage', 'url': url, 'name': META[name][0], 'description': META[name][1],
            'isPartOf': {'@id': SITE + '/#website'}, 'about': {'@id': SITE + '/#organization'}, 'inLanguage': 'en-KE', 'dateModified': TODAY, 'author': {'@id': SITE + '/#organization'}, 'publisher': {'@id': SITE + '/#organization'}}
    if name in CRUMB:
        page['breadcrumb'] = {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': CRUMB[name], 'item': url}]}
    graph.append(page)
    graph.extend(extra)
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def fill_alts(doc):
    named = {}
    for m in re.finditer(r'<img [^>]*?src="([^"]+)"[^>]*?alt="([^"]+)"', doc):
        named.setdefault(m.group(1), m.group(2))
    def fix(m):
        tag = m.group(0)
        if re.search(r'alt="[^"]+"', tag): return tag
        src = re.search(r'src="([^"]+)"', tag).group(1)
        alt = 'WhatsApp' if 'whatsapp' in src else (named.get(src) or ('Brandables International' if 'logo' in src else None))
        if not alt: return tag
        return re.sub(r'\balt(="")?(?=[\s>/])', 'alt="%s"' % alt, tag, 1)
    return re.sub(r'<img [^>]*>', fix, doc)


def head(name, path, css, ld, preload_imgs):
    title, desc = META[name]
    url = SITE + path
    robots = 'noindex, follow' if name == 'NotFound' else 'index, follow, max-image-preview:large, max-snippet:-1'
    pre = ''.join(f'<link rel="preload" as="image" href="{u}" fetchpriority="high">' for u in preload_imgs)
    canon = '' if name == 'NotFound' else f'<link rel="canonical" href="{url}">'
    return f'''<!doctype html>
<html lang="en-KE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
{canon}
<meta name="color-scheme" content="light only">
<meta name="theme-color" content="#E0141F">
<meta name="author" content="Brandables International Ltd">
<meta name="geo.region" content="KE-30">
<meta name="geo.placename" content="Nairobi">
<meta name="geo.position" content="{ORG['lat']};{ORG['lng']}">
<meta name="ICBM" content="{ORG['lat']}, {ORG['lng']}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Brandables International">
<meta property="og:locale" content="en_KE">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Brandables International: branded uniforms and merchandise, Nairobi">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE}/assets/img/og-image.png">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="sitemap" type="application/xml" href="/sitemap.xml">
<link rel="alternate" type="text/plain" title="LLM summary" href="/llms.txt">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@200;300;400;500;600&display=swap">
{pre}
<style>
{css}
button[data-scroll]{{background:none;border:0;padding:0;font:inherit;color:inherit;cursor:pointer;text-align:inherit}}
img{{max-width:100%;height:auto}}
</style>
<script type="application/ld+json">{ld}</script>
</head>
'''


def img_attrs(html, imgs):
    """Add lazy loading, async decoding and intrinsic sizes to images; first two stay eager."""
    sizes = {u: (w, h) for (u, w, h) in imgs.values()}
    count = [0]

    def fix(m):
        tag = m.group(0)
        srcm = re.search(r'src="([^"]+)"', tag)
        count[0] += 1
        add = ' decoding="async"'
        if count[0] > 3 and 'loading=' not in tag:
            add += ' loading="lazy"'
        if srcm and srcm.group(1) in sizes and 'width=' not in tag:
            w, h = sizes[srcm.group(1)]
            add += f' width="{w}" height="{h}"'
        return tag[:-1] + add + '>'
    return re.sub(r'<img\b[^>]*>', fix, html)


SCROLL_JS = "document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-scroll]');if(!b)return;e.preventDefault();var id=b.getAttribute('data-scroll'),t=id==='top'?null:document.getElementById(id);if(t)t.scrollIntoView({behavior:'smooth',block:'start'});else window.scrollTo({top:0,behavior:'smooth'});});"


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    imgs = build_images()
    cookie = parse_page('Cookie', imgs)
    pages = {n: parse_page(n, imgs) for n in PAGES}
    os.makedirs(f'{OUT}/assets/js', exist_ok=True)
    shutil.copy(f'{HERE}/runtime/dc.js', f'{OUT}/assets/js/dc.js')
    # pre-render with node
    job = {'cookie': {'tree': cookie['tree'], 'logic': cookie['logic']}, 'pages': {n: {'tree': p['tree'], 'logic': p['logic']} for n, p in pages.items()}}
    json.dump(job, open(f'{TMP}/job.json', 'w'))
    res = subprocess.run(['node', f'{HERE}/render.js', f'{TMP}/job.json', f'{TMP}/out.json', f'{TMP}/extra.json'], capture_output=True, text=True)
    if res.returncode:
        print(res.stdout, res.stderr); raise SystemExit(1)
    rendered = json.load(open(f'{TMP}/out.json'))
    extras = json.load(open(f'{TMP}/extra.json'))
    # per-component runtime bundles
    json.dump({'tree': cookie['tree']}, open('/dev/null', 'w'))
    cookie_js = 'window.__DC_COOKIE={tpl:%s,Comp:(function(DCLogic){%s\nreturn Component;})(DC.DCLogic)};' % (json.dumps(cookie['tree'], separators=(',', ':')), cookie['logic'])
    open(f'{OUT}/assets/js/cookie.js', 'w').write(cookie_js)
    for name, (path, outf) in PAGES.items():
        p = pages[name]
        css = p['css'] + '\n' + cookie['css']
        extra_ld = build_extra_ld(name, extras)
        ld = jsonld(name, path if name != 'NotFound' else '/404.html', extra_ld)
        html_body = img_attrs(rendered[name], imgs)
        pre = []
        if name == 'Main':
            pre = [imgs['b25277795421553fd9323e7dfc0f6114'][0]]  # the photo in the headline
        page_js = 'window.__DC_PAGE={tpl:%s,Comp:(function(DCLogic){%s\nreturn Component;})(DC.DCLogic)};' % (json.dumps(p['tree'], separators=(',', ':')), p['logic'])
        slug = 'home' if name == 'Main' else name.lower()
        open(f'{OUT}/assets/js/page-{slug}.js', 'w').write(page_js)
        doc = head(name, path, css, ld, pre)
        doc += f'''<body>
<div id="app">{html_body}</div>
<script src="/assets/js/dc.js" defer></script>
<script src="/assets/js/cookie.js" defer></script>
<script src="/assets/js/page-{slug}.js" defer></script>
<script>{SCROLL_JS}
window.addEventListener('DOMContentLoaded',function(){{if(window.DC&&window.__DC_PAGE)DC.mount(document.getElementById('app'),__DC_PAGE.tpl,__DC_PAGE.Comp,{{Cookie:window.__DC_COOKIE}});}});</script>
</body>
</html>
'''
        os.makedirs(os.path.dirname(f'{OUT}/{outf}') or OUT, exist_ok=True)
        doc = fill_alts(doc)
        open(f'{OUT}/{outf}', 'w').write(doc)
        print('wrote', outf, len(doc))
    import seo_files
    seo_files.write_all(OUT, SITE, TODAY, ORG, META, PAGES, extras, rendered, pages, cookie, imgs, head, jsonld, img_attrs, SCROLL_JS)
    version_assets()


def build_extra_ld(name, extras):
    out = []
    if name == 'Contact' and extras.get('faqs'):
        out.append({'@type': 'FAQPage', '@id': SITE + '/contact/#faq', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in extras['faqs']]})
    if name == 'Services' and extras.get('services'):
        out.append({'@type': 'ItemList', 'name': 'Brandables services', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'Service', 'name': s['title'], 'description': s['body'],
             'provider': {'@id': SITE + '/#organization'}, 'areaServed': 'KE'}} for i, s in enumerate(extras['services'])]})
    if name == 'Shop' and extras.get('products'):
        out.append({'@type': 'OfferCatalog', 'name': 'Products we brand', 'itemListElement': [
            {'@type': 'Offer', 'itemOffered': {'@type': 'Product', 'name': p['name'], 'category': p['cat'],
             **({'image': SITE + p['img']} if p.get('img') else {})}, 'seller': {'@id': SITE + '/#organization'}} for p in extras['products']]})
    return out


def version_assets():
    """Stamp every script and image link with a short hash of the file's contents.

    /assets/ files are cached by browsers for a week. Without a version, a
    changed script (for example a page's template) would keep serving the old
    copy to returning visitors. Unchanged files keep the same hash and stay
    cached; changed files get a new URL and are fetched fresh.
    """
    ver = {}

    def hash_dir(sub):
        d = f'{OUT}/assets/{sub}'
        for fn in os.listdir(d):
            ver[(sub, fn)] = hashlib.sha1(open(f'{d}/{fn}', 'rb').read()).hexdigest()[:8]

    def stamp_path(m):
        sub, fn = m.group(2), m.group(3)
        v = ver.get((sub, fn))
        return f'{m.group(1)}?v={v}' if v else m.group(1)

    def stamp_name(m):
        v = ver.get(('img', m.group(2)))
        return f'{m.group(1)}{m.group(2)}?v={v}{m.group(1)}' if v else m.group(0)

    path_re = re.compile(r'(/assets/(js|img)/([A-Za-z0-9._-]+))(?![?A-Za-z0-9._-])')
    name_re = re.compile(r"(['\"])([A-Za-z0-9_-]+\.(?:webp|png|jpg|jpeg|svg))\1")
    js_files, html_files = [], []
    for base, _, files in os.walk(OUT):
        for f in files:
            if f.endswith('.html'):
                html_files.append(os.path.join(base, f))
            elif f.endswith('.js') and base.endswith(os.path.join('assets', 'js')):
                js_files.append(os.path.join(base, f))

    def stamp(t, names):
        txt = open(t, encoding='utf-8').read()
        new = path_re.sub(stamp_path, txt)
        if names:
            new = name_re.sub(stamp_name, new)
        if new != txt:
            open(t, 'w', encoding='utf-8').write(new)

    # Images first, then scripts (which name images), so a script's version
    # changes whenever an image it shows changes. Then the pages.
    hash_dir('img')
    for t in js_files:
        stamp(t, True)
    hash_dir('js')
    for t in html_files:
        stamp(t, False)

if __name__ == '__main__':
    import sys
    sys.path.insert(0, HERE)
    main()
