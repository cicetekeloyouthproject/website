"""Build the Cicetekelo website into _site/.

Content lives in content/*.json (edited by people through the editor at /admin).
Photos live in media/ at full size; this script makes the smaller copies.
Templates live in templates/ (Jinja2). Styles and fonts live in assets/.

Run:  pip install -r requirements.txt && python build.py
Then serve it and open http://localhost:8000:  python -m http.server -d _site
"""
import hashlib
import json
import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from PIL import Image, ImageOps

ROOT = Path(__file__).parent
OUT = ROOT / "_site"
WIDTHS = (640, 1080, 1600)

PAGES = [
    # (content file, template, output file)
    ("home.json", "home.html", "index.html"),
    ("donate.json", "donate.html", "donate/index.html"),
    ("about.json", "about.html", "about/index.html"),
    ("transparency.json", "transparency.html", "transparency/index.html"),
]


def load(name):
    return json.loads((ROOT / "content" / name).read_text(encoding="utf-8"))


made = {}


def photo(path):
    """Turn '/media/x.jpg' into resized copies and return src, srcset, width, height."""
    if not path:
        return None
    if path in made:
        return made[path]
    src = ROOT / path.lstrip("/")
    if not src.exists():
        raise SystemExit(f"Photo not found: {path}. Check the file name in the content.")
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    stem = src.stem
    dest = OUT / "img"
    dest.mkdir(parents=True, exist_ok=True)
    srcset = []
    widths = sorted({min(w, im.width) for w in WIDTHS})
    for cw in widths:
        copy = im if cw == im.width else im.resize((cw, round(im.height * cw / im.width)), Image.LANCZOS)
        name = f"{stem}-{cw}.jpg"
        copy.save(dest / name, quality=80, optimize=True, progressive=True)
        srcset.append((f"/img/{name}", cw))
    largest = srcset[-1]
    info = {
        "src": largest[0].lstrip("/"),
        "srcset": ", ".join(f"{u.lstrip('/')} {w}w" for u, w in srcset),
        "width": largest[1],
        "height": round(im.height * largest[1] / im.width),
    }
    made[path] = info
    return info


def link_label(url):
    """Words for a link to a story, from the site it points to."""
    host = (url or "").split("//")[-1].split("/")[0].lower()
    if "semprenews" in host:
        return "Read on Sempre News"
    if "instagram" in host:
        return "See it on Instagram"
    if "facebook" in host:
        return "See it on Facebook"
    return "Read the full story"


def long_date(iso):
    """'2025-08-16' -> '16 August 2025'."""
    import datetime
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    shutil.copytree(ROOT / "admin", OUT / "admin")
    # Full-size photos, so the editor at /admin can show them in its previews.
    shutil.copytree(ROOT / "media", OUT / "media")
    for extra in ("CNAME", "favicon.ico", "site.webmanifest"):
        if (ROOT / extra).exists():
            shutil.copy(ROOT / extra, OUT / extra)

    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape())
    env.globals["photo"] = photo
    # Changes when the styles or scripts change, so browsers fetch the new files instead of an old cached copy.
    digest = hashlib.sha1()
    for f in ("site.css", "site.js", "consent.js"):
        digest.update((ROOT / "assets" / f).read_bytes())
    env.globals["asset_v"] = digest.hexdigest()[:10]
    settings = load("settings.json")
    # Google Ads click counting. While google_ads_id is empty, the site has no cookie question and no privacy page.
    ads = load("ads.json")
    if ads["google_ads_id"] and not (ads["label_donate"] and ads["label_email"]):
        raise SystemExit("content/ads.json has the Google Ads ID but a label is missing.")
    env.globals["ads"] = ads
    env.globals["privacy"] = load("privacy.json")
    pages = PAGES + ([("privacy.json", "privacy.html", "privacy/index.html")] if ads["google_ads_id"] else [])
    press = load("press.json")
    press["items"] = sorted(press["items"], key=lambda i: i["date"], reverse=True)
    env.globals["press"] = press
    env.filters["link_label"] = link_label
    env.filters["long_date"] = long_date
    for content_file, template, out_file in pages:
        page = load(content_file)
        root = "../" * out_file.count("/")
        html = env.get_template(template).render(site=settings, page=page, root=root, path="/" + out_file.replace("index.html", ""))
        target = OUT / out_file
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
        print("built", out_file)
    # The list of pages for Google Search Console. The editor at /admin stays out of it.
    addresses = sorted("https://cicetekelo.org/" + p.relative_to(OUT).as_posix().replace("index.html", "")
                       for p in OUT.rglob("index.html") if "admin" not in p.parts)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{a}</loc></url>\n" for a in addresses) + "</urlset>\n", encoding="utf-8")


if __name__ == "__main__":
    main()
