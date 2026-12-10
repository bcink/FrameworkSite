#!/usr/bin/env python3
"""build_site.py: builds the static site into Website/site/.

    python Tools/build_site.py

Standard library only, on purpose: no install and nothing to download. It reads

    Website/site.json          the site name and its outside links
    Website/templates/*.html   the five designed pages
    Website/templates/site.css the shared look
    Content/library.json       the library's shelves and rows
    Content/**/*.md            one cleaned document per file, with a source header

and writes one page per template plus one page per cleaned document, all
linked from the library. Rows marked "to write" are listed without a page.
It ends by checking every link in the built site; a broken one fails the build.
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "Website" / "site"
TPL = ROOT / "Website" / "templates"
CFG = json.loads((ROOT / "Website" / "site.json").read_text(encoding="utf-8"))
VENDOR = ROOT / "Website" / "vendor"  # third-party files served with the site: fonts and the diagram renderer
MENU = [("index.html", "Start here"), ("library.html", "Library"), ("system.html", "The system"),
        ("diagrams.html", "Diagrams"), ("incidents.html", "Incidents")]
EDIT = False            # set by Tools/edit_site.py: mark each piece of text with where it comes from
TEMPLATE_HOOK = None    # set by Tools/edit_site.py: marks the text of a designed page


def ed(ref):
    """In the local editing copy, the mark that says which source text an element shows. Nothing in a normal build."""
    return f' data-ed="{html.escape(ref, quote=True)}"' if EDIT else ""


PLACEHOLDER = re.compile(r"\[(?:OPERATOR'S WORDS|[A-Z][A-Z0-9 ':,.-]{2,})\]")


# ---------------------------------------------------------------- markdown
def esc(s):
    return html.escape(s, quote=False)


def slug(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s or "section"


def inline(text):
    codes = []

    def keep(m):
        codes.append("<code>" + esc(m.group(2)) + "</code>")
        return f"\x00{len(codes) - 1}\x00"
    text = re.sub(r"(`+)(.+?)\1", keep, text)
    text = esc(text)

    def link(m):
        label, url = m.group(1), m.group(2).strip()
        if url.startswith("&lt;") and url.endswith("&gt;"):
            url = url[4:-4]
        if not re.match(r"^[a-z]+:", url) and not url.startswith("#"):
            url = re.sub(r"\.md(?=$|#)", ".html", url)
        return f'<a href="{html.escape(html.unescape(url), quote=True)}">{label}</a>'
    text = re.sub(r"(?<!\!)\[([^\]\n]+)\]\(([^)\s]+)\)", link, text)
    text = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]|]+)\]\]", r"\1", text)          # wikilinks: keep the label
    text = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", text)
    text = PLACEHOLDER.sub(lambda m: f'<span class="mark">{m.group(0)}</span>', text)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)


LIST_RX = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")


def render_list(lines):
    """lines: consecutive list lines and their indented continuations."""
    out, stack = [], []          # stack of (indent, tag)
    for raw in lines:
        m = LIST_RX.match(raw)
        if not m:
            out.append(" " + inline(raw.strip()))
            continue
        indent = len(m.group(1).replace("\t", "    "))
        tag = "ul" if m.group(2) in "-*+" else "ol"
        while stack and indent < stack[-1][0]:
            out.append(f"</li></{stack.pop()[1]}>")
        if stack and indent == stack[-1][0]:
            out.append("</li>")
            if stack[-1][1] != tag:
                out.append(f"</{stack.pop()[1]}>")
                stack.append((indent, tag))
                out.append(f"<{tag}>")
        else:
            stack.append((indent, tag))
            out.append(f"<{tag}>")
        out.append("<li>" + inline(m.group(3)))
    while stack:
        out.append(f"</li></{stack.pop()[1]}>")
    return "".join(out)


def cells(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line)]


def md_to_html(text, mark=None):
    """mark: (document key, line number of the text's first line in its file), given only in the local editing copy."""
    lines = text.replace("\r\n", "\n").split("\n")
    out, i, n, used, has_mermaid = [], 0, len(lines), {}, False
    done, at = 0, 0

    def note():                # tag the block the last pass added with the lines it came from
        nonlocal done
        if mark and len(out) > done:
            out[done] = re.sub(r"^<(\w+)", lambda m: m.group(0) + ed(f"md|{mark[0]}|{mark[1] + at}|{mark[1] + i}"), out[done], count=1)
        done = len(out)

    def hid(t):
        base = slug(t)
        used[base] = used.get(base, 0) + 1
        return base if used[base] == 1 else f"{base}-{used[base]}"
    while i < n:
        note()
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        at = i
        m = re.match(r"^\s*(```+|~~~+)\s*([\w-]*)\s*$", line)
        if m:
            fence, lang, j = m.group(1), m.group(2), i + 1
            buf = []
            while j < n and not lines[j].strip().startswith(fence[:3]):
                buf.append(lines[j])
                j += 1
            code = esc("\n".join(buf))
            if lang == "mermaid":
                has_mermaid = True
                out.append(f'<pre class="mermaid">{code}</pre>')
            else:
                out.append(f"<pre><code>{code}</code></pre>")
            i = j + 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if m:
            lvl, body = len(m.group(1)), inline(m.group(2))
            out.append(f'<h{lvl} id="{hid(body)}">{body}</h{lvl}>')
            i += 1
            continue
        if re.match(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$", line):
            out.append("<hr>")
            i += 1
            continue
        if line.lstrip().startswith("|") and i + 1 < n and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            head = cells(line)
            j = i + 2
            rows = []
            while j < n and lines[j].lstrip().startswith("|"):
                rows.append(cells(lines[j]))
                j += 1
            t = ['<div class="tbox"><table><thead><tr>'] + [f"<th>{inline(c)}</th>" for c in head] + ["</tr></thead><tbody>"]
            for r in rows:
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            i = j
            continue
        if LIST_RX.match(line):
            j, buf = i, []
            while j < n:
                if LIST_RX.match(lines[j]):
                    buf.append(lines[j])
                elif lines[j].strip() and lines[j].startswith((" ", "\t")):
                    if re.match(r"^\s*(```|~~~)", lines[j]):
                        break
                    buf.append(lines[j])
                elif not lines[j].strip() and j + 1 < n and (LIST_RX.match(lines[j + 1]) and
                                                             (lines[j + 1].startswith((" ", "\t")) or LIST_RX.match(buf[0]).group(1) == LIST_RX.match(lines[j + 1]).group(1))):
                    pass
                else:
                    break
                j += 1
            out.append(render_list(buf))
            i = j
            continue
        if line.lstrip().startswith(">"):
            j, buf = i, []
            while j < n and lines[j].lstrip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[j]))
                j += 1
            out.append("<blockquote><p>" + inline(" ".join(buf)) + "</p></blockquote>")
            i = j
            continue
        if re.match(r"^\s*<!--", line):
            j = i
            while j < n and "-->" not in lines[j]:
                j += 1
            i = j + 1
            continue
        j, buf = i, []
        while j < n and lines[j].strip() and not re.match(r"^(#{1,6}\s|\s*(```|~~~)|\s*>)", lines[j]) \
                and not LIST_RX.match(lines[j]) and not (lines[j].lstrip().startswith("|") and j + 1 < n and re.match(r"^\s*\|?\s*:?-{2,}", lines[j + 1])):
            buf.append(lines[j].strip())
            j += 1
        if not buf:                       # a line no rule took: show it as it is
            buf, j = [line.strip()], i + 1
        out.append("<p>" + inline(" ".join(buf)) + "</p>")
        i = j
    note()
    return "\n".join(out), has_mermaid


