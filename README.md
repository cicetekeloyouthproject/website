# cicetekelo.org

Website of the Cicetekelo Youth Project, Ndola, Zambia.

## Who changes what

- **Texts and photos**: in the editor at https://cicetekelo.org/admin (Decap CMS). It saves to `content/*.json` and `media/`.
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

## Design

Colours and type follow the CYP design system (red palette, Ubuntu and Open Sans).
The home page tells the path of a child in five steps; the red line beside the steps fills as the reader scrolls.

## Counting clicks from Google Ads

`content/ads.json` holds the Google Ads ID (`AW-...`) and the two conversion labels: the button to give on Dai cistai and the link to info@cicetekelo.org. While the ID is empty, the site has no cookie question, no Google code and no Privacy page. With the ID, `assets/consent.js` asks the visitor and loads Google only after "Accept". Texts are in `content/privacy.json`.
