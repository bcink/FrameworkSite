#!/usr/bin/env python3
"""check_clean.py: the cleaning checker for FrameworkSite.

Reads every text file under the paths given and reports anything the
cleaning rules forbid in published text (README.md lists them).

    python Tools/check_clean.py Content Website/site
    python Tools/check_clean.py --summary <path> ...   (counts only)
    python Tools/check_clean.py --tracked    every file git tracks (the commit and push guard)
    python Tools/check_clean.py --history    every commit on every ref: messages and changes

Exit code 0 when clean, 1 when anything is found.

The word lists (names, machines, hosts, other projects) live in
Private/private_terms.json. The Private folder is git-ignored and is never
uploaded anywhere. Without it (a fresh copy of the repository) the checker
still runs its built-in patterns and says that the word lists are absent.
The figure check reads Content/figures.json: every number on a designed page needs an entry.

This file holds the built-in patterns themselves, so --tracked and --history
read it against the private word lists only.
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRIVATE = ROOT / "Private"
_TERMS_FILE = PRIVATE / "private_terms.json"
HAVE_TERMS = _TERMS_FILE.exists()
TERMS = json.loads(_TERMS_FILE.read_text(encoding="utf-8")) if HAVE_TERMS else {}
SELF = "Tools/check_clean.py"
BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2", ".ttf", ".otf", ".pdf", ".zip", ".bundle"}
TEXT_EXT = {".md", ".html", ".htm", ".txt", ".json", ".css", ".js", ".svg", ".xml", ".csv"}

ALLOW = TERMS.get("allow", []) + ["fonts.googleapis.com", "fonts.gstatic.com", "noreply@anthropic.com", "cdn.jsdelivr.net",
                                  "www.bearlyaerospace.com",  # the game's public site, which the footer links to
                                  "bearlyaerospace.com/method/",  # this site's own public address
                                  "bearlyaerospace.com/method",
                                  "github.com/bcink/FrameworkSite",  # this repository's own public address
                                  "buymeacoffee.com/bcink",  # the support link in the footer
                                  "127.0.0.1", "localhost"]  # this computer itself: where the local editing copy is served


def word_rx(words):
    parts = []
    if not words:
        return re.compile(r"(?!x)x")  # no words listed: never matches
    for w in words:
        e = re.escape(w)
        # whole-word match for plain words, so a listed word does not hit a longer word that contains it
        if re.match(r"^\w", w):
            e = r"(?<![A-Za-z0-9])" + e
        if re.search(r"\w$", w):
            e = e + r"(?![A-Za-z0-9])"
        parts.append(e)
    return re.compile("|".join(parts), re.IGNORECASE)


RULES = [
    # (category, compiled regex, what it means)
    ("personal_name", word_rx(TERMS.get("personal_name", [])), "a personal name"),
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"), "an email address"),
    ("machine_name", word_rx(TERMS.get("machine_name", [])), "a machine name or hardware fingerprint"),
    ("local_path", re.compile(
        r"(?<![A-Za-z])[A-Za-z]:[\\/](?![\\/])"      # C:\ or C:/ (not a URL scheme)
        r"|\\\\[A-Za-z0-9_.-]+\\"                   # \\server\share
        r"|(?<![A-Za-z0-9])/c/|(?<![A-Za-z0-9])/mnt/[a-z]/|(?<![A-Za-z0-9])/home/|(?<![A-Za-z0-9])/Users/"
        r"|\\Users\\|AppData|(?<![A-Za-z0-9.])~[\\/]"), "a path on a private machine"),
    ("host_detail", word_rx(TERMS.get("host_detail", [])), "a server, host or hosting detail"),
    ("ip_address", re.compile(r"(?<![0-9.])(?:\d{1,3}\.){3}\d{1,3}(?![0-9.])"), "an IP address"),
    ("domain", re.compile(
        r"(?<![A-Za-z0-9@./-])(?:[a-z0-9-]+\.)+(?:com|net|org|us|io|dev|app|gg|co|ai)(?![A-Za-z0-9])",
        re.IGNORECASE), "a domain name"),
    ("shell_key_detail", word_rx(TERMS.get("shell_key_detail", []) + ["ssh", "scp", "sftp"]), "a remote-shell or key detail"),
    ("key_file", re.compile(r"\.(?:pem|ppk|pfx|p12|keystore)(?![A-Za-z0-9])|(?<![A-Za-z0-9])\.env(?![A-Za-z0-9])"),
     "a key or secret file"),
    ("session_id", re.compile(
        r"local_[0-9a-f]{8}-[0-9a-f-]{20,}"
        r"|(?<![0-9a-f])[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?![0-9a-f])"
        r"|(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}(?![0-9a-f])"
        r"|claude_[a-z0-9]{10,}"
        r"|(?<![A-Za-z0-9])agent-[0-9a-f]{12,}"
        r"|(?<![A-Za-z0-9])wf_[a-z0-9-]{6,}"
        r"|scratchpad [0-9a-f]{8,16}(?![A-Za-z0-9])|transcript[ _`]+[0-9a-f]{8}(?![A-Za-z0-9])"), "a session, agent or run identifier"),
    ("session_id", word_rx(TERMS.get("session_fragment", ["no-fragment-listed"])), "a known session or transcript id fragment"),
    ("other_project", word_rx(TERMS.get("other_project", [])), "a name that is not this project's"),
    ("operator_words", re.compile(
        r"(?:[Oo]perator|[Oo]wner)\b[^\"\u201c\n.;]{0,80}[:,(]\s*[\"\u201c](?!\s*\[OPERATOR'S WORDS\]|<)"
        r"|[\"\u201c][^\"\u201d\n]{3,400}[\"\u201d]\s*\((?:the )?operator(?:,|\)| \d| said| wrote)"), "quoted words of the operator, not approved"),
    ("em_dash", re.compile("\u2014|&mdash;|&#8212;|&#x2014;", re.IGNORECASE), "an em dash"),
    ("banned_word", re.compile(r"(?<![A-Za-z])floors?(?![A-Za-z])", re.IGNORECASE), "the banned word for a baseline"),
]

for _p in TERMS.get("removed_topic", []):
    RULES.append(("removed_topic", re.compile(_p, re.IGNORECASE), "a topic the operator ruled out of the site"))
RULES.append(("commit_hash", re.compile(
    r"(?<![A-Za-z0-9_/.#=-])(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}(?![A-Za-z0-9_-])"), "a commit hash"))

# file names of the framework are described, not named (published text only)
_FEXT = r"(?:py|ps1|sh|bat|cmd|json|jsonl|txt|md|ini|yaml|yml|log|cpp|h|uproject|umap|uasset|csv|lock|zip|exe|toml|cfg)"
FILE_RX = re.compile(r"(?<![A-Za-z0-9_/.-])(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_<>*-]+\." + _FEXT + r"(?![A-Za-z0-9])"
                     r"|(?<![A-Za-z0-9_/.:-])(?:[A-Za-z_.][A-Za-z0-9_.-]*/){2,}[A-Za-z0-9_-]*")
FILE_OK = {"CLAUDE.md", "MEMORY.md", "Content/figures.json", "figures.json"}


VENDOR_DIRS = ("Website/vendor/", "Website/site/vendor/")
_SUMS_FILE = ROOT / "Website" / "vendor" / "checksums.json"
VENDOR_SUMS = json.loads(_SUMS_FILE.read_text(encoding="utf-8")) if _SUMS_FILE.exists() else {}


def vendor_state(f):
    """Third-party files served with the site are not ours to scan, but each must match its recorded checksum.
    Returns None for a file that is not a listed vendor file, True if it matches, False if it does not."""
    try:
        rel = Path(f).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return None
    for d in VENDOR_DIRS:
        if rel.startswith(d) and rel[len(d):] in VENDOR_SUMS:
            import hashlib
            return hashlib.sha256(Path(f).read_bytes()).hexdigest() == VENDOR_SUMS[rel[len(d):]]
    return None


def is_vendor_diff(line):
    return any((" b/" + d + n) in line for d in VENDOR_DIRS for n in VENDOR_SUMS)


def scan_file_names(text):
    for n, line in enumerate(text.splitlines(), 1):
        if re.match(r"^(?:title|shelf|row|source|source_set|method): ", line):
            continue
        probe = re.sub(r"\]\([^)]*\)", "]()", line)
        for m in FILE_RX.finditer(probe):
            if m.group(0) not in FILE_OK:
                yield "file_name", n, m.group(0), line.strip()


# this file names the built-in patterns, so it is read against the word lists alone
WORD_RULES = [(c, word_rx(TERMS.get(c, [])), "") for c in
              ("personal_name", "machine_name", "host_detail", "shell_key_detail", "other_project", "session_fragment")]
WORD_RULES += [(c, rx, w) for c, rx, w in RULES if c == "removed_topic"]


def scan_words(text):
    for n, line in enumerate(text.splitlines(), 1):
        probe = line
        for a in ALLOW:
            probe = probe.replace(a, " " * len(a))
        for cat, rx, _ in WORD_RULES:
            for m in rx.finditer(probe):
                yield cat, n, m.group(0), line.strip()


# visible number tokens on the hand-built pages, for the figure ledger check
NUM_RX = re.compile(r"(?<![A-Za-z0-9#.,:/_-])(?:\d{1,2}:\d{2}|\$?\d+(?:,\d{3})*(?:\.\d+)?%?\+?)(?![A-Za-z0-9_/:-]|\.\d)")
# dates are not figures: a day and month, a month and day, a full date, and a year after a comma
_MON = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*"
DATE_RX = re.compile(rf"\b\d{{1,2}} {_MON}(?:,? 20\d\d)?\b|\b{_MON} \d{{1,2}}(?:, 20\d\d)?\b|\b20\d\d-\d\d-\d\d\b|(?<=, )20\d\d\b", re.I)


# Rule 15: no project date or clock time in anything published. Day numbers ("day 14") stand in for them.
PROJECT_DATE_RX = re.compile(
    r"\b202\d-\d\d-\d\d\b|\b202\d\b"
    r"|\b\d{1,2} (?i:Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\b|\b(?i:Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?) \d{1,2}\b|\b(?i:October|November|December)\b"
    r"|(?<![\w.:/-])1[0-2]-[0-3]\d(?![\w-]|\.\d)"
    r"|(?<![\w.:/-])\d{1,2}:\d{2}(?![\w/-])")
DAY_RX = re.compile(r"\b(?i:days?) \d+(?:(?: to | and |, )\d+)*\b")


def is_published(f):
    """Content and the site's own pages and data: what a reader of the site or the repository reads as the work itself."""
    try:
        rel = Path(f).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return False
    return rel.startswith(("Content/", "Website/", "Source/")) and not rel.startswith("Website/vendor/") \
        and Path(f).suffix.lower() in (".md", ".html", ".htm", ".json", ".css")


