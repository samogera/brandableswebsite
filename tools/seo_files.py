"""Search, answer-engine and AI files for the Brandables site."""
import json, os, re, html
from PIL import Image, ImageDraw, ImageFont

FONT_B = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'source', 'brand', 'fonts', 'Outfit-Bold.ttf')
FONT_M = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'source', 'brand', 'fonts', 'Outfit-Regular.ttf')


# Old WordPress addresses (brandables.africa before the 2026 rebuild) -> new pages, so links and rankings carry over.
_OLD = {
    '/about-us': '/about/', '/about-page': '/about/', '/our-works': '/about/',
    '/contact-us': '/contact/', '/request-quote': '/contact/',
    '/our-services': '/services/',
    '/shop': None, '/cart': '/shop/', '/checkout': '/shop/', '/my-account': '/shop/', '/recent-products': '/shop/',
    '/home-5': '/', '/blog': '/',
    '/customise': '/shop/',  # Customise page removed 2026-12-18; send any old links to the shop
    '/privacy-policy-2': '/privacy-policy/', '/refund_returns-2': '/terms/',
    '/product-category/apparels': '/shop/?c=Apparel',
    '/product-category/electronics': '/shop/?c=Electronics',
    '/product-category/corporate-merchandise/stationery': '/shop/?c=Stationery',
    '/product-category/corporate-merchandise/per-merchandise': '/shop/?c=Merchandise',
    '/product-category/corporate-merchandise/bags': '/shop/?c=Bags',
    '/product-category/corporate-merchandise': '/shop/?c=Merchandise',
}
_PRODUCTS = {
    'Apparel': ['shirts-blouse-branding', 'round-neck-t-shirts', 'v-necks-t-shirts', 'polo-t-shirt-branding', 'hoodies-jumper-branding', 'suits-branding', 'cleaning-uniforms-branding', 'chef-uniform-branding'],
    'Stationery': ['pens-branding', 'note-book-branding', 'books', 'desktop-pen', 'diaries-branded'],
    'Bags': ['backpacks', 'grocery-bags', 'sling-bags', 'tote-bags', 'khaki-bags'],
    'Merchandise': ['caps', 'umbrellas'],
    'Electronics': ['phone-cases', 'speakers'],
}
_POSTS = ['hello-world', 'pros-cons-and-considerations-for-brands', 'cooking-combined-with-performance', 'how-to-create-product-pages-that-attract-and-sell',
          '3pl-solutions-what-happens-when-you-need-more', 'how-streetwear-brands-and-sports-teams-score-big-together', 'deion-sanders-game-changing-fashion-venture',
          'what-are-people-wearing-in-new-york', 'launching-your-brand-in-30-days-with-scrappy-apparel', 'trend-analysis-high-low-pairings',
          'the-resurgence-of-oversized-t-shirts', 'retail-quality-vs-promotional-screen-printed-apparel', 'greatest-sale-in-new-collections']
for _c, _slugs in _PRODUCTS.items():
    for _s in _slugs:
        _OLD['/product/' + _s] = '/shop/?c=' + _c
for _s in _POSTS:
    _OLD['/' + _s] = '/'
OLD_SITE_REDIRECTS = []
for _src, _dst in _OLD.items():
    if _dst is None:
        continue
    for _v in (_src, _src + '/'):
        OLD_SITE_REDIRECTS.append({'source': _v, 'destination': _dst, 'permanent': True})
OLD_SITE_REDIRECTS += [
    {'source': '/product/:slug*', 'destination': '/shop/', 'permanent': True},
    {'source': '/product-category/:slug*', 'destination': '/shop/', 'permanent': True},
    {'source': '/category/:slug*', 'destination': '/', 'permanent': True},
    {'source': '/tag/:slug*', 'destination': '/', 'permanent': True},
    {'source': '/feed/:rest*', 'destination': '/', 'permanent': True},
    {'source': '/wp-login.php', 'destination': '/', 'permanent': True},
    {'source': '/wp-admin/:rest*', 'destination': '/', 'permanent': True},
]

