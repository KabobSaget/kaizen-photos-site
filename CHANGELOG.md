# Changelog

All notable changes to this website are listed here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-18

### Added

- Custom address https://kaizenphotos.pixelpeaktools.com, set up as a Cloudflare Pages custom
  domain (CNAME `kaizenphotos` → `kaizen-photos-site.pages.dev` on pixelpeaktools.com). The
  `pages.dev` address still works.

### Changed

- Site name shortened from "Kaizen Photos by Bernie" to "Kaizen Photos" in the header, home page
  title, browser tab titles, link previews, footer, README, LICENSE and PHOTOS-LICENSE. The
  photographs are still credited to Bernie.
- `ASSET_VERSION` raised to 1.1.0 so browsers load the updated stylesheet and script.

### Removed

- The test message sent during setup was deleted from the `kaizen-messages` storage.

## [1.0.1] - 2026-12-18

### Added

- Live site address (https://kaizen-photos-site.pages.dev) at the top of the README.

### Changed

- Deployed to Cloudflare Pages from GitHub (project `kaizen-photos-site`, production branch
  `main`, output folder `public`). The contact form is connected to the Workers KV namespace
  `kaizen-messages` through the `MESSAGES` binding.

## [1.0.0] - 2026-12-18

First release: Kaizen Photos by Bernie moved from Adobe Portfolio (kaizenphotos.myportfolio.com)
to a free static site on Cloudflare Pages.

### Added

- Pages carried over from Adobe Portfolio: Home (Evokai), Work, Racing, Nature, About Me and Contact.
- Home page background video, with a Pause/Play button. It starts paused for visitors whose
  device asks for reduced motion.
- Racing gallery (86 photos) and Nature gallery (52 photos), with a full-screen photo viewer that
  works with arrow keys, swiping and the Esc key.
- Contact form that saves messages to Cloudflare Workers KV (free plan), with spam protection
  (hidden honeypot field) and a limit of one message per visitor per minute.
- Redirects from the old Adobe addresses: `/kaizen-photography-by-bernie` goes to `/`, and
  `/nature` goes to `/landscape/`.
- Security headers (Content Security Policy, no framing, no MIME sniffing) and cache rules in
  `public/_headers`.
- Custom 404 page, `robots.txt`, favicon and phone home-screen icon made from the logo.
- Self-hosted Oswald font (SIL Open Font License), close to the original condensed headings.
- Repository files: README, this changelog, MIT License for the code, PHOTOS-LICENSE (all rights
  reserved for the photos), Contributor Covenant 3.0 Code of Conduct, security policy,
  Dependabot config, and a GitHub Actions check that validates the HTML and links on every push.
- Helper scripts: `build_images.py` (web-size photos), `build_pages.py` (pages from
  `content/site.json`), `check-links.mjs` and `copy-fonts.mjs`.

### Changed

- Photos are resized for the web (2400 px for the viewer, 900 px for the grid). The site's
  photos total about 92 MB, down from about 400 MB.
- Text edits for grammar and clarity (meaning unchanged):
  - Racing: "captured throughout North America's more iconic race tracks" became
    "captured at North America's most iconic race tracks".
  - Nature: "Landscape and up close images captured in some of the more exotic settings in
    North America" became "Landscape and close-up images captured in some of North America's
    more exotic settings".
  - About Me: "Welcome Visitors," became "Welcome, visitors,"; "the thrill of Motorsports—a
    true poetry in motion" became "the thrill of motorsports: true poetry in motion"; and
    "As an amateur photographer, your encouragement motivates me" became "As an amateur
    photographer, I find that your encouragement motivates me" (fixes a dangling modifier).
  - Contact: "Welcome Visitors," became "Welcome, visitors,"; changed "share your thoughts and leave a message" to
    "share your thoughts, or leave a message"; added a period after "Stay tuned for updates".
- Home page title is set in capitals by the stylesheet instead of being typed in mixed case.
- The image Adobe stored as the Racing page's cover was really the Nature gallery's cover. It is
  now the Nature cover, and the Racing card uses a racing photo.

### Removed

- All photo metadata (EXIF), including GPS location data that was in 97 of the 141 original
  photos.
- The unused audio track from the home page background video (it always played muted).
- Footer links to the Behance, Lightroom and Adobe Stock home pages. The originals pointed to
  those sites' front pages, not to Bernie's own profiles. Add profile links later if wanted.

### Security

- Build tools audited with `npm audit`: 0 known vulnerabilities at release.