def scan_dates(text):
    for n, line in enumerate(text.splitlines(), 1):
        for m in PROJECT_DATE_RX.finditer(line):
            yield "date", n, m.group(0), line.strip()


def files_under(paths):
    for p in paths:
        p = Path(p)
        if not p.is_absolute():
            p = ROOT / p
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and f.suffix.lower() in TEXT_EXT:
                    yield f
        else:
            print(f"!! path not found: {p}")
            yield None


def scan_text(text):
    """Yield (category, line number, matched text, line) for each finding."""
    for n, line in enumerate(text.splitlines(), 1):
        probe = line
        for a in ALLOW:
            probe = probe.replace(a, " " * len(a))
        for cat, rx, _ in RULES:
            for m in rx.finditer(probe):
                yield cat, n, m.group(0), line.strip()


def visible_text(page):
    page = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", page)
    page = re.sub(r"(?s)<[^>]+>", " ", page)
    return html.unescape(page)


UNVERIFIED = set()


def tracked_files():
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True).stdout
    return [n for n in out.decode("utf-8").split(chr(0)) if n]


def scan_tracked(findings):
    """Every file git tracks: nothing under Private/, and no finding in any text file."""
    n = 0
    for name in tracked_files():
        f = ROOT / name
        if name.startswith("Private/"):
            findings.append(("private_file", f, 0, name, "a file under Private/ is tracked"))
            continue
        if not f.exists():
            continue
        v = vendor_state(f)
        if v is not None:
            if not v:
                findings.append(("vendor", f, 0, name, "a third-party file does not match its recorded checksum"))
            continue
        if f.suffix.lower() in BINARY_EXT:
            continue
        n += 1
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append(("encoding", f, 0, "", "file is not UTF-8"))
            continue
        if is_published(f):
            for cat, ln, hit, line in scan_dates(visible_text(text) if f.suffix.lower() in (".html", ".htm") else text):
                findings.append((cat, f, ln, hit, line))
        for cat, ln, hit, line in (scan_words(text) if name == SELF else scan_text(text)):
            if name == ".gitignore" and cat in ("key_file", "shell_key_detail"):
                continue  # the ignore file must name the key file types it keeps out
            findings.append((cat, f, ln, hit, line))
    return n