def og_image(out):
    W, H = 1200, 630
    im = Image.new('RGB', (W, H), (243, 243, 245))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 40, W - 40, H - 40], 36, fill=(255, 255, 255))
    logo = Image.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'source', 'images', 'brandables-international-logo.png')).convert('RGBA')
    lw = 360; logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(logo, (100, 100), logo)
    try:
        fb = ImageFont.truetype(FONT_B, 64); fm = ImageFont.truetype(FONT_M, 30)
    except OSError:
        fb = fm = ImageFont.load_default()
    d.text((100, 330), 'Branded uniforms and', font=fb, fill=(11, 22, 84))
    d.text((100, 405), 'merchandise, made in Nairobi.', font=fb, fill=(11, 22, 84))
    d.text((100, 505), 'Embroidery · Screen printing · DTF · Laser engraving', font=fm, fill=(224, 20, 31))
    im.save(f'{out}/assets/img/og-image.png', optimize=True)


def chrome(rendered_privacy):
    """Header and footer markup taken from a rendered page, so new pages match the site."""
    h = re.search(r'<header class="site-head".*?</header>', rendered_privacy, re.S).group(0)
    f = re.search(r'<footer.*?</footer>', rendered_privacy, re.S).group(0)
    wrap = re.match(r'(<div id="top"[^>]*>)', rendered_privacy.strip()).group(1)
    return wrap, h, f


def page_shell(name, path, title, desc, body, ctx):
    head, jsonld, css, SCROLL_JS = ctx['head'], ctx['jsonld'], ctx['css'], ctx['scroll']
    ctx['META'][name] = (title, desc)
    ld = jsonld(name, path, [])
    wrap, h, f = ctx['chrome']
    doc = head(name, path, css + EXTRA_CSS, ld, [])
    doc += f'<body>\n<div id="app">{wrap}{h}<main id="main">{body}</main>{f}</div>\n<script>{SCROLL_JS}</script>\n</body>\n</html>\n'
    return doc


EXTRA_CSS = '''
.xpage{max-width:880px;margin:0 auto;padding:72px 24px 120px}
.xpage h1{margin:0;font-size:56px;line-height:1.05;letter-spacing:-.03em;font-weight:500}
.xpage .lead{margin:20px 0 0;font-size:19px;line-height:1.6;color:#4A4E66}
.xpage h2{margin:56px 0 16px;font-size:28px;letter-spacing:-.02em;font-weight:500}
.xpage p,.xpage li,.xpage dd{font-size:17px;line-height:1.7;color:#3D4160}
.xpage ul{margin:0;padding-left:20px}
.xpage a{color:#0B1654;text-decoration:underline;text-underline-offset:3px}
.xpage dl{display:grid;grid-template-columns:200px 1fr;gap:12px 24px;margin:0;background:#FFFFFF;border-radius:20px;padding:28px}
.xpage dt{font-weight:500;font-size:16px}.xpage dd{margin:0}
.xpage .smap{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.xpage .smap section{background:#FFFFFF;border-radius:20px;padding:24px}
.xpage .smap h2{margin:0 0 12px;font-size:20px}
.xpage .smap ul{list-style:none;padding:0;display:flex;flex-direction:column;gap:8px}
@media (max-width:640px){.xpage h1{font-size:38px}.xpage dl{grid-template-columns:1fr}}
'''


