#!/usr/bin/env python3
"""edit_site.py: the site on this computer, with every piece of text editable.

    python Tools/edit_site.py            then open http://127.0.0.1:8791/

Click a piece of text, change it, save. The change is written to the file the
text comes from (a document under Content/, a designed page under
Website/templates/, Content/library.json or Website/site.json), the site is
rebuilt and the page reloads. Nothing is uploaded: this only changes files on
this computer. The normal build (Tools/build_site.py) is not affected.

Standard library only. It listens on this computer alone.
"""
import json
import re
import sys
import tempfile
import threading
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site as B  # noqa: E402

ROOT = B.ROOT
PORT = 8791
OUT = Path(tempfile.mkdtemp(prefix="site-edit-"))
LOCK = threading.Lock()
UNDO = []          # one entry per save: {path: bytes before the save}
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".png": "image/png",
         ".woff2": "font/woff2", ".woff": "font/woff", ".svg": "image/svg+xml", ".json": "application/json"}


class Refused(Exception):
    pass


# ---------------------------------------------------------------- reading and writing source files
def read(path):
    return path.read_bytes().decode("utf-8")


def write(path, text, like):
    """Write text with the line endings the file had before (like: its old text)."""
    text = text.replace("\r\n", "\n")
    if "\r\n" in like:
        text = text.replace("\n", "\r\n")
    path.write_bytes(text.encode("utf-8"))


def content_file(key):
    if not re.fullmatch(r"[a-z0-9-]+(/[a-z0-9-]+)*", key):
        raise Refused("not a document")
    p = ROOT / "Content" / (key + ".md")
    if not p.is_file():
        raise Refused("no such document")
    return p


def template_file(name):
    if name not in ("index.html", "library.html", "system.html", "incident.html", "diagrams.html"):
        raise Refused("not a designed page")
    return ROOT / "Website" / "templates" / name


# ---------------------------------------------------------------- marking the text of a designed page
INLINE = {"a", "strong", "em", "b", "i", "code", "span", "small", "sup", "sub", "u", "mark", "tspan", "abbr", "kbd"}
VOID = {"br", "img", "meta", "link", "input", "hr", "wbr", "source", "col", "area", "base", "embed", "param", "track"}
MACRO_ONLY = re.compile(r"^(\s*\{\{[^}]*\}\}\s*)+$")


