"""Brings the Cicetekelo Instagram posts into the site editor as drafts.

Runs in GitHub Actions (see .github/workflows/deploy.yml), with the key of the Instagram account
in the repository secret IG_TOKEN. Without that secret it does nothing.

1. Every new post becomes a draft in content/home.json, under latest.instagram, with its date and
   link only. The caption and the photo stay on Instagram: the same account also posts about other
   projects of the Pope John XXIII Community, and some captions name children.
2. In the editor (Home > Foto di quest'anno > Post di Instagram) Claudia opens the link, ticks
   "Mettere sul sito" for a post about the Cicetekelo Youth Project and writes what the photo shows.
3. On the next run the script downloads the photo of each ticked post into media/ and the home page
   shows it first in "This year at Cicetekelo", linked to the post.
4. Drafts not ticked within DRAFT_DAYS are removed from the list.
5. With --refresh (once a day) it renews the Instagram key, which lasts 60 days. If the renewal gives
   a new key and the secret GH_SECRETS_TOKEN is set (a GitHub key limited to this repository with
   "Secrets: read and write"), it saves the new key in IG_TOKEN.

Nothing here prints a key.
"""
import base64
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = ROOT / "content" / "home.json"
MEDIA = ROOT / "media"
API = "https://graph.instagram.com"
DRAFT_DAYS = 60
HEADERS = {"User-Agent": "cicetekelo.org Instagram drafts (GitHub Actions)"}


def get_json(url, params):
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params), headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def download(url, dest):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        dest.write_bytes(r.read())


def refresh(token):
    """Renew the key. Returns the key to use from now on."""
    try:
        data = get_json(API + "/refresh_access_token", {"grant_type": "ig_refresh_token", "access_token": token})
    except Exception as e:
        print("Instagram key not renewed:", type(e).__name__)
        return token
    days = int(data.get("expires_in", 0)) // 86400
    print(f"Instagram key renewed, valid for {days} more days")
    new = data.get("access_token") or token
    if new != token:
        save_secret(new)
    return new


def save_secret(value):
    gh = os.environ.get("GH_SECRETS_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not gh or not repo:
        print("The renewed Instagram key is new, but GH_SECRETS_TOKEN is missing: IG_TOKEN was not updated")
        return
    from nacl import encoding, public  # installed by the workflow only when needed

    def call(method, path, body=None):
        req = urllib.request.Request(
            f"https://api.github.com/repos/{repo}/actions/secrets/{path}",
            method=method,
            data=json.dumps(body).encode() if body else None,
            headers={"Authorization": f"Bearer {gh}", "Accept": "application/vnd.github+json", **HEADERS},
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}

    try:
        key = call("GET", "public-key")
        box = public.SealedBox(public.PublicKey(key["key"].encode(), encoding.Base64Encoder()))
        sealed = base64.b64encode(box.encrypt(value.encode())).decode()
        call("PUT", "IG_TOKEN", {"encrypted_value": sealed, "key_id": key["key_id"]})
        print("IG_TOKEN updated with the renewed key")
    except Exception as e:
        print("IG_TOKEN not updated:", type(e).__name__)


def photo_url(token, media_id):
    data = get_json(
        f"{API}/{media_id}",
        {"fields": "media_type,media_url,thumbnail_url,children{media_type,media_url,thumbnail_url}", "access_token": token},
    )
    if data.get("media_type") == "CAROUSEL_ALBUM":
        for child in data.get("children", {}).get("data", []):
            url = child.get("media_url") if child.get("media_type") == "IMAGE" else child.get("thumbnail_url")
            if url:
                return url
    if data.get("media_type") == "VIDEO":
        return data.get("thumbnail_url")
    return data.get("media_url") or data.get("thumbnail_url")


def save(home):
    text = json.dumps(home, ensure_ascii=False, indent=2) + "\n"
    HOME.write_text(text, encoding="utf-8")
    return text


def reuse_downloaded(items):
    """Saving from an editor page left open can empty the photo field: the file is already here."""
    n = 0
    for item in items:
        name = f"instagram-{item.get('id')}.jpg"
        if item.get("publish") and not item.get("photo") and (MEDIA / name).exists():
            item["photo"] = f"/media/{name}"
            n += 1
    return n


def main():
    text = HOME.read_text(encoding="utf-8")
    home = json.loads(text)
    items = home.setdefault("latest", {}).setdefault("instagram", [])
    if reuse_downloaded(items):
        text = save(home)

    token = os.environ.get("IG_TOKEN", "").strip()
    if not token:
        print("IG_TOKEN not set: Instagram posts not read")
        return 0
    if "--refresh" in sys.argv:
        token = refresh(token)

    known = {str(i.get("id")) for i in items}
    cutoff = (dt.date.today() - dt.timedelta(days=DRAFT_DAYS)).isoformat()

    try:
        data = get_json(API + "/me/media", {"fields": "id,media_type,permalink,timestamp", "limit": 25, "access_token": token})
    except Exception as e:  # the site stays as it is if Instagram does not answer
        print("Instagram not read:", type(e).__name__)
        data = {"data": []}
    added = 0
    for post in data.get("data", []):
        if str(post["id"]) in known or post.get("timestamp", "")[:10] < cutoff:
            continue
        items.append({
            "id": str(post["id"]),
            "date": post.get("timestamp", "")[:10],
            "link": post.get("permalink", ""),
            "publish": False,
            "alt": "",
            "photo": "",
        })
        added += 1

    downloaded = 0
    for item in items:
        if not item.get("publish") or item.get("photo"):
            continue
        try:
            url = photo_url(token, item["id"])
            if not url:
                continue
            dest = MEDIA / f"instagram-{item['id']}.jpg"
            download(url, dest)
            item["photo"] = f"/media/{dest.name}"
            downloaded += 1
        except Exception as e:
            print("photo not downloaded for post of", item.get("date"), type(e).__name__)

    before = len(items)
    items[:] = [i for i in items if i.get("publish") or (i.get("date") or "") >= cutoff]
    removed = before - len(items)
    items.sort(key=lambda i: i.get("date") or "", reverse=True)

    if json.loads(text) != home:
        save(home)
    print(f"{added} new drafts, {downloaded} photos downloaded, {removed} old drafts removed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
