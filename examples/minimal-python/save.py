#!/usr/bin/env python3
"""Mock save command for the starter kit (stdlib only).

Validates an edition Markdown file, renders a safe HTML subset (no raw HTML),
upserts it into a local JSON store, and writes a preview page. Use --show DATE
to inspect a saved edition. No AI model is called.
"""
import argparse
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
ITALIC_RE = re.compile(r"\*(.+?)\*")
REQUIRED = ("date", "generated_at", "source_articles", "title")


def render_inline(text):
    escaped = html.escape(text, quote=False)
    escaped = BOLD_RE.sub(r"<strong>\1</strong>", escaped)
    return ITALIC_RE.sub(r"<em>\1</em>", escaped)


def render_markdown(text):
    out, para, items, in_list = [], [], [], False

    def flush():
        nonlocal para, items, in_list
        if para:
            out.append("<p>" + render_inline(" ".join(para)) + "</p>")
            para = []
        if in_list:
            out.append("<ul>" + "".join("<li>" + render_inline(i) + "</li>" for i in items) + "</ul>")
            items, in_list = [], False

    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip():
            flush()
        elif line.startswith("#"):
            flush()
            level = min(len(line) - len(line.lstrip("#")), 4)
            out.append(f"<h{level}>" + render_inline(line.lstrip("#").strip()) + f"</h{level}>")
        elif line.startswith(">"):
            flush()
            out.append("<blockquote><p>" + render_inline(line.lstrip("> ").strip()) + "</p></blockquote>")
        elif line.startswith(("- ", "* ")):
            if para:
                flush()
            in_list = True
            items.append(line[2:].strip())
        else:
            if in_list:
                flush()
            para.append(line.strip())
    flush()
    return "\n".join(out)


def parse_edition(raw):
    if not raw.startswith("---"):
        raise ValueError("missing frontmatter")
    parts = raw.split("---", 2)
    if len(parts) < 3:
        raise ValueError("malformed frontmatter")
    meta = {}
    for line in parts[1].strip().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip('"')
    body = parts[2].strip()
    for key in REQUIRED:
        if not meta.get(key):
            raise ValueError(f"missing frontmatter field: {key}")
    if not DATE_RE.match(meta["date"]):
        raise ValueError("date must be YYYY-MM-DD")
    if not body:
        raise ValueError("body is empty")
    return meta, body


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", help="Markdown edition file to save")
    parser.add_argument("--show", metavar="DATE", help="Print a saved edition summary")
    parser.add_argument("--store", default=str(HERE / "data" / "editions.json"))
    parser.add_argument("--preview-dir", default=str(HERE / "data" / "preview"))
    args = parser.parse_args()
    store, preview_dir = Path(args.store), Path(args.preview_dir)
    editions = json.loads(store.read_text(encoding="utf-8")) if store.exists() else {}

    if args.show:
        edition = editions.get(args.show)
        if not edition:
            print(f"No saved edition for {args.show}", file=sys.stderr)
            return 1
        print(f"{edition['title']} — {edition['date']} ({edition['source_articles']} source articles)")
        print(edition["preview"])
        return 0
    if not args.file:
        parser.error("--file is required (or use --show DATE)")

    try:
        meta, body = parse_edition(Path(args.file).read_text(encoding="utf-8"))
        rendered = render_markdown(body)
        template = (HERE / "template.html").read_text(encoding="utf-8")
        page = (template.replace("{{TITLE}}", html.escape(meta["title"]))
                .replace("{{META}}", html.escape(f"{meta['date']} · {meta['source_articles']} source articles"))
                .replace("{{BODY}}", rendered))
        preview_dir.mkdir(parents=True, exist_ok=True)
        store.parent.mkdir(parents=True, exist_ok=True)
        preview = preview_dir / f"{meta['date']}.html"
        preview.write_text(page, encoding="utf-8")
        try:
            preview_ref = str(preview.relative_to(HERE))
        except ValueError:
            preview_ref = str(preview)
        editions[meta["date"]] = {
            **meta, "markdown": body, "html": rendered,
            "preview": preview_ref,
            "saved_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        }
        tmp = store.with_suffix(".tmp")
        tmp.write_text(json.dumps(editions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmp.replace(store)
        print(f"Saved {meta['date']} — {preview}")
        return 0
    except Exception as exc:
        print(f"Save failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