class Marker(HTMLParser):
    """Finds each element that holds text directly, with the place of its contents in the file."""

    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text = text
        self.starts = [0]
        for ln in text.split("\n")[:-1]:
            self.starts.append(self.starts[-1] + len(ln) + 1)
        self.stack = [{"tag": "", "text": False, "block": True, "found": []}]
        self.feed(text)
        self.close()
        while len(self.stack) > 1:
            self.shut(len(self.text), len(self.text))
        self.found = self.stack[0]["found"]

    def here(self):
        line, col = self.getpos()
        return self.starts[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        if tag not in INLINE:
            self.stack[-1]["block"] = True
        at = self.here()
        self.stack.append({"tag": tag, "open": at, "inner": at + len(self.get_starttag_text()),
                           "text": False, "block": False, "found": []})

    def handle_startendtag(self, tag, attrs):
        if tag not in VOID and tag not in INLINE:
            self.stack[-1]["block"] = True

    def handle_endtag(self, tag):
        if tag in VOID or not any(n["tag"] == tag for n in self.stack[1:]):
            return
        at = self.here()
        while self.stack[-1]["tag"] != tag:        # an element left open: it ends here
            self.shut(at, at)
        self.shut(at, self.text.index(">", at) + 1)

    def shut(self, inner_end, outer_end):
        n = self.stack.pop()
        found = n["found"]
        if n["tag"] in ("style", "script"):
            found = []
        elif n["text"] and not n["block"]:
            body = self.text[n["inner"]:inner_end]
            found = [] if MACRO_ONLY.match(body) else [(n["open"], len(n["tag"]), n["inner"], inner_end, outer_end)]
        self.stack[-1]["found"].extend(found)

    def handle_data(self, data):
        if data.strip():
            self.stack[-1]["text"] = True

    def handle_entityref(self, name):
        self.stack[-1]["text"] = True

    handle_charref = handle_entityref


def mark_template(name, raw):
    for start, taglen, a, b, end in sorted(Marker(raw).found, reverse=True):
        at = start + 1 + taglen
        raw = raw[:at] + f' data-ed="tpl|{name}|{a}|{b}|{start}|{end}"' + raw[at:]
    return raw


# ---------------------------------------------------------------- one piece of text: read it, change it
def lib_get(lib, path):
    node = lib
    for part in path.split("."):
        node = node[int(part)] if part.isdigit() else node[part]
    return node


def lookup(ref):
    """-> (kind, label, current source text, can it be removed)"""
    kind, _, rest = ref.partition("|")
    if kind == "md":
        key, a, b = rest.split("|")
        lines = read(content_file(key)).replace("\r\n", "\n").split("\n")
        return kind, f"Content/{key}.md", "\n".join(lines[int(a):int(b)]).rstrip("\n"), True
    if kind == "meta":
        key, field = rest.split("|")
        meta, _ = B.front_matter(read(content_file(key)).replace("\r\n", "\n"))
        return kind, f"Content/{key}.md ({field})", str(meta.get(field, "")), False
    if kind == "lib":
        return kind, "Content/library.json", str(lib_get(json.loads(read(ROOT / "Content" / "library.json")), rest)), False
    if kind == "cfg":
        return kind, "Website/site.json", str(json.loads(read(ROOT / "Website" / "site.json")).get(rest, "")), False
    if kind == "tpl":
        name, a, b, _, _ = rest.split("|")
        return kind, f"Website/templates/{name}", read(template_file(name)).replace("\r\n", "\n")[int(a):int(b)], True
    raise Refused("unknown kind of text")


def mark_hand(key, changed):
    """A document changed by hand must not be overwritten by the scripted cleaning pass."""
    p = ROOT / "Private" / "sources.json"
    if not p.is_file():
        return
    old = read(p)
    data = json.loads(old)
    for d in data.get("documents", []):
        if f"{d.get('folder')}/{d.get('slug')}" == key and d.get("method") == "script":
            d["method"] = "hand"
            changed[p] = p.read_bytes()
            write(p, json.dumps(data, indent=1, ensure_ascii=False) + "\n", old)


def apply(ref, old, new, remove):
    """Change one piece of text. Returns {path: bytes before}, so the save can be undone."""
    kind, _, rest = ref.partition("|")
    _, _, now, removable = lookup(ref)
    if now != old:
        raise Refused("This text has changed since the page was loaded. The page will reload; try again.")
    if remove and not removable:
        raise Refused("This one cannot be removed here, only reworded.")
    new = new.replace("\r\n", "\n").strip("\n")
    changed = {}

    def put(path, text, like):
        changed.setdefault(path, path.read_bytes())
        write(path, text, like)

    if kind == "md":
        key, a, b = rest.split("|")
        a, b = int(a), int(b)
        p = content_file(key)
        was = read(p)
        lines = was.replace("\r\n", "\n").split("\n")
        if remove or not new.strip():
            while b < len(lines) and not lines[b].strip():      # take the blank lines after it too
                b += 1
            lines[a:b] = []
        else:
            tail = []
            while b > a and not lines[b - 1].strip():           # keep the blank lines that ended the block
                b -= 1
                tail.append("")
            lines[a:b] = new.split("\n")
        put(p, "\n".join(lines), was)
        mark_hand(key, changed)
    elif kind == "meta":
        key, field = rest.split("|")
        if "\n" in new or not new.strip():
            raise Refused("This one is a single line and cannot be empty.")
        p = content_file(key)
        was = read(p)
        text = was.replace("\r\n", "\n")
        end = text.index("\n---", 4)
        head, body = text[:end], text[end:]
        head, n = re.subn(rf"(?m)^{re.escape(field)}:.*$", lambda m: f"{field}: {json.dumps(new, ensure_ascii=False)}", head, count=1)
        if not n:
            raise Refused("That line is not in the document's header.")
        if field == "title":                                    # the same title is repeated in three places
            body = re.sub(rf"(?m)^# {re.escape(old)}\s*$", lambda m: "# " + new, body, count=1)
            head = re.sub(rf"(?m)^row: {re.escape(json.dumps(old, ensure_ascii=False))}$",
                          lambda m: "row: " + json.dumps(new, ensure_ascii=False), head, count=1)
            lp = ROOT / "Content" / "library.json"
            lwas = read(lp)
            lib = json.loads(lwas)
            hit = False
            for s in lib["shelves"]:
                for r in s["rows"]:
                    if r.get("title") == old and key in r.get("docs", []):
                        r["title"], hit = new, True
            if hit:
                put(lp, json.dumps(lib, indent=1, ensure_ascii=False) + "\n", lwas)
        put(p, head + body, was)
        mark_hand(key, changed)
    elif kind == "lib":
        if "\n" in new or not new.strip():
            raise Refused("This one is a single line and cannot be empty.")
        p = ROOT / "Content" / "library.json"
        was = read(p)
        lib = json.loads(was)
        parent, _, last = rest.rpartition(".")
        lib_get(lib, parent)[last] = new
        put(p, json.dumps(lib, indent=1, ensure_ascii=False) + "\n", was)
    elif kind == "cfg":
        if "\n" in new:
            raise Refused("This one is a single line.")
        p = ROOT / "Website" / "site.json"
        was = read(p)
        cfg = json.loads(was)
        cfg[rest] = new
        put(p, json.dumps(cfg, indent=1, ensure_ascii=False) + "\n", was)
    elif kind == "tpl":
        name, a, b, start, end = rest.split("|")
        p = template_file(name)
        was = read(p)
        text = was.replace("\r\n", "\n")
        if remove:
            a, b = int(start), int(end)
            if text[b:b + 1] == "\n" and (a == 0 or text[a - 1] == "\n"):
                b += 1
            text = text[:a] + text[b:]
        else:
            text = text[:int(a)] + new + text[int(b):]
        put(p, text, was)
    return changed


def rebuild():
    B.EDIT, B.TEMPLATE_HOOK, B.SITE = True, mark_template, OUT / "site"
    B.CFG = json.loads(read(ROOT / "Website" / "site.json"))
    B.build()


def restore(changed):
    for path, data in changed.items():
        path.write_bytes(data)


# ---------------------------------------------------------------- the editor the pages get
EDITOR = r"""
<style>
[data-ed]{cursor:text}
[data-ed].ed-hover{outline:2px dashed #1d46c4;outline-offset:3px}
[data-ed].ed-open{outline:2px solid #c4571d;outline-offset:3px;background:rgba(196,87,29,.08)}
#ed-pen{position:absolute;z-index:9998;display:none;font:600 12px/1 system-ui,sans-serif;background:#1d46c4;color:#fff;border:0;border-radius:4px;padding:5px 8px;cursor:pointer}
#ed-bar{position:fixed;z-index:9997;left:14px;bottom:14px;font:13px/1.3 system-ui,sans-serif;background:#15181c;color:#f5f6f3;border-radius:8px;padding:8px 12px;box-shadow:0 4px 18px rgba(0,0,0,.25);display:flex;gap:10px;align-items:center}
#ed-bar button,#ed-panel button{font:600 13px system-ui,sans-serif;border:0;border-radius:5px;padding:7px 12px;cursor:pointer}
#ed-bar button{background:#3a4048;color:#fff}
#ed-bar button:disabled{opacity:.4;cursor:default}
#ed-panel{position:fixed;z-index:9999;left:0;right:0;bottom:0;background:#fff;border-top:3px solid #c4571d;box-shadow:0 -8px 30px rgba(0,0,0,.25);padding:12px 18px 14px;display:none;font:14px system-ui,sans-serif;color:#15181c}
#ed-panel .top{display:flex;justify-content:space-between;gap:12px;margin-bottom:8px;color:#5a6068;font-size:12px}
#ed-panel textarea{width:100%;box-sizing:border-box;min-height:120px;max-height:55vh;font:15px/1.5 Inter,system-ui,sans-serif;padding:10px;border:1px solid #b8bcc2;border-radius:6px;resize:vertical;color:#15181c}
#ed-panel .row{display:flex;gap:10px;margin-top:10px;align-items:center}
#ed-save{background:#1d46c4;color:#fff}#ed-cancel{background:#e4e6e1;color:#15181c}#ed-del{background:#fff;color:#a3261a;border:1px solid #a3261a!important;margin-left:auto}
#ed-msg{color:#a3261a;font-size:13px}
</style>
<div id="ed-bar"><span>Editing copy. Click any text to change it.</span><button id="ed-undo" disabled>Undo last save</button></div>
<button id="ed-pen">Edit</button>
<div id="ed-panel"><div class="top"><span id="ed-where"></span><span>Ctrl+Enter saves, Esc cancels</span></div>
<textarea id="ed-text" spellcheck="true"></textarea>
<div class="row"><button id="ed-save">Save</button><button id="ed-cancel">Cancel</button><span id="ed-msg"></span><button id="ed-del">Remove this piece</button></div></div>
<script>
(function(){
var $=function(i){return document.getElementById(i)},pen=$('ed-pen'),panel=$('ed-panel'),box=$('ed-text'),cur=null,old=null,hov=null;
var y=sessionStorage.getItem('ed-y');if(y){sessionStorage.removeItem('ed-y');addEventListener('load',function(){setTimeout(function(){scrollTo(0,+y)},60)})}
fetch('/_state').then(function(r){return r.json()}).then(function(s){$('ed-undo').disabled=!s.undo});
function own(t){return t&&t.closest&&!t.closest('#ed-panel,#ed-bar,#ed-pen')?t.closest('[data-ed]'):null}
document.addEventListener('mouseover',function(e){var el=own(e.target);if(e.target===pen||!el||el===hov)return;
 if(hov)hov.classList.remove('ed-hover');hov=el;el.classList.add('ed-hover');
 var r=el.getBoundingClientRect();pen.style.display='block';pen.style.left=(Math.max(0,r.right-46)+scrollX)+'px';pen.style.top=(r.top+scrollY-22)+'px'});
pen.addEventListener('click',function(e){e.preventDefault();if(hov)open(hov)});
document.addEventListener('click',function(e){var el=own(e.target);if(!el)return;
 if(e.target.closest('a'))return;if(String(getSelection())) return;e.preventDefault();open(el)});
function open(el){close();cur=el;el.classList.add('ed-open');$('ed-msg').textContent='';
 fetch('/_src?ref='+encodeURIComponent(el.dataset.ed)).then(function(r){return r.json()}).then(function(s){
  if(s.error){alert(s.error);close();return}
  old=s.text;box.value=s.text;$('ed-where').textContent=s.label;$('ed-del').style.display=s.removable?'':'none';
  panel.style.display='block';document.body.style.paddingBottom=panel.offsetHeight+'px';
  box.style.height='auto';box.style.height=Math.min(box.scrollHeight+4,innerHeight*.55)+'px';box.focus();
  var r=el.getBoundingClientRect();if(r.bottom>innerHeight-panel.offsetHeight-20)scrollBy(0,r.bottom-(innerHeight-panel.offsetHeight-40))})}
function close(){if(cur)cur.classList.remove('ed-open');cur=null;panel.style.display='none';document.body.style.paddingBottom=''}
function send(path,body){$('ed-msg').textContent='Saving...';
 fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})}).then(function(r){return r.json()}).then(function(s){
  if(s.error){$('ed-msg').textContent=s.error;if(!panel.offsetHeight)alert(s.error);if(s.reload){sessionStorage.setItem('ed-y',scrollY);setTimeout(function(){location.reload()},1800)}return}
  sessionStorage.setItem('ed-y',scrollY);location.reload()})}
function save(del){if(!cur)return;if(del&&!confirm('Remove this piece from the page?'))return;
 if(!del&&box.value===old){close();return}
 send('/_save',{ref:cur.dataset.ed,old:old,text:box.value,remove:!!del})}
$('ed-save').onclick=function(){save(false)};$('ed-del').onclick=function(){save(true)};$('ed-cancel').onclick=close;
$('ed-undo').onclick=function(){send('/_undo')};
box.addEventListener('keydown',function(e){if(e.key==='Escape')close();if(e.key==='Enter'&&(e.ctrlKey||e.metaKey))save(false)});
})();
</script>
"""


# ---------------------------------------------------------------- the server
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def local(self):
        host = self.headers.get("Host", "")
        origin = self.headers.get("Origin")
        ok = (f"127.0.0.1:{PORT}", f"localhost:{PORT}")
        return host in ok and (origin is None or origin in tuple("http://" + h for h in ok))

    def reply(self, data, kind="application/json", code=200):
        if not isinstance(data, bytes):
            data = json.dumps(data).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self.local():
            return self.reply({"error": "local only"}, code=403)
        url = urlparse(self.path)
        if url.path == "/_state":
            return self.reply({"undo": len(UNDO)})
        if url.path == "/_src":
            try:
                with LOCK:
                    _, label, text, removable = lookup(parse_qs(url.query)["ref"][0])
                return self.reply({"text": text, "label": label, "removable": removable})
            except Exception as e:  # a bad or stale mark: say so, the page reloads
                return self.reply({"error": f"Could not read that text ({e}). Reload the page."})
        path = url.path.lstrip("/") or "index.html"
        f = (OUT / "site" / path).resolve()
        if (OUT / "site").resolve() not in f.parents or not f.is_file():
            return self.reply(b"not found", "text/plain", 404)
        data = f.read_bytes()
        if f.suffix == ".html":
            data = data.replace(b"</body>", EDITOR.encode("utf-8") + b"</body>")
        self.reply(data, TYPES.get(f.suffix, "application/octet-stream"))

    def do_POST(self):
        if not self.local() or self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.reply({"error": "local only"}, code=403)
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        with LOCK:
            if self.path == "/_undo":
                if not UNDO:
                    return self.reply({"error": "Nothing to undo."})
                restore(UNDO.pop())
                rebuild()
                return self.reply({"ok": True})
            if self.path != "/_save":
                return self.reply({"error": "unknown"}, code=404)
            changed = {}
            try:
                changed = apply(body["ref"], body["old"], body.get("text", ""), bool(body.get("remove")))
                rebuild()
            except Refused as e:
                return self.reply({"error": str(e), "reload": "changed since" in str(e)})
            except (Exception, SystemExit) as e:     # the site no longer builds with this change: put it back
                restore(changed)
                rebuild()
                return self.reply({"error": f"Not saved, the site would not build with it: {e}"})
            UNDO.append(changed)
            return self.reply({"ok": True})


if __name__ == "__main__":
    rebuild()
    print(f"edit_site: open http://127.0.0.1:{PORT}/   (Ctrl+C stops it; nothing is uploaded)", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
