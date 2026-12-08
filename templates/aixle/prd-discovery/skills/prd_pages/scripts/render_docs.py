#!/usr/bin/env python3
"""Render Markdown documents into one self-contained page for Flow.

    python3 render_docs.py --out DIR --title TITLE [--note TEXT] FILE.md [FILE.md ...]

Writes DIR/index.html (styles inline, no script, nothing from the network) with every
document in the order given. Every heading, list item, paragraph and table row that
starts with an id such as FR-12, NFR-3, UJ-2, SM-1, Q-4 or E01-REQ-02 gets that id as
its data-flow-id, so a reviewer's note comes back naming the requirement, and the same
requirement keeps the same anchor in every version. With more than one document each
id is prefixed with the document's slug (prd:FR-12). Standard library only.

The Markdown it reads is the subset the documents use: front matter, headings,
paragraphs, nested lists, task lists, tables, fenced code, quotes, rules, and inline
code, bold, italic, strike and links. Raw HTML in the documents is shown as text.
"""

import argparse
import html
import os
import re
import sys

ID_RE = re.compile(r"^(?:\*\*|__)?\[?([A-Z][A-Z0-9]{0,9}(?:-[A-Z0-9]{1,10})*-\d{1,4}[a-z]?)\b")
LIST_RE = re.compile(r"^(\s*)([-*+]|\d{1,4}[.)])\s+(.*)$")
FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})\s*([\w+-]*)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