def scan_history(findings):
    """Every commit reachable from any ref: its message and every line it adds or removes."""
    refs = subprocess.run(["git", "-C", str(ROOT), "for-each-ref", "--format=%(refname)"],
                          capture_output=True, check=True).stdout.decode("utf-8").split()
    log = subprocess.run(["git", "-C", str(ROOT), "log", "--all", "-p", "--no-color", "--format=COMMIT %H%n%s%n%b"],
                         capture_output=True, check=True).stdout.decode("utf-8", "replace")
    names = subprocess.run(["git", "-C", str(ROOT), "log", "--all", "--name-only", "--format="],
                           capture_output=True, check=True).stdout.decode("utf-8", "replace").split(chr(10))
    for nm in sorted(set(x for x in names if x.startswith("Private/"))):
        findings.append(("private_file", "history", 0, nm, "a file under Private/ is in a commit"))
    commit = "?"
    ncommits = 0
    in_gitignore = in_self = in_vendor = in_pub = False
    for ln, line in enumerate(log.split(chr(10)), 1):
        if line.startswith("COMMIT "):
            commit = line[7:15]
            ncommits += 1
            continue
        if line.startswith("index ") and ".." in line:
            continue  # git's own blob ids in a diff header, not text of ours
        if line.startswith("diff --git "):
            in_gitignore = line.endswith("/.gitignore")
            in_self = line.endswith("/" + SELF)
            in_vendor = is_vendor_diff(line)
            in_pub = any(line.split(" b/")[-1].startswith(d) for d in ("Content/", "Website/", "Source/"))                 and " b/Website/vendor/" not in line and line.rsplit(".", 1)[-1] in ("md", "html", "json")
        if in_vendor:
            continue  # a listed third-party file; its checksum is checked in the tracked scan
        if in_pub and line[:1] in "+-" and not line.startswith(("+++", "---")):
            for cat, _, hit, text in scan_dates(visible_text(line[1:])):
                findings.append((cat, "history " + commit, ln, hit, text))
        for cat, _, hit, text in (scan_words(line) if in_self else scan_text(line)):
            if in_gitignore and cat in ("key_file", "shell_key_detail"):
                continue
            findings.append((cat, "history " + commit, ln, hit, text))
    print(f"history: {ncommits} commits on {len(refs)} refs: " + ", ".join(refs))
    return ncommits