def front_matter(text):
    meta = {}
    if text.startswith("---\n"):
        end = text.index("\n---", 4)
        for ln in text[4:end].split("\n"):
            k, _, v = ln.partition(":")
            v = v.strip()
            try:
                meta[k.strip()] = json.loads(v)
            except ValueError:
                meta[k.strip()] = v
        text = text[end + 4:].lstrip("\n")
    return meta, text


# ---------------------------------------------------------------- pages
def pending(label, key, cls="", style=""):
    """A link from the site settings. One that is not set yet is left off the page, so nothing leads nowhere."""
    url = CFG["links"].get(key, "")
    if url:
        return f'<a href="{html.escape(url, quote=True)}" class="{cls}" style="{style}">{label}</a>'
    return ""


def share_tags(title, page):
    """Link-preview tags, so a shared link shows a title, a line and a picture. Needs the site's public address."""
    base = CFG.get("site_url", "")
    if not base:
        return ""
    q = lambda s: html.escape(s, quote=True)
    full = f"{title} | {CFG['site_name']}"
    if page == "index.html":
        full = f"{CFG['site_name']}: {CFG.get('tagline', '')}"
    url = base + ("" if page == "index.html" else page)
    return "".join(f'<meta property="og:{k}" content="{q(v)}">\n' for k, v in (
        ("type", "website"), ("site_name", CFG["site_name"]), ("title", full),
        ("description", CFG.get("description", "")), ("url", url), ("image", base + "preview.png"),
        ("image:width", "1200"), ("image:height", "627"),
        ("image:alt", CFG["site_name"] + ": " + CFG.get("tagline", "")))) + \
        '<meta name="twitter:card" content="summary_large_image">\n'


