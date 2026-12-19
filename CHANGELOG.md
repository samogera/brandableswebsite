# Changelog

All notable changes to the Brandables International website.

## 2026-12-19

### Changed
- Replaced the two third-party drawings (404 page and shop help card) with the mascot.

### Added
- Brandables mascot, an original character based on the red circle in the logo. It is crying on the 404 page and pointing the way on the shop's help card. Source drawings in `source/brand/mascot/`.
- Facebook, Instagram and X profiles: footer icons on every page, `sameAs` in structured data, and listed in llms.txt and /ai-info/.

## 2026-12-18

### Fixed
- Returning visitors could see outdated parts of a page for up to a week, because browsers kept old copies of scripts and images. Every script and image link now carries a content hash, so changes show up straight away.

### Removed
- Customise page taken down while 3D product models are sourced. It is preserved in git history (commit db0c2da). `/customise/` redirects to the shop.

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
