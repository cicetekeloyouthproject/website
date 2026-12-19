"""Adds new Sempre News articles about the Cicetekelo Youth Project to content/press.json.

Runs once a day in GitHub Actions (see .github/workflows/deploy.yml). It reads the Sempre News
feed, opens each article that is not in the list yet, and keeps it only if the article names
Cicetekelo at least twice, so pieces that mention the project in passing stay out.
Claudia can still remove or add an article by hand in the editor at /admin.
"""
import email.utils
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

FEED = "https://www.semprenews.it/it.xml"
PRESS = Path(__file__).resolve().parent.parent / "content" / "press.json"
MIN_MENTIONS = 2
HEADERS = {"User-Agent": "cicetekelo.org press list (GitHub Actions)"}


def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def main():
    press = json.loads(PRESS.read_text(encoding="utf-8"))
    known = {i["link"] for i in press["items"]}
    try:
        root = ET.fromstring(get(FEED))
    except Exception as e:  # the site stays as it is if Sempre News does not answer
        print("feed not read:", e)
        return 0
    added = 0
    for item in root.iter("item"):
        link = (item.findtext("link") or "").strip()
        title = (item.findtext("title") or "").strip()
        if not link or link in known:
            continue
        try:
            page = get(link)
        except Exception as e:
            print("article not read:", link, e)
            continue
        if len(re.findall(r"cicetekelo", page, re.I)) < MIN_MENTIONS:
            continue
        date = email.utils.parsedate_to_datetime(item.findtext("pubDate")).date().isoformat()
        press["items"].append({"title": title, "link": link, "date": date, "language": "it"})
        known.add(link)
        added += 1
        print("added:", date, title)
    if added:
        press["items"].sort(key=lambda i: i["date"], reverse=True)
        PRESS.write_text(json.dumps(press, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(added, "new articles")
    return 0


if __name__ == "__main__":
    sys.exit(main())