def shell(title, body, active, depth=0, extra_head="", mermaid=False, page=""):
    up = "../" * depth
    nav = "".join(f'<a href="{up}{h}"{" class=\"on\"" if h == active else ""}>{t}</a>' for h, t in MENU)
    game = pending("See the game", "GAME SITE LINK")
    script = ""
    if mermaid:
        script = (f'<script src="{up}vendor/mermaid.min.js"></script>'
                  '<script>mermaid.initialize({startOnLoad:true,theme:"neutral",securityLevel:"strict"});</script>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="description" content="{html.escape(CFG.get('description', ''), quote=True)}">
<title>{esc(title)} | {esc(CFG['site_name'])}</title>
<link rel="stylesheet" href="{up}vendor/fonts.css">
<link rel="stylesheet" href="{up}site.css">
{share_tags(title, page)}{extra_head}</head>
<body>
<header class="site-head"><div class="wrap">
<a class="site-name" href="{up}index.html">{esc(CFG['site_name'])}</a>
{'' if CFG.get('method_name', '') == CFG['site_name'] else '<span class="method">' + esc(CFG.get('method_name', '')) + '</span>'}
<nav class="nav">{nav}</nav>
</div></header>
{body}
<footer class="site-foot"><div class="wrap">
<div style="max-width:560px"><strong style="color:#15181c">{esc(CFG.get('method_name', ''))}:</strong> <span{ed('cfg|tagline')}>{esc(CFG.get('tagline', ''))}</span>.<br><strong style="color:#15181c">The game this builds:</strong> <span{ed('cfg|footer_game')}>{esc(CFG.get('footer_game', ''))}</span> {game}</div>
<div><span{ed('cfg|footer_free')}>{esc(CFG.get('footer_free', ''))}</span> {esc(CFG['licence'])}<br><span{ed('cfg|day_note')}>{esc(CFG.get('day_note', ''))}</span></div>
<div style="flex-basis:100%">The info here was a lot of work and so is what it came from.<br>If any of this was helpful to you, you can <a href="https://buymeacoffee.com/bcink">buy me a coffee</a>.</div>
</div></footer>
{script}</body>
</html>
"""


def library_html(lib, docs):
    out = ['<div class="cols" style="margin-top:40px">']
    for si, shelf in enumerate(lib["shelves"]):
        at = f"lib|shelves.{si}."
        take = shelf.get("take_with_you")
        sec_style = ' style="background:#e8ecf7;border-color:#b9c5ea"' if take else ""
        row_style = ' style="border-color:#c9d2ee"' if take else ""
        out.append(f'<section class="sec"{sec_style} id="{slug(shelf["kicker"])}">')
        out.append(f'<div class="kicker"{ed(at + "kicker")}>{esc(shelf["kicker"])}</div><h2{ed(at + "title")}>{esc(shelf["title"])}</h2><p{ed(at + "blurb")}>{esc(shelf["blurb"])}</p>')
        for ri, row in enumerate(shelf["rows"]):
            tag = esc(row.get("tag", row["status"]))
            tag_html = "" if tag == "exists" else f'<span class="tag">{tag}</span>'
            rt = ed(f"{at}rows.{ri}.title")
            if row["status"] == "to write":
                out.append(f'<div class="row"{row_style}><span class="towrite"{rt}>{esc(row["title"])}</span><span class="tag new">to write</span></div>')
                continue
            targets = row.get("docs", [])
            if row.get("href"):
                href = row["href"]
            elif len(targets) == 1:
                href = docs[targets[0]]["href"]
            else:
                href = None
            if href:
                out.append(f'<div class="row"{row_style}><a href="{href}"{rt}>{esc(row["title"])}</a>{tag_html}</div>')
            else:
                out.append(f'<div class="row"{row_style}><span style="font-weight:500"{rt}>{esc(row["title"])}</span>{tag_html}</div>')
            if len(targets) > 1 or (row.get("href") and targets):
                out.append('<div class="sub">' + "".join(
                    f'<a href="{docs[t]["href"]}">{esc(docs[t]["title"])}</a>' for t in targets) + "</div>")
        out.append("</section>")
    out.append("</div>")
    return "\n".join(out)


def fill(template, lib, docs):
    t = template
    t = t.replace("{{SHELVES}}", library_html(lib, docs))
    t = t.replace("{{SITE_NAME}}", esc(CFG["site_name"]))
    t = t.replace("{{METHOD}}", esc(CFG.get("method_name", ""))).replace("{{TAGLINE}}", esc(CFG.get("tagline", "")))

    # a block that only makes sense once a link is set: {{IF:REPO LINK}} ... {{END}}
    t = re.sub(r"\{\{IF:([A-Z ]+)\}\}\n?(.*?)\{\{END\}\}\n?",
               lambda m: m.group(2) if CFG["links"].get(m.group(1)) else "", t, flags=re.S)

    def pend(m):
        return pending(m.group(2), m.group(1), style=m.group(3) or "")
    return re.sub(r"\{\{PENDING:([A-Z ]+)\|([^|}]+)(?:\|([^}]*))?\}\}", pend, t)


def build():
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True)
    shutil.copyfile(TPL / "site.css", SITE / "site.css")
    shutil.copyfile(TPL / "preview.png", SITE / "preview.png")  # the picture a shared link shows
    shutil.copytree(VENDOR, SITE / "vendor", ignore=shutil.ignore_patterns("*.md", "checksums.json"))
    lib = json.loads((ROOT / "Content" / "library.json").read_text(encoding="utf-8"))

    # one page per cleaned document
    docs, pages = {}, 0
    for md in sorted((ROOT / "Content").rglob("*.md")):
        rel = md.relative_to(ROOT / "Content")
        whole = md.read_text(encoding="utf-8")
        meta, body = front_matter(whole)
        key = str(rel.with_suffix("")).replace("\\", "/")
        docs[key] = {"href": "library/" + key + ".html", "title": meta.get("title", rel.stem), "meta": meta, "body": body,
                     "line": whole[:len(whole) - len(body)].count("\n")}
    listed = {t for s in lib["shelves"] for r in s["rows"] for t in r.get("docs", [])}
    for key in sorted(set(docs) - listed):
        raise SystemExit(f"build_site: Content/{key}.md is not linked from Content/library.json")
    for key in sorted(listed - set(docs)):
        raise SystemExit(f"build_site: library.json names a document that does not exist: {key}")
    for key, d in docs.items():
        meta = d["meta"]
        body_html, has_mermaid = md_to_html(d["body"], (key, d["line"]) if EDIT else None)
        # the page title is already shown; drop a first heading that repeats it
        body_html = re.sub(r"^<h1[^>]*>.*?</h1>\n?", "", body_html, count=1) if d["body"].lstrip().startswith("# ") else body_html
        src = (f'<div class="srcbox"><dl><dt>Source</dt><dd><span{ed(f"meta|{key}|source")}>{esc(str(meta.get("source", "")))}</span> (<span{ed(f"meta|{key}|source_set")}>{esc(str(meta.get("source_set", "")))}</span>)</dd>'
               f'<dt>How it was made</dt><dd{ed(f"meta|{key}|method")}>{esc(str(meta.get("method", "")))}</dd></dl></div>')
        page = (f'<div class="wrap doc-wrap"><p class="crumb"><a href="../../library.html">Library</a> / shelf {esc(str(meta.get("shelf", "")))}</p>'
                f'<h1 class="doc-title"{ed(f"meta|{key}|title")}>{esc(d["title"])}</h1>{src}<article class="doc">{body_html}</article></div>')
        out = SITE / d["href"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(shell(d["title"], page, "library.html", depth=2, mermaid=has_mermaid, page=d["href"]), encoding="utf-8", newline="\n")
        pages += 1

    # the five designed pages
    for name in ("index", "library", "system", "incident", "diagrams"):
        raw = (TPL / f"{name}.html").read_text(encoding="utf-8")
        if TEMPLATE_HOOK:
            raw = TEMPLATE_HOOK(f"{name}.html", raw)
        title = re.search(r"<!-- title: (.*?) -->", raw).group(1)
        raw = re.sub(r"<!-- title: .*? -->\n", "", raw, count=1)
        style = re.search(r"<style>.*?</style>\n", raw, re.S)
        head = style.group(0) if style else ""
        raw = raw.replace(head, "", 1)
        active = "incidents.html" if name == "incident" else f"{name}.html"
        (SITE / f"{name}.html").write_text(shell(title, fill(raw, lib, docs), active, extra_head=head, page=f"{name}.html"), encoding="utf-8", newline="\n")
        pages += 1
    # the incident index: every row of the incident shelf, so the menu leads to all of them
    si, shelf = next((n, s) for n, s in enumerate(lib["shelves"]) if "incident" in s["title"].lower())
    cards = []
    for ri, r in enumerate(shelf["rows"]):
        if r.get("docs"):
            d = docs[r["docs"][0]]
            href = d["href"]
            para = next((b for b in re.split(r"\n\s*\n", d["body"]) if b.strip() and not b.lstrip().startswith(("#", "|", "-", "`"))), "")
            para = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", " ".join(para.split()))
            blurb = esc(re.sub(r"[*`]", "", para))
        else:
            href, blurb = r["href"], esc(r.get("blurb", ""))
        cards.append(f'<a class="inc-card" href="{href}"><h2{ed(f"lib|shelves.{si}.rows.{ri}.title")}>{esc(r["title"])}</h2><p>{blurb}</p></a>')
    body = (f'<div class="wrap doc-wrap"><h1 class="doc-title"{ed(f"lib|shelves.{si}.title")}>{esc(shelf["title"])}</h1>'
            f'<p class="inc-lede"><span{ed(f"lib|shelves.{si}.blurb")}>{esc(shelf["blurb"])}</span> {len(cards)} so far.</p>{"".join(cards)}</div>')
    (SITE / "incidents.html").write_text(shell("Incidents", body, "incidents.html", page="incidents.html"), encoding="utf-8", newline="\n")
    return pages + 1


# ---------------------------------------------------------------- link check
def check_links():
    bad, count = [], 0
    ids = {}
    for f in SITE.rglob("*.html"):
        ids[f] = set(re.findall(r'\bid="([^"]+)"', f.read_text(encoding="utf-8")))
    for f in SITE.rglob("*.html"):
        for href in re.findall(r'<(?:a|link)\b[^>]*\bhref="([^"]*)"', f.read_text(encoding="utf-8")):
            href = html.unescape(href)
            count += 1
            if href in set(v for v in CFG["links"].values() if v):
                continue  # a link the site settings name on purpose
            if re.match(r"^(https?:|mailto:)", href):
                bad.append((f, href, "external link (only those in the site settings are expected)"))
                continue
            path, _, frag = href.partition("#")
            target = (f.parent / path).resolve() if path else f
            if not target.exists():
                bad.append((f, href, "file not found"))
            elif frag and target.suffix == ".html" and frag not in ids.get(target, ids.get(Path(target), set())):
                bad.append((f, href, "anchor not found"))
    return count, bad


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    n = build()
    count, bad = check_links()
    for f, href, why in bad:
        print(f"BROKEN {f.relative_to(SITE)}: {href} ({why})")
    print(f"build_site: {n} pages in Website/site; {count} links checked, {len(bad)} broken")
    sys.exit(1 if bad else 0)
