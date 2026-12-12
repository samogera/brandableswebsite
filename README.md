# Brandables International website

Static website for [Brandables International](https://brandables.africa), a branding workshop in Nairobi, Kenya.

Plain HTML, CSS and a small script. No build step is needed to host it.

## Pages

| URL | Page |
|---|---|
| `/` | Home |
| `/services/` | Services |
| `/shop/` | Shop with quote list |
| `/about/` | About us |
| `/contact/` | Contact form, FAQs and map |
| `/ai-info/` | Fact sheet for people, search engines and AI assistants |
| `/sitemap/` | HTML sitemap |
| `/privacy-policy/`, `/terms/`, `/cookie-policy/` | Legal pages |
| `/404.html` | Not found page |

## Search and AI files

- `sitemap.xml` with image entries, `robots.txt` that welcomes search and AI crawlers
- `llms.txt` and `llms-full.txt` summaries for AI assistants
- `entitymap.json` describing the business, services, products and places
- schema.org JSON-LD on every page: LocalBusiness, WebSite, WebPage, BreadcrumbList, FAQPage, Service list, product catalogue
- Open Graph and Twitter cards, canonical URLs, Nairobi geo tags, web manifest and icons

## Hosting

Works on Vercel, Netlify, Cloudflare Pages or GitHub Pages as is. `vercel.json` and `_headers` set caching and security headers.
Point the `brandables.africa` domain at the host you choose.

## Before launch

- Connect the contact form and shop quote form to an email or form service so requests reach the team. The WhatsApp buttons already work.
- Add Google Search Console and Bing Webmaster Tools, then submit `sitemap.xml`.
- Add photos for the products that still show a name only.
