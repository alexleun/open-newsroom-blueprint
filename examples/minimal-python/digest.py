#!/usr/bin/env python3
"""Minimal RSS -> digest JSON starter (stdlib only, under 150 lines).

Fetches the three feeds in sources.json, normalises items, deduplicates by
canonical URL, groups by default category, and prints a read-only candidate
JSON matching the Open Newsroom Blueprint digest contract.

Demo only: no database, classifier, translation, auth, or locale pack.
"""
import argparse
import datetime as dt
import email.utils
import hashlib
import html
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
UA = "OpenNewsroomBlueprintStarter/1.0 (+https://github.com/alexleun/open-newsroom-blueprint)"
TAG_RE = re.compile(r"<[^>]+>")


def clean(text):
    return re.sub(r"\s+", " ", html.unescape(TAG_RE.sub(" ", text or ""))).strip()


def local(tag):
    return tag.rsplit("}", 1)[-1].lower()


def child_text(node, *names):
    for child in node:
        if local(child.tag) in names and (child.text or "").strip():
            return child.text.strip()
    return ""


def parse_date(value):
    if not value:
        return None
    try:
        parsed = email.utils.parsedate_to_datetime(value)
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt.timezone.utc)
    except (TypeError, ValueError):
        pass
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return None


def parse_feed(body):
    root = ET.fromstring(body)
    out = []
    for node in root.iter():
        if local(node.tag) not in ("item", "entry"):
            continue
        title = clean(child_text(node, "title"))
        link = ""
        for child in node:
            if local(child.tag) == "link":
                link = (child.text or "").strip() or child.attrib.get("href", "")
                if link:
                    break
        summary = clean(child_text(node, "description", "summary", "content", "encoded"))
        published = parse_date(child_text(node, "pubdate", "published", "updated", "date"))
        if not title or not link:
            continue
        parts = urllib.parse.urlsplit(link)
        query = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query)
                 if not k.lower().startswith(("utm_", "fbclid", "gclid"))]
        url = urllib.parse.urlunsplit(
            (parts.scheme, parts.netloc.lower(), parts.path, urllib.parse.urlencode(query), ""))
        out.append({"title": title, "summary": summary, "url": url, "date": published})
    return out


def fetch(url):
    request = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*",
    })
    with urllib.request.urlopen(request, timeout=15) as response:
        return response.read()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", default=None,
                        help="Edition date YYYY-MM-DD (optional; defaults to today in --timezone; metadata only in this starter)")
    parser.add_argument("--limit", type=int, default=4, help="Max stories per category")
    parser.add_argument("--timezone", default="UTC", help="IANA timezone for display times")
    parser.add_argument("--pretty", action="store_true", help="Indent JSON")
    args = parser.parse_args()

    tz = ZoneInfo(args.timezone)
    edition_date = args.date or dt.datetime.now(tz).strftime("%Y-%m-%d")
    config = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    seen, by_category, total = set(), {}, 0
    epoch = dt.datetime.min.replace(tzinfo=dt.timezone.utc)

    for source in config["sources"]:
        try:
            items = parse_feed(fetch(source["rss_url"]))
        except Exception as exc:  # isolate source failure
            print(f"warning: {source['slug']}: {exc}", file=sys.stderr)
            continue
        items.sort(key=lambda item: item["date"] or epoch, reverse=True)
        for item in items:
            if item["url"] in seen:
                continue
            seen.add(item["url"])
            total += 1
            when = (item["date"] or dt.datetime.now(dt.timezone.utc)).astimezone(tz)
            by_category.setdefault(source["default_category"], []).append({
                "id": hashlib.sha1(item["url"].encode()).hexdigest()[:12],
                "source": source["short_name"],
                "source_slug": source["slug"],
                "time": when.strftime("%Y-%m-%d %H:%M"),
                "language": source["language"],
                "title": item["title"],
                "summary": item["summary"],
                "title_translated": None,
                "summary_translated": None,
                "translation_quality": "none",
                "url": item["url"],
            })

    categories = []
    for slug, name in config["categories"].items():
        stories = sorted(by_category.get(slug, []), key=lambda story: story["time"], reverse=True)
        if stories[:args.limit]:
            categories.append({"slug": slug, "name": name, "stories": stories[:args.limit]})
    payload = {"date": edition_date, "timezone": args.timezone, "total": total, "categories": categories}
    print(json.dumps(payload, ensure_ascii=False, indent=2 if args.pretty else None,
                     separators=None if args.pretty else (",", ":")))


if __name__ == "__main__":
    main()
