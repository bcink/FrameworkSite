#!/usr/bin/env python3
"""clean.py: the scripted cleaning pass for FrameworkSite.

Reads Private/sources.json. For every entry with method "script" it takes the
private copy of the source in Private/raw/, applies the rules in
Private/private_rules.py in order, and writes Content/<shelf>/<slug>.md with a
header naming the source file and its date. The wording is otherwise left as
it was written. Every removal is counted and logged to
Private/cleaning_log.json, which Private/Cleaning Review.md is written from.

The Private folder is git-ignored and never uploaded: it names what the pass
removes. Without it this tool cannot run; Content/ already holds its output.

    python Tools/clean.py            # clean every scripted source
    python Tools/clean.py --refresh  # first re-copy Private/raw from the original places

Entries with method "hand" are content files written by hand from their
sources; this tool only checks that they exist and carry a header.
"""
import datetime
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRIVATE = ROOT / "Private"
if not (PRIVATE / "private_rules.py").exists():
    sys.exit("clean.py: the Private folder is not here, so the cleaning pass cannot run. Content/ holds its output.")
sys.path.insert(0, str(PRIVATE))
import private_rules as PR  # noqa: E402

TODAY = datetime.date.today().isoformat()
SENT_START = re.compile(r"(?:^|[.!?]\s+|^\s*[-*]\s+|^\s*\d+\.\s+|\|\s*|\*\*|^#+\s+|:\*\*\s+)$")


def apply_rules(text, name, log):
    for cat, rx, repl in PR.RULES:
        def sub(m, cat=cat, repl=repl):
            out = m.expand(repl)
            if out.startswith("the ") or out.startswith("remote shell"):
                line_start = text.rfind("\n", 0, m.start()) + 1
                before = text[line_start:m.start()]
                if SENT_START.search(before):
                    out = out[0].upper() + out[1:]
            entry = log.setdefault(cat, {"count": 0, "removed": {}})
            entry["count"] += 1
            key = m.group(0) if len(m.group(0)) <= 300 else m.group(0)[:300] + "..."
            entry["removed"][key] = entry["removed"].get(key, 0) + 1
            return out
        text = rx.sub(sub, text)
    for part, pattern, repl in PR.SPECIFIC:
        if part in name:
            text, n = re.subn(pattern, repl, text)
            if n:
                entry = log.setdefault("specific", {"count": 0, "removed": {}})
                entry["count"] += n
                entry["removed"][pattern] = n
    if hasattr(PR, "post"):
        text = PR.post(text, name, log)  # the private second pass, if the rules define one
    return text


def header(entry, src):
    lines = ["---",
             f"title: {json.dumps(entry['title'])}",
             f"shelf: {json.dumps(entry['shelf'])}",
             f"row: {json.dumps(entry['row'])}",
             f"source: {json.dumps(src['name'])}",
             f"source_set: {json.dumps(src['set'])}",
             f"method: {json.dumps(entry.get('method_note', 'scripted cleaning pass; wording otherwise as written at the time'))}",
             "---", ""]
    text = "\n".join(lines)
    return PR.undate(text) if hasattr(PR, "undate") else text  # project dates become day numbers


def body_of(src, raw):
    text = raw.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    if "from_line" in src or "to_line" in src:
        lines = text.split("\n")
        text = "\n".join(lines[src.get("from_line", 1) - 1: src.get("to_line", len(lines))])
    if src.get("as_code"):
        text = "```text\n" + text.strip("\n") + "\n```\n"
    if src.get("heading"):
        text = f"## {src['heading']}\n\n" + text
    return text


def main(argv):
    manifest = json.loads((PRIVATE / "sources.json").read_text(encoding="utf-8"))
    log_all = {}
    hashes = {}
    made = 0
    problems = 0
    for entry in manifest["documents"]:
        out = ROOT / "Content" / entry["folder"] / (entry["slug"] + ".md")
        if entry["method"] == "page":
            continue
        if entry["method"] == "hand":
            if not out.exists():
                print(f"MISSING hand-written content: {out.relative_to(ROOT)}")
                problems += 1
            elif not out.read_text(encoding="utf-8").startswith("---\n"):
                print(f"NO HEADER: {out.relative_to(ROOT)}")
                problems += 1
            continue
        parts = []
        log = {}
        for src in entry["sources"]:
            raw = PRIVATE / "raw" / src["raw"]
            if "--refresh" in argv:
                raw.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src["original"], raw)
            if not raw.exists():
                print(f"MISSING raw copy: {src['raw']} (run with --refresh)")
                problems += 1
                continue
            hashes[src["raw"]] = hashlib.sha256(raw.read_bytes()).hexdigest()
            parts.append(apply_rules(body_of(src, raw), src["raw"], log))
        if not parts:
            continue
        first = entry["sources"][0]
        if len(entry["sources"]) > 1:
            first = dict(first)
            first["name"] = "; ".join(s["name"] for s in entry["sources"])
            first["date"] = max(s["date"] for s in entry["sources"])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(header(entry, first) + "\n\n".join(parts).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
        log_all[str(out.relative_to(ROOT)).replace("\\", "/")] = log
        made += 1
    (PRIVATE / "cleaning_log.json").write_text(
        json.dumps({"date": TODAY, "source_sha256": hashes, "documents": log_all}, indent=1, ensure_ascii=False),
        encoding="utf-8", newline="\n")
    print(f"clean.py: {made} content files written, {problems} problems; log in Private/cleaning_log.json")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