def check_figures(site_dir):
    """Every number shown on a ledger page must be in Content/figures.json,
    and each ledger entry's source text must be found in its source file."""
    out = []
    ledger_file = ROOT / "Content" / "figures.json"
    if not ledger_file.exists():
        return [("figure", "Content/figures.json", 0, "", "figure ledger missing")]
    ledger = json.loads(ledger_file.read_text(encoding="utf-8"))
    ps = PRIVATE / "figure_sources.json"
    private_sources = json.loads(ps.read_text(encoding="utf-8")) if ps.exists() else {}
    for page, entries in ledger["pages"].items():
        allowed = set(ledger.get("not_figures", []))
        for i, e in enumerate(entries):
            for tok in e["shown"]:
                allowed.add(tok)
            if e["source"] == "private":
                # the file and the text to find are kept out of the repository, under the key page#index
                if not PRIVATE.exists():
                    UNVERIFIED.add("private figure sources")
                    continue
                e = dict(e, **private_sources.get(f"{page}#{i}", {"source": "Private/figure_sources.json (no entry)", "find": []}))
            src = ROOT / e["source"]
            if not src.exists():
                out.append(("figure", page, 0, e["shown"][0], f"source file missing: {e['source']}"))
                continue
            body = re.sub(r"\s+", " ", src.read_text(encoding="utf-8"))
            for q in e["find"]:
                if re.sub(r"\s+", " ", q) not in body:
                    out.append(("figure", page, 0, e["shown"][0], f"not found in {e['source']}: {q!r}"))
            if not e.get("definition") or not e.get("window"):
                out.append(("figure", page, 0, e["shown"][0], "ledger entry lacks a definition or a window"))
        f = Path(site_dir) / page
        if not f.exists():
            continue
        text = visible_text(f.read_text(encoding="utf-8"))
        for n, line in enumerate(text.splitlines(), 1):
            line = DAY_RX.sub(" ", DATE_RX.sub(" ", line))
            for m in NUM_RX.finditer(line):
                tok = m.group(0)
                if tok not in allowed:
                    out.append(("figure", page, n, tok, "number on the page is not in the figure ledger: " + line.strip()[:90]))
    return out