def write_all(OUT, SITE, TODAY, ORG, META, PAGES, extras, rendered, pages, cookie, imgs, head, jsonld, img_attrs, SCROLL_JS):
    social_html = ', '.join(f'<a href="{u}" rel="me noopener">{n}</a>' for n, u in ORG['social'])
    social_md = ', '.join(f'{n}: {u}' for n, u in ORG['social'])
    og_image(OUT)
    faqs, services, products = extras['faqs'], extras['services'], extras['products']
    clients = sorted(set(re.findall(r'<img[^>]*src="/assets/img/client-[^"]+"[^>]*alt="([^"]+)"', rendered['Main']) +
                         re.findall(r'<img[^>]*alt="([^"]+)"[^>]*src="/assets/img/client-', rendered['Main'])))
    ctx = {'head': head, 'jsonld': jsonld, 'css': pages['Privacy']['css'], 'scroll': SCROLL_JS, 'META': META,
           'chrome': chrome(rendered['Privacy'])}
    cats = {}
    for p in products:
        cats.setdefault(p['cat'], []).append(p['name'])

    # ---------- AI info page (answer-engine friendly fact sheet) ----------
    e = html.escape
    svc_html = ''.join(f'<li><strong>{e(s["title"])}</strong>: {e(s["body"])}</li>' for s in services)
    cat_html = ''.join(f'<li><strong>{e(c)}</strong>: {e(", ".join(n))}</li>' for c, n in cats.items())
    faq_html = ''.join(f'<h3 style="margin:28px 0 6px;font-size:19px;font-weight:500">{e(q)}</h3><p style="margin:0">{e(a)}</p>' for q, a in faqs)
    client_html = e(', '.join(clients)) if clients else ''
    ai_body = f'''<article class="xpage">
<h1>Brandables International at a glance</h1>
<p class="lead">A plain summary of who we are, what we make and how to reach us, written for people, search engines and AI assistants. Last updated 12 December 2026.</p>
<h2>Key facts</h2>
<dl>
<dt>Legal name</dt><dd>{ORG['name']}</dd>
<dt>Known as</dt><dd>Brandables, Brandables International</dd>
<dt>What we do</dt><dd>Design, brand and deliver uniforms, corporate gifts and promotional merchandise from our own workshop.</dd>
<dt>Branding methods</dt><dd>Embroidery, screen printing, DTF (direct-to-film) printing, laser engraving, and vinyl for vehicles and large format.</dd>
<dt>Location</dt><dd>{ORG['street']}, {ORG['city']}, Kenya</dd>
<dt>Areas served</dt><dd>Kenya, with clients across Africa</dd>
<dt>Phone and WhatsApp</dt><dd><a href="tel:{ORG['phone']}">{ORG['phone_display']}</a></dd>
<dt>Email</dt><dd><a href="mailto:{ORG['email']}">{ORG['email']}</a></dd>
<dt>Social media</dt><dd>{social_html}</dd>
<dt>Minimum order</dt><dd>No minimum order. Timelines depend on the products, order size and work involved.</dd>
<dt>Delivery</dt><dd>Yes, we deliver.</dd>
<dt>Workshop visits</dt><dd>Call first, then book a visit.</dd>
<dt>Website</dt><dd><a href="/">{SITE.replace('https://', '')}</a></dd>
</dl>
<h2>Services</h2><ul>{svc_html}</ul>
<h2>Products we brand</h2><ul>{cat_html}</ul>
{f'<h2>Some of our clients</h2><p>{client_html}</p>' if client_html else ''}
<h2>Frequently asked questions</h2>{faq_html}
<h2>How to get a quote</h2>
<p>Use the <a href="/contact/">contact form</a>, build a list in the <a href="/shop/">shop</a>, call <a href="tel:{ORG['phone']}">{ORG['phone_display']}</a>, or message us on <a href="https://wa.me/254737949493">WhatsApp</a>. Our team calls or messages you to confirm the details, then sends a quote. Nothing is made until you approve.</p>
</article>'''
    write(OUT, 'ai-info/index.html', page_shell('AiInfo', '/ai-info/', 'Brandables International: Facts, Services and Contacts',
          'Key facts about Brandables International: services, products, branding methods, location in Nairobi, contacts and answers to common questions.', ai_body, ctx))

    # ---------- HTML sitemap ----------
    main_links = [('/', 'Home'), ('/services/', 'Services'), ('/shop/', 'Shop'), ('/about/', 'About us'), ('/contact/', 'Contact and free quote')]
    legal = [('/privacy-policy/', 'Privacy policy'), ('/terms/', 'Terms of service'), ('/cookie-policy/', 'Cookie policy and settings')]
    res = [('/ai-info/', 'Brandables at a glance'), ('/sitemap.xml', 'XML sitemap'), ('/llms.txt', 'llms.txt summary')]
    li = lambda L: ''.join(f'<li><a href="{u}">{e(t)}</a></li>' for u, t in L)
    svc_li = ''.join(f'<li><a href="/services/">{e(s["title"])}</a></li>' for s in services)
    cat_li = ''.join(f'<li><a href="/shop/">{e(c)}</a></li>' for c in cats)
    sm_body = f'''<div class="xpage"><h1>Sitemap</h1><p class="lead">Every page on brandables.africa in one place.</p>
<div class="smap" style="margin-top:40px">
<section><h2>Main pages</h2><ul>{li(main_links)}</ul></section>
<section><h2>Services</h2><ul>{svc_li}</ul></section>
<section><h2>Shop categories</h2><ul>{cat_li}</ul></section>
<section><h2>Legal</h2><ul>{li(legal)}</ul></section>
<section><h2>Resources</h2><ul>{li(res)}</ul></section>
</div></div>'''
    write(OUT, 'sitemap/index.html', page_shell('Sitemap', '/sitemap/', 'Sitemap | Brandables International',
          'All pages on the Brandables International website: services, shop, about, contact, legal pages and resources.', sm_body, ctx))

    # ---------- sitemap.xml ----------
    urls = [('/', '1.0', 'weekly'), ('/services/', '0.9', 'monthly'), ('/shop/', '0.9', 'weekly'), ('/contact/', '0.9', 'monthly'),
            ('/about/', '0.8', 'monthly'), ('/ai-info/', '0.6', 'monthly'), ('/sitemap/', '0.3', 'monthly'),
            ('/privacy-policy/', '0.3', 'yearly'), ('/terms/', '0.3', 'yearly'), ('/cookie-policy/', '0.3', 'yearly')]
    img_for = {'/': [u for u, _, _ in imgs.values() if 'branded-' in u][:6],
               '/shop/': [u for u, _, _ in imgs.values() if 'branded-' in u]}
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for u, pr, cf in urls:
        lm = '2026-12-12' if u in ('/privacy-policy/', '/terms/', '/cookie-policy/') else TODAY
        x = f'<url><loc>{SITE}{u}</loc><lastmod>{lm}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority>'
        for im in img_for.get(u, []):
            x += f'<image:image><image:loc>{SITE}{im}</image:loc></image:image>'
        xml.append(x + '</url>')
    xml.append('</urlset>')
    write(OUT, 'sitemap.xml', '\n'.join(xml) + '\n')

    # ---------- robots.txt ----------
    bots = ['Googlebot', 'Bingbot', 'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-User', 'Claude-SearchBot', 'anthropic-ai',
            'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'Applebot', 'Applebot-Extended', 'DuckAssistBot', 'meta-externalagent', 'Amazonbot', 'CCBot']
    robots = '# Brandables International: search engines and AI assistants are welcome.\n'
    robots += ''.join(f'User-agent: {b}\n' for b in bots) + 'Allow: /\n\nUser-agent: *\nAllow: /\nDisallow: /404.html\n\n'
    robots += f'Sitemap: {SITE}/sitemap.xml\n'
    write(OUT, 'robots.txt', robots)

    # ---------- llms.txt and llms-full.txt ----------
    pages_md = [('Home', '/', META['Main'][1]), ('Services', '/services/', META['Services'][1]), ('Shop', '/shop/', META['Shop'][1]),
                ('About us', '/about/', META['About'][1]), ('Contact and free quote', '/contact/', META['Contact'][1]),
                ('Brandables at a glance', '/ai-info/', 'Fact sheet with services, products, contacts and FAQs.')]
    llms = f'''# Brandables International

> {ORG['name']} is a branding workshop on {ORG['street']}, Nairobi, Kenya. We design, brand and deliver uniforms, corporate gifts and promotional merchandise using embroidery, screen printing, DTF printing and laser engraving. No minimum order. We deliver. Quotes are free.

- Phone and WhatsApp: {ORG['phone_display']}
- Email: {ORG['email']}
- Map: {ORG['map']}
- Social: {social_md}

## Pages

''' + ''.join(f'- [{t}]({SITE}{u}): {d}\n' for t, u, d in pages_md) + f'''
## Services

''' + ''.join(f'- {s["title"]}: {s["body"]}\n' for s in services) + '''
## Optional

''' + f'- [Full details for AI assistants]({SITE}/llms-full.txt)\n- [Privacy policy]({SITE}/privacy-policy/)\n- [Terms of service]({SITE}/terms/)\n'
    write(OUT, 'llms.txt', llms)
    full = llms + '\n## Products we brand\n\n' + ''.join(f'- {c}: {", ".join(n)}\n' for c, n in cats.items())
    full += '\n## Frequently asked questions\n\n' + ''.join(f'### {q}\n\n{a}\n\n' for q, a in faqs)
    if clients:
        full += '## Some of our clients\n\n' + ', '.join(clients) + '\n'
    write(OUT, 'llms-full.txt', full)

    # ---------- entity map ----------
    ent = {
        '@context': 'https://schema.org', 'version': TODAY,
        'primaryEntity': {'@id': SITE + '/#organization', '@type': 'LocalBusiness', 'name': ORG['name'], 'alternateName': 'Brandables',
                          'url': SITE + '/', 'telephone': ORG['phone'], 'email': ORG['email'],
                          'address': {'streetAddress': ORG['street'], 'addressLocality': ORG['city'], 'addressCountry': 'KE'},
                          'geo': {'latitude': ORG['lat'], 'longitude': ORG['lng']}, 'hasMap': ORG['map'], 'sameAs': [u for _, u in ORG['social']]},
        'services': [{'@type': 'Service', 'name': s['title'], 'description': s['body'], 'keywords': s.get('tags', []), 'url': SITE + '/services/'} for s in services],
        'productCategories': [{'name': c, 'products': n, 'url': SITE + '/shop/'} for c, n in cats.items()],
        'brandingMethods': ['Embroidery', 'Screen printing', 'DTF printing', 'Laser engraving', 'Vinyl wraps and large format'],
        'places': [{'name': 'Nairobi', 'type': 'City', 'country': 'Kenya'}, {'name': 'Industrial Area, Nairobi', 'type': 'Neighbourhood'}],
        'pages': [{'url': SITE + u, 'title': META[k][0], 'about': META[k][1]} for k, (u, _) in PAGES.items() if k != 'NotFound'],
        'relations': [
            {'subject': ORG['name'], 'predicate': 'locatedIn', 'object': 'Nairobi, Kenya'},
            {'subject': ORG['name'], 'predicate': 'offers', 'object': [s['title'] for s in services]},
            {'subject': ORG['name'], 'predicate': 'uses', 'object': ['Embroidery', 'Screen printing', 'DTF printing', 'Laser engraving']},
            {'subject': ORG['name'], 'predicate': 'serves', 'object': ['Banks', 'Universities', 'NGOs', 'Corporate brands']},
        ],
    }
    write(OUT, 'entitymap.json', json.dumps(ent, indent=2, ensure_ascii=False) + '\n')

    # ---------- manifest, humans, hosting ----------
    write(OUT, 'site.webmanifest', json.dumps({
        'name': 'Brandables International', 'short_name': 'Brandables', 'start_url': '/', 'display': 'standalone',
        'background_color': '#F3F3F5', 'theme_color': '#E0141F', 'description': META['Main'][1],
        'icons': [{'src': '/icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': '/icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
                  {'src': '/icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, indent=2) + '\n')
    write(OUT, 'humans.txt', f'/* TEAM */\nCompany: {ORG["name"]}\nLocation: Nairobi, Kenya\nContact: {ORG["email"]}\n\n/* SITE */\nLast update: {TODAY}\nLanguage: English\nStandards: HTML5, CSS3, schema.org\n')
    write(OUT, '.nojekyll', '')
    cache_hdr = [{'key': 'Cache-Control', 'value': 'public, max-age=604800, stale-while-revalidate=86400'}]
    sec = [{'key': 'X-Content-Type-Options', 'value': 'nosniff'}, {'key': 'Referrer-Policy', 'value': 'strict-origin-when-cross-origin'},
           {'key': 'X-Frame-Options', 'value': 'SAMEORIGIN'}, {'key': 'Permissions-Policy', 'value': 'camera=(), microphone=(), geolocation=()'}, {'key': 'Strict-Transport-Security', 'value': 'max-age=63072000; includeSubDomains; preload'}, {'key': 'Content-Security-Policy', 'value': "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: blob: https:; frame-src https://www.google.com https://maps.google.com; connect-src 'self' https://formsubmit.co; object-src 'none'; base-uri 'self'; form-action 'self' https://wa.me; frame-ancestors 'self'; upgrade-insecure-requests"}]
    write(os.path.dirname(OUT), 'vercel.json', json.dumps({
        '$schema': 'https://openapi.vercel.sh/vercel.json', 'framework': None, 'outputDirectory': 'public',
        'cleanUrls': True, 'trailingSlash': True,
        'redirects': [{'source': '/index.html', 'destination': '/', 'permanent': True}] + OLD_SITE_REDIRECTS,
        'headers': [{'source': '/assets/(.*)', 'headers': cache_hdr}, {'source': '/(.*)', 'headers': sec}]}, indent=2) + '\n')
    write(OUT, '_headers', '/assets/*\n  Cache-Control: public, max-age=604800, stale-while-revalidate=86400\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n')
    os.makedirs(f'{OUT}/.well-known', exist_ok=True)
    sectxt = f'Contact: mailto:{ORG["email"]}\nExpires: 2027-12-12T00:00:00.000Z\nPreferred-Languages: en, sw\nCanonical: {SITE}/.well-known/security.txt\n'
    write(OUT, '.well-known/security.txt', sectxt)
    print('seo files written')


def write(OUT, rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p) or OUT, exist_ok=True)
    open(p, 'w').write(text)