def slugify(text):
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[`*_~\[\]()]", "", text).strip().lower()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    return re.sub(r"[\s_-]+", "-", text).strip("-") or "section"


def inline(text):
    """Escape, then apply inline Markdown. Code spans are cut out first."""
    spans = []

    def keep(match):
        spans.append("<code>" + html.escape(match.group(1)) + "</code>")
        return "\x00%d\x00" % (len(spans) - 1)

    text = re.sub(r"`([^`]+)`", keep, text)
    text = html.escape(text, quote=True)
    text = re.sub(r"\*\*(.+?)\*\*|__(.+?)__", lambda m: "<strong>" + (m.group(1) or m.group(2)) + "</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"<em>\1</em>", text)
    text = re.sub(r"(?<![\w])_(?!\s)(.+?)(?<!\s)_(?![\w])", r"<em>\1</em>", text)
    text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)

    def link(match):
        label, url = match.group(1), html.unescape(match.group(2)).strip()
        if re.match(r"^(https?://|mailto:|#)", url):
            return '<a href="%s" rel="noopener" target="_blank">%s</a>' % (html.escape(url, quote=True), label)
        return label + ' <span class="ref">(' + html.escape(url) + ")</span>"

    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)(?:\s+&quot;[^&]*&quot;)?\)", link, text)
    text = text.replace("&lt;br&gt;", "<br>").replace("&lt;br/&gt;", "<br>").replace("&lt;br /&gt;", "<br>")
    return re.sub("\x00(\\d+)\x00", lambda m: spans[int(m.group(1))], text)


class Doc:
    def __init__(self, path, prefix):
        self.path = path
        self.prefix = prefix
        self.ids = {}
        self.toc = []
        self.meta = {}
        self.title = None
        self.section = "top"

    def anchor(self, raw):
        base = raw
        n = self.ids.get(base, 0) + 1
        self.ids[base] = n
        value = base if n == 1 else "%s-%d" % (base, n)
        return (self.prefix + ":" + value) if self.prefix else value

    def attr(self, raw):
        return ' data-flow-id="%s"' % html.escape(self.anchor(raw), quote=True)

    def id_of(self, text):
        match = ID_RE.match(text.strip())
        return match.group(1) if match else None


def split_front_matter(lines):
    if lines and lines[0].strip() == "---":
        for i in range(1, min(len(lines), 80)):
            if lines[i].strip() == "---":
                meta = {}
                for line in lines[1:i]:
                    if ":" in line and not line.startswith(" "):
                        key, value = line.split(":", 1)
                        meta[key.strip()] = value.strip().strip("'\"")
                return meta, lines[i + 1:]
    return {}, lines


def cells(row):
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|") and not row.endswith("\\|"):
        row = row[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", row)]


def render_list(doc, items, out):
    """items: list of (indent, marker, text, children_lines)."""
    ordered = items[0][1][0].isdigit()
    tag = "ol" if ordered else "ul"
    start = ""
    if ordered:
        first = int(re.match(r"\d+", items[0][1]).group(0))
        if first != 1:
            start = ' start="%d"' % first
    out.append("<%s%s>" % (tag, start))
    for number, (_, marker, text, children) in enumerate(items, 1):
        check = ""
        task = re.match(r"^\[([ xX])\]\s+(.*)$", text)
        if task:
            check = '<span class="box">%s</span> ' % ("&#10003;" if task.group(1) in "xX" else "&#9744;")
            text = task.group(2)
        rid = doc.id_of(text)
        if rid:
            attr = doc.attr(rid)
        elif ordered:
            attr = doc.attr("%s-%s" % (doc.section, re.match(r"\d+", marker).group(0)))
        else:
            attr = ""
        out.append("<li%s>%s%s" % (attr, check, inline(text)))
        if children:
            render_blocks(doc, children, out)
        out.append("</li>")
    out.append("</%s>" % tag)


def render_blocks(doc, lines, out):
    i = 0
    paragraph = []

    def flush():
        if paragraph:
            text = " ".join(s.strip() for s in paragraph)
            rid = doc.id_of(text)
            out.append("<p%s>%s</p>" % (doc.attr(rid) if rid else "", inline(text)))
            paragraph.clear()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            flush()
            i += 1
            continue
        fence = FENCE_RE.match(line)
        if fence:
            flush()
            mark, lang = fence.group(2), fence.group(3)
            body = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith(mark[0] * len(mark)):
                body.append(lines[i])
                i += 1
            i += 1
            cls = ' class="lang-%s"' % html.escape(lang) if lang else ""
            out.append('<div class="scroll"><pre%s><code>%s</code></pre></div>' % (cls, html.escape("\n".join(body))))
            continue
        heading = HEADING_RE.match(line)
        if heading:
            flush()
            level = len(heading.group(1))
            text = heading.group(2)
            rid = doc.id_of(text) or slugify(text)
            if level <= 2:
                doc.section = slugify(text)
            if doc.title is None and level == 1:
                doc.title = re.sub(r"[`*_]", "", text)
            anchor = doc.anchor(rid)
            if level <= 3:
                doc.toc.append((level, re.sub(r"[`*_]", "", text), anchor))
            out.append('<h%d id="%s" data-flow-id="%s">%s</h%d>' % (
                min(level + 1, 6), html.escape(anchor, quote=True), html.escape(anchor, quote=True), inline(text), min(level + 1, 6)))
            i += 1
            continue
        if re.match(r"^\s*([-*_])(\s*\1){2,}\s*$", line):
            flush()
            out.append("<hr>")
            i += 1
            continue
        if stripped.startswith(">"):
            flush()
            quote = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append("<blockquote>")
            render_blocks(doc, quote, out)
            out.append("</blockquote>")
            continue
        if "|" in stripped and i + 1 < len(lines) and TABLE_SEP_RE.match(lines[i + 1]):
            flush()
            head = cells(line)
            i += 2
            out.append('<div class="scroll"><table><thead><tr>')
            out.extend("<th>%s</th>" % inline(c) for c in head)
            out.append("</tr></thead><tbody>")
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                row = cells(lines[i])
                rid = doc.id_of(row[0]) if row else None
                out.append("<tr%s>" % (doc.attr(rid) if rid else ""))
                out.extend("<td>%s</td>" % inline(c) for c in row)
                out.append("</tr>")
                i += 1
            out.append("</tbody></table></div>")
            continue
        item = LIST_RE.match(line)
        if item:
            flush()
            base = len(item.group(1).expandtabs(4))
            items = []
            while i < len(lines):
                current = LIST_RE.match(lines[i])
                if current and len(current.group(1).expandtabs(4)) == base:
                    items.append([base, current.group(2), current.group(3), []])
                    i += 1
                    continue
                if not lines[i].strip():
                    nxt = i + 1
                    if nxt < len(lines) and (len(lines[nxt]) - len(lines[nxt].lstrip()) > base or
                                             (LIST_RE.match(lines[nxt]) and len(LIST_RE.match(lines[nxt]).group(1).expandtabs(4)) == base)):
                        i += 1
                        continue
                    break
                indent = len(lines[i].expandtabs(4)) - len(lines[i].expandtabs(4).lstrip())
                if indent > base and items:
                    child = lines[i].expandtabs(4)[min(indent, base + 2):] if not LIST_RE.match(lines[i]) else lines[i].expandtabs(4)[base + 2:]
                    if not items[-1][3] and not LIST_RE.match(lines[i]) and not FENCE_RE.match(lines[i]):
                        items[-1][2] += " " + lines[i].strip()
                    else:
                        items[-1][3].append(child)
                    i += 1
                    continue
                break
            same_kind = []
            for entry in items:
                if same_kind and same_kind[0][1][0].isdigit() != entry[1][0].isdigit():
                    render_list(doc, same_kind, out)
                    same_kind = []
                same_kind.append(entry)
            if same_kind:
                render_list(doc, same_kind, out)
            continue
        paragraph.append(line)
        i += 1
    flush()


STYLE = """
/* KIND     work: documents to read and review
   POINT    each document as written, every requirement addressable by its id
   PICTURE  none: the text is the content
   COLOUR   paper or night ground, ink, one blue for links and the active section
   LAYOUT   contents beside the text from 1000px, above it below that */
:root{color-scheme:light dark;--bg:#fbfaf7;--ink:#1d1d1f;--muted:#5d5d63;--rule:#dcdad4;--accent:#1f5fbf;--soft:#f0eee8}
@media (prefers-color-scheme:dark){:root{--bg:#141416;--ink:#ececee;--muted:#a3a3ab;--rule:#34343a;--accent:#7fb0ff;--soft:#1e1e22}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
.wrap{max-width:1200px;margin:0 auto;padding:24px 16px 64px;display:grid;grid-template-columns:minmax(0,1fr);gap:24px}
@media (min-width:1000px){.wrap{grid-template-columns:260px minmax(0,1fr)}nav.toc{position:sticky;top:16px;align-self:start;max-height:calc(100vh - 32px);overflow:auto}}
header.top{max-width:1200px;margin:0 auto;padding:24px 16px 0}
header.top h1{font-size:clamp(26px,4vw,40px);line-height:1.2;margin:0 0 6px}
header.top p{margin:0;color:var(--muted)}
nav.toc{font-size:14px;border:1px solid var(--rule);border-radius:6px;padding:12px 14px;background:var(--soft)}
nav.toc ol{list-style:none;margin:0;padding:0}
nav.toc li{margin:2px 0}
nav.toc .l2{padding-left:12px}
nav.toc .l3{padding-left:24px;color:var(--muted)}
nav.toc .doc{font-weight:600;margin-top:10px}
nav.toc a{color:inherit;text-decoration:none}
nav.toc a:hover{color:var(--accent)}
main{min-width:0}
article{border-top:1px solid var(--rule);padding-top:8px;margin-bottom:48px}
article:first-child{border-top:0}
.docmeta{font-size:13px;color:var(--muted);margin:4px 0 16px}
.docmeta span{margin-right:14px}
h2{font-size:30px;line-height:1.25;margin:24px 0 8px}
h3{font-size:22px;line-height:1.3;margin:28px 0 8px}
h4,h5,h6{font-size:17px;margin:20px 0 6px}
p,li{max-width:80ch}
a{color:var(--accent)}
code{font:14px/1.4 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--soft);padding:1px 4px;border-radius:3px}
pre{margin:0;padding:12px;background:var(--soft);border:1px solid var(--rule);border-radius:6px}
pre code{background:none;padding:0}
.scroll{overflow-x:auto;margin:12px 0}
table{border-collapse:collapse;font-size:15px;min-width:60%}
th,td{border-bottom:1px solid var(--rule);padding:6px 10px;text-align:left;vertical-align:top}
th{font-weight:600;border-bottom:2px solid var(--rule)}
blockquote{margin:12px 0;padding:2px 14px;border-left:3px solid var(--rule);color:var(--muted)}
hr{border:0;border-top:1px solid var(--rule);margin:24px 0}
.ref{color:var(--muted);font-size:13px}
.box{color:var(--muted)}
.note{font-size:14px;color:var(--muted);margin-top:6px}
img{max-width:100%}
"""


def render(paths, title, note):
    multi = len(paths) > 1
    articles, tocs = [], []
    used = {}
    for path in paths:
        with open(path, encoding="utf-8") as handle:
            raw = handle.read().replace("\r\n", "\n").split("\n")
        stem = slugify(os.path.splitext(os.path.basename(path))[0])
        n = used.get(stem, 0) + 1
        used[stem] = n
        slug = stem if n == 1 else "%s-%d" % (stem, n)
        doc = Doc(path, slug if multi else "")
        doc.meta, body = split_front_matter(raw)
        out = []
        render_blocks(doc, body, out)
        name = doc.meta.get("title") or doc.title or os.path.basename(path)
        meta = "".join("<span>%s: %s</span>" % (html.escape(k), html.escape(v))
                       for k, v in doc.meta.items() if k in ("status", "created", "updated", "version", "method", "owner") and v)
        art_id = ("doc-" + slug) if multi else "doc"
        articles.append('<article id="%s" data-flow-id="%s">%s%s</article>' % (
            art_id, html.escape(slug if multi else "document", quote=True),
            ('<div class="docmeta"><span>%s</span>%s</div>' % (html.escape(os.path.basename(path)), meta)), "\n".join(out)))
        toc = []
        if multi:
            toc.append('<li class="doc"><a href="#%s">%s</a></li>' % (art_id, html.escape(name)))
        for level, text, anchor in doc.toc:
            if multi and level == 1:
                continue
            toc.append('<li class="l%d"><a href="#%s">%s</a></li>' % (level, html.escape(anchor, quote=True), html.escape(text)))
        tocs.append("\n".join(toc))
    page = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>%s</title><style>%s</style></head><body>"
            "<header class=\"top\" data-flow-id=\"header\"><h1>%s</h1>%s</header>"
            "<div class=\"wrap\"><nav class=\"toc\" aria-label=\"Contents\"><ol>%s</ol></nav><main>%s</main></div>"
            "</body></html>\n") % (
        html.escape(title), STYLE, html.escape(title),
        ('<p class="note">%s</p>' % html.escape(note)) if note else "",
        "\n".join(tocs), "\n".join(articles))
    return page


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", required=True, help="folder to write index.html into")
    parser.add_argument("--title", required=True)
    parser.add_argument("--note", default="", help="one line under the title")
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()
    missing = [f for f in args.files if not os.path.isfile(f)]
    if missing:
        sys.exit("not found: " + ", ".join(missing))
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "index.html"), "w", encoding="utf-8") as handle:
        handle.write(render(args.files, args.title, args.note))
    print(os.path.join(args.out, "index.html"))


if __name__ == "__main__":
    main()
