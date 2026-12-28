# cicetekelo.org

Website of the Cicetekelo Youth Project, Ndola, Zambia.

## Who changes what

- **Texts and photos**: in the editor at https://cicetekelo.org/admin (Sveltia CMS). It saves to `content/*.json` and `media/`.
- **Layout and code**: `templates/` (Jinja2 HTML), `assets/site.css`, `assets/site.js`, `build.py`.

One owner per file: do not edit `content/` by hand while someone works in the editor.

## Build on your computer

```
pip install -r requirements.txt
python build.py
python -m http.server -d _site 8000
```

Open http://localhost:8000.

The editor at /admin/ is Sveltia CMS 5.17.1, kept in admin/sveltia (no CDN). In sveltia-cms.js the locale
URL was changed to /admin/sveltia/locales, where it.json and en-US.json are. To update the editor, copy the
new dist files from the @sveltia/cms package and change that URL again. People sign in with a fine-grained
GitHub token limited to this repository (Contents: read and write).

## Publishing

Every push to `main` runs `.github/workflows/deploy.yml`: it builds `_site/` and publishes it on GitHub Pages.
Photos are resized by `build.py` (640, 1080 and 1600 px), so upload them at full size.

## Instagram drafts

`scripts/fetch_instagram.py` runs at every build and each morning. It adds the new posts of the Cicetekelo Instagram
account to the editor (Home > Foto di quest'anno > Post di Instagram) with their date and link. The photo is downloaded
only after someone ticks "Mettere sul sito". Drafts not ticked are removed after 60 days.

- Secret `IG_TOKEN`: the Instagram key, from the Meta app (Instagram > API setup with Instagram login). It lasts 60 days
  and the morning run renews it. If the drafts stop, generate a new key and replace the secret.
- Secret `GH_SECRETS_TOKEN` (optional): a GitHub key for this repository with "Secrets: read and write". The script uses
  it to save the renewed key when Instagram returns a different one.

## Design

Colours and type follow the CYP design system (red palette, Ubuntu and Open Sans).
The home page tells the path of a child in five steps; the red line beside the steps fills as the reader scrolls.

## Counting clicks from Google Ads

`content/ads.json` holds the Google Ads ID (`AW-...`) and the two conversion labels: the button to give on Dai cistai and the link to info@cicetekelo.org. While the ID is empty, the site has no cookie question, no Google code and no Privacy page. With the ID, `assets/consent.js` loads the Google tag on every page and asks the visitor about cookies. Until the visitor answers, the tag works without cookies and without the ad click ID (Google calls this advanced consent mode). After "Accept" it uses cookies. After "No, thank you" the site sends Google nothing more. If this changes, change the Privacy page too. Texts are in `content/privacy.json`.