def main(argv):
    summary = "--summary" in argv
    paths = [a for a in argv if not a.startswith("--")]
    modes = [a for a in argv if a in ("--tracked", "--history")]
    if not paths and not modes:
        print(__doc__)
        return 2
    findings = []
    nfiles = 0
    missing = False
    if not HAVE_TERMS:
        print("note: Private/private_terms.json is absent; built-in patterns only, no private word lists")
    if "--tracked" in modes:
        nfiles += scan_tracked(findings)
    if "--history" in modes:
        scan_history(findings)
    for f in files_under(paths):
        if f is None:
            missing = True
            continue
        v = vendor_state(f)
        if v is not None:
            if not v:
                findings.append(("vendor", f, 0, f.name, "a third-party file does not match its recorded checksum"))
            continue
        nfiles += 1
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append(("encoding", f, 0, "", "file is not UTF-8"))
            continue
        for cat, n, hit, line in scan_text(text):
            findings.append((cat, f, n, hit, line))
        if is_published(f):
            for cat, n, hit, line in scan_dates(visible_text(text) if f.suffix.lower() in (".html", ".htm") else text):
                findings.append((cat, f, n, hit, line))
        if f.suffix.lower() in (".md", ".html", ".htm"):
            body = visible_text(text) if f.suffix.lower() != ".md" else text
            for cat, n, hit, line in scan_file_names(body):
                findings.append((cat, f, n, hit, line))
    for p in paths:
        pp = Path(p) if Path(p).is_absolute() else ROOT / p
        if pp.is_dir() and (pp / "index.html").exists():
            for cat, page, n, hit, why in check_figures(pp):
                findings.append((cat, pp / page, n, hit, why))

    counts = {}
    for cat, *_ in findings:
        counts[cat] = counts.get(cat, 0) + 1
    if not summary:
        for cat, f, n, hit, line in findings:
            try:
                rel = Path(f).relative_to(ROOT)
            except (ValueError, TypeError):
                rel = f
            print(f"{cat:15} {rel}:{n}: [{hit}] {line[:140]}")
    print()
    print(f"check_clean: {nfiles} files read")
    shown = set()
    for cat, _, why in RULES + [("figure", None, "a number with no ledger entry or no source"), ("encoding", None, "not UTF-8"), ("private_file", None, "a private file in the repository"),
                          ("file_name", None, "a framework file name or path in published text")]:
        if counts.get(cat) and cat not in shown:
            shown.add(cat)
            print(f"  {counts[cat]:6}  {cat}: {why}")
    for u in sorted(UNVERIFIED):
        print(f"note: figure source not present here, not verified: {u}")
    total = len(findings)
    if total == 0 and not missing:
        print("RESULT: CLEAN (0 findings)")
        return 0
    print(f"RESULT: NOT CLEAN ({total} findings)")
    return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
