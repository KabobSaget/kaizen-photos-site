# Kaizen Photos

Motorsports and nature photography by Bernie: a fast, free static website hosted on
[Cloudflare Pages](https://pages.cloudflare.com/). It replaces the old Adobe Portfolio site at
`kaizenphotos.myportfolio.com`.

**Live site:** https://kaizenphotos.pixelpeaktools.com (also at https://kaizen-photos-site.pages.dev)

**Pages:** Home (Evokai) · Work · Racing (86 photos) · Nature (52 photos) · About Me · Contact

## What's in this repository

| Path | What it is |
| --- | --- |
| `public/` | The website itself. Cloudflare serves this folder. |
| `public/assets/photos/` | Web-size photos (metadata removed) and `manifest.json` |
| `public/_redirects`, `public/_headers` | Old-address redirects, security and cache headers |
| `functions/api/contact.js` | Contact form handler (Cloudflare Pages Function) |
| `content/site.json` | All page wording, gallery captions and menu items |
| `scripts/` | Helpers to rebuild photos and pages, and to check links |
| `.github/` | Dependabot config and the automatic site check |

## Put the site online (free)

You need a free [GitHub](https://github.com/) account and a free
[Cloudflare](https://dash.cloudflare.com/sign-up) account.

The contact form only works when the site deploys from GitHub. Cloudflare's drag-and-drop upload
doesn't run Functions.

### 1. Put the code on GitHub

1. **github.com:** click **+** (top right) > **New repository**. Name it `kaizen-photos-site`,
   leave every "Add" box unticked, then click **Create repository**.
2. **File Explorer:** unzip this package to a folder such as `Documents\kaizen-photos-site`.
3. **Windows PowerShell** (Git for Windows must be installed): run these, one line at a time,
   using your own GitHub user name:

   ```powershell
   cd $HOME\Documents\kaizen-photos-site
   if (Test-Path _github) { Rename-Item _github .github }
   git init -b main
   git add .
   git commit -m "Version 1.0.0: move site from Adobe Portfolio"
   git remote add origin https://github.com/YOUR-USER-NAME/kaizen-photos-site.git
   git push -u origin main
   ```

   The `Rename-Item` line turns the `_github` folder into `.github`, which holds the Dependabot
   and site-check settings. (Claude's file tools aren't allowed to write a folder named `.github`
   on your PC, so it arrived as `_github`.) The push uploads about 110 MB, so it can take a few
   minutes.

### 2. Connect GitHub to Cloudflare Pages

1. **dash.cloudflare.com:** go to **Workers & Pages** > **Create application**. At the bottom of the page,
   choose **Continue to Pages** (or **Get started**), then **Import an existing Git repository**.
2. Choose **GitHub**, allow access to the `kaizen-photos-site` repository, then click **Begin setup**.
3. Under **Set up builds and deployments**:
   - **Production branch:** `main`
   - **Framework preset:** `None`
   - **Build command:** leave empty
   - **Build output directory:** `public`
4. Click **Save and Deploy**. Your site will be live at `https://kaizen-photos-site.pages.dev`
   (or a similar name Cloudflare shows you).

### 3. Turn on the contact form

1. **dash.cloudflare.com:** go to **Storage & Databases** > **Workers KV** > **Create instance**.
   Name it `kaizen-messages` and click **Create**.
2. Go to **Workers & Pages** > your `kaizen-photos-site` project > **Settings** > **Bindings** >
   **Add** > **KV namespace**.
   - **Variable name:** `MESSAGES` (exactly this, in capitals)
   - **KV namespace:** `kaizen-messages`
3. Click **Save**, then go to **Deployments** and choose **Retry deployment** on the latest one so
   the form picks up the new setting.

**To read messages:** **dash.cloudflare.com** > **Storage & Databases** > **Workers KV** >
`kaizen-messages` > **KV Pairs**. Each message is saved under a key starting with `message:`.
Keys starting with `rate:` are temporary spam-limit entries and delete themselves after a minute.

The free plan allows 1,000 saved messages a day and 1 GB of storage, far more than a portfolio
contact form needs.

### 4. Custom domain

The site also answers at `kaizenphotos.pixelpeaktools.com`. It was added in
**dash.cloudflare.com:** `kaizen-photos-site` project > **Custom domains** > **Set up a custom domain**.
Because pixelpeaktools.com already uses Cloudflare DNS, Cloudflare created the CNAME record
(`kaizenphotos` → `kaizen-photos-site.pages.dev`) and the HTTPS certificate automatically.

## Updating the site

Every push to `main` on GitHub redeploys the site automatically.

- **Change wording:** edit `content/site.json`, then run `python scripts/build_pages.py`.
- **Add photos:** put the full-size originals in `originals/racing/` or `originals/nature/`
  (that folder is never uploaded), run
  `python scripts/build_images.py originals public/assets`, then `python scripts/build_pages.py`.
  Python 3 with Pillow (`pip install pillow`) is needed.
- **Check before pushing:** `npm install` once, then `npm test` (validates HTML and links).
- **Preview locally:** `npm run dev`, then open `http://localhost:8788`.
- When you change `style.css` or `main.js`, raise `ASSET_VERSION` in `scripts/build_pages.py`
  so visitors' browsers load the new file.
- Add a note to [CHANGELOG.md](CHANGELOG.md) for every update.

## Keeping things up to date

[Dependabot](.github/dependabot.yml) checks weekly for updates to the build tools and GitHub
Actions and opens a pull request when one is available. The **Site checks** workflow runs on every
push and pull request, so you can see whether an update breaks anything before you merge it.
After a font update, run `npm run fonts` to copy the new font files into `public/`.

## Licenses

- **Code:** [MIT License](LICENSE).
- **Photographs, video and logo:** © Bernie, all rights reserved. See [PHOTOS-LICENSE.md](PHOTOS-LICENSE.md).
- **Oswald font:** SIL Open Font License 1.1.

## Community

Please read the [Code of Conduct](CODE_OF_CONDUCT.md) and the [security policy](SECURITY.md).

## Sources

- Cloudflare Pages limits (25 MiB per file, 20,000 files on the free plan): https://developers.cloudflare.com/pages/platform/limits/
- Connecting GitHub to Pages: https://developers.cloudflare.com/pages/get-started/git-integration/
- Pages Functions (drag-and-drop upload doesn't support Functions): https://developers.cloudflare.com/pages/functions/get-started/
- Pages Functions bindings (KV): https://developers.cloudflare.com/pages/functions/bindings/
- Workers KV setup and free-plan limits: https://developers.cloudflare.com/kv/get-started/ and https://developers.cloudflare.com/kv/platform/limits/
- Redirects and headers files: https://developers.cloudflare.com/pages/configuration/redirects/ and https://developers.cloudflare.com/pages/configuration/headers/
- Dependabot options: https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference
- Contributor Covenant 3.0: https://www.contributor-covenant.org/version/3/0/
