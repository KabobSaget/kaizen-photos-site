"""Generate the HTML pages in public/ from content/site.json and the photo manifest.

Usage:  python scripts/build_pages.py

Edit the words in content/site.json, add or remove photos with
scripts/build_images.py, then run this script and commit the result.
"""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
SITE = json.loads((ROOT / "content" / "site.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((PUBLIC / "assets" / "photos" / "manifest.json").read_text(encoding="utf-8"))
ASSET_VERSION = "1.0.0"  # Bump when CSS or JS changes so browsers fetch the new files.


def page(path, title, body, *, body_class="", description=None):
    full_title = SITE["siteName"] if title is None else f"{title} | {SITE['siteName']}"
    nav = "\n".join(
        f'        <li><a href="{n["href"]}"{" aria-current=\"page\"" if n["href"] == path else ""}>{escape(n["label"])}</a></li>'
        for n in SITE["nav"]
    )
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(full_title)}</title>
  <meta name="description" content="{escape(description or SITE['description'])}">
  <meta property="og:title" content="{escape(full_title)}">
  <meta property="og:description" content="{escape(description or SITE['description'])}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="/assets/img/icon-512.png">
  <meta name="theme-color" content="#222222">
  <link rel="icon" href="/assets/img/favicon-32.png" sizes="32x32" type="image/png">
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  <link rel="preload" href="/assets/fonts/oswald-600.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/css/style.css?v={ASSET_VERSION}">
  <script src="/assets/js/main.js?v={ASSET_VERSION}" defer></script>
</head>
<body class="{body_class}">
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <a class="brand" href="/">
      <img src="/assets/img/logo.jpg" width="48" height="48" alt="">
      <span>{escape(SITE['siteName'])}</span>
    </a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">
      <span class="visually-hidden">Menu</span><span class="bar" aria-hidden="true"></span>
    </button>
    <nav id="site-nav" class="site-nav" aria-label="Main">
      <ul>
{nav}
      </ul>
    </nav>
  </header>
  <main id="main">
{body}
  </main>
  <footer class="site-footer">
    <p>&copy; {SITE['year']} {escape(SITE['siteName'])}. All photographs are the property of {escape(SITE['author'])} and may not be used without permission.</p>
  </footer>
</body>
</html>
"""
    out = PUBLIC / path.strip("/") / "index.html" if path != "/404" else PUBLIC / "404.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


def gallery_items(g):
    # Files named *-cover.jpg are only used on the Work page, not in the gallery.
    return [i for i in MANIFEST[g["id"]] if not i["file"].endswith("-cover.jpg")]


def build():
    # Home
    page("/", None, f"""    <section class="hero">
      <video class="hero-video" autoplay muted loop playsinline preload="metadata" poster="/assets/img/home-poster.jpg" aria-hidden="true">
        <source src="/assets/video/home-background.mp4" type="video/mp4">
      </video>
      <div class="hero-overlay"></div>
      <div class="hero-content">
        <h1>{escape(SITE['home']['title'])}</h1>
        <a class="button" href="/work/">{escape(SITE['home']['button'])}</a>
      </div>
      <button class="video-toggle" type="button" aria-pressed="false">Pause video</button>
    </section>""", body_class="home")

    # Work
    cards = []
    for g in SITE["galleries"]:
        cover = next(i for i in MANIFEST[g["id"]] if i["file"] == g["cover"])
        cards.append(f"""        <li>
          <a class="card" href="{g['path']}">
            <img src="/assets/photos/{g['id']}/thumbs/{g['cover']}" width="{cover['tw']}" height="{cover['th']}" alt="" loading="lazy" decoding="async">
            <span class="card-title">{escape(g['title'])}</span>
            <span class="card-year">{escape(g['year'])}</span>
          </a>
        </li>""")
    page("/work/", "Work", f"""    <section class="wrap">
      <h1 class="page-title">Work</h1>
      <ul class="cards">
{chr(10).join(cards)}
      </ul>
    </section>""", description="Photo galleries: Racing and Nature.")

    # Galleries
    for g in SITE["galleries"]:
        items = gallery_items(g)
        other = next(o for o in SITE["galleries"] if o["id"] != g["id"])
        figs = []
        for n, i in enumerate(items, 1):
            alt = f"{g['title']} photograph {n} of {len(items)}"
            figs.append(
                f'        <li><a href="/assets/photos/{g["id"]}/{i["file"]}" data-w="{i["w"]}" data-h="{i["h"]}">'
                f'<img src="/assets/photos/{g["id"]}/thumbs/{i["file"]}" width="{i["tw"]}" height="{i["th"]}" '
                f'alt="{escape(alt)}" loading="{"eager" if n <= 4 else "lazy"}" decoding="async"></a></li>'
            )
        page(g["path"], g["title"], f"""    <section class="wrap">
      <h1 class="page-title">{escape(g['title'])}</h1>
      <p class="lead">{escape(g['caption'])}</p>
      <ul class="gallery" data-gallery="{g['id']}">
{chr(10).join(figs)}
      </ul>
      <p class="also">You may also like: <a href="{other['path']}">{escape(other['title'])}</a></p>
    </section>
    <dialog class="lightbox" aria-label="Photo viewer">
      <p class="lightbox-count" aria-live="polite"></p>
      <button class="lb-close" type="button" aria-label="Close">&times;</button>
      <button class="lb-prev" type="button" aria-label="Previous photo">&#8249;</button>
      <button class="lb-next" type="button" aria-label="Next photo">&#8250;</button>
    </dialog>""", description=g["caption"])

    # About
    a = SITE["about"]
    paras = "\n".join(f"        <p>{escape(p)}</p>" for p in a["paragraphs"])
    ap = MANIFEST["about"]
    page("/about/", a["title"], f"""    <section class="wrap prose-layout">
      <h1 class="page-title">{escape(a['title'])}</h1>
      <img class="about-photo" src="/assets/photos/about/about-photo.jpg" width="{ap['w']}" height="{ap['h']}" alt="Bernie crouching on a coastal hilltop above the ocean" loading="lazy" decoding="async">
      <div class="prose">
{paras}
        <p class="signoff">{'<br>'.join(escape(s) for s in a['signoff'])}</p>
      </div>
    </section>""", description="About Bernie, the photographer behind Kaizen Photos.")

    # Contact
    c = SITE["contact"]
    paras = "\n".join(f"        <p>{escape(p)}</p>" for p in c["paragraphs"])
    page("/contact/", c["title"], f"""    <section class="wrap prose-layout">
      <h1 class="page-title">{escape(c['title'])}</h1>
      <div class="prose">
{paras}
      </div>
      <form class="contact-form" action="/api/contact" method="post">
        <p class="form-row">
          <label for="name">Name <span aria-hidden="true">*</span></label>
          <input id="name" name="name" type="text" autocomplete="name" maxlength="100" required>
        </p>
        <p class="form-row">
          <label for="email">Email address <span aria-hidden="true">*</span></label>
          <input id="email" name="email" type="email" autocomplete="email" maxlength="200" required>
        </p>
        <p class="form-row">
          <label for="message">Message <span aria-hidden="true">*</span></label>
          <textarea id="message" name="message" rows="6" maxlength="5000" required></textarea>
        </p>
        <p class="hp" aria-hidden="true">
          <label for="website">Leave this field empty</label>
          <input id="website" name="website" type="text" tabindex="-1" autocomplete="off">
        </p>
        <p><button class="button" type="submit">Submit</button></p>
        <p class="form-status" role="status" aria-live="polite"></p>
      </form>
    </section>""", description="Send Bernie a message.")

    # 404
    page("/404", "Page not found", """    <section class="wrap prose-layout">
      <h1 class="page-title">Page not found</h1>
      <div class="prose">
        <p>That page isn't here. Try the <a href="/work/">Work</a> page to see the galleries.</p>
      </div>
    </section>""")
    print("Pages written to", PUBLIC)


if __name__ == "__main__":
    build()
