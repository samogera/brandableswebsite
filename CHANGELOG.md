# Changelog

All notable changes to the Brandables International website.

## 2026-12-18

### Added
- Customise page (`/customise/`): pick a product, upload a logo, drag, resize and rotate it, remove a white background, then download the mockup or send it on WhatsApp. "Try your logo" button on the shop and a Customise link in every menu.
- "Prefer email? Request a quote" on the Customise page opens the contact form with the product filled in.

## 2026-12-13

### Added
- Contact form and shop quote list now send requests to sales@brandables.africa by email, with WhatsApp as a fallback.
- Permanent redirects from every indexed address on the old WordPress site to its new page.
- Full-screen phone menu with large links, quote and WhatsApp buttons.
- Sticky category chips and quote-list button on the shop for phones and fold phones.
- Footer shop links open the shop already filtered to that category (`/shop/?c=Bags`).
- 50 products with photos on a consistent white background.
- `security.txt`, Content Security Policy and HSTS headers.
- Quality gate (`tools/check.py`) running in GitHub Actions.

### Changed
- Repository reorganised into `public/`, `source/` and `tools/` so the site can be rebuilt from the repository alone.
- Shorter page titles, alt text on every image, richer structured data.
- About page redesigned for phones.
- Homepage hero fills the screen, with the scroll cue at the bottom.
- One help card at the bottom of the shop instead of two.
- Social sharing image now uses the brand font, Outfit.

### Fixed
- Images stretching to full height, which left large empty gaps.
- Cookie banner covering most of the screen on phones.
- Homepage headline overflowing narrow screens.
- Text contrast and footer tap targets flagged by Lighthouse.
- Layout shift caused by loading the font asynchronously.

## 2026-12-12

### Added
- First release: home, services, shop, about, contact, legal pages and 404 page.
- New logo, favicon and app icons.
- Sitemap, robots.txt, llms.txt, llms-full.txt, entitymap.json and `/ai-info/`.
