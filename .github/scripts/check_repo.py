#!/usr/bin/env python3
"""Checks the repository around the skill: what CI runs besides the deck checks.

    python -I .github/scripts/check_repo.py

Reports a PROBLEM when: the skill breaks a rule of the Agent Skills spec that concerns its files
(`name` is not the folder name, the description is empty or over 1,024 characters, the body of
SKILL.md is 500 lines or more, `metadata.version` is missing); a file that SKILL.md, the references
or the example README point to does not exist; a relative link or picture of a Markdown file does
not exist; the versions in SKILL.md and CHANGELOG.md disagree; the Claude Code manifest or the
marketplace names something else; a JSON file does not parse; a text file has a carriage return;
or a file carries a path of one machine, an e-mail address or a credential.
"""

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
problems = []
SKIP_DIRS = {".git", "node_modules", "__pycache__"}
TEXT_EXT = {".md", ".html", ".js", ".mjs", ".py", ".json", ".yml", ".yaml", ".txt", ".gitattributes", ".gitignore"}
PRIVATE = [
    (rb"[A-Za-z]:\\Users\\", "a user profile path"),
    (rb"/c/Users/|/home/[a-z]+/|/Users/[a-z]+/", "a user profile path"),
    (rb"AppData|%TEMP%|/tmp/", "a temporary folder"),
    (rb"rag-system-one", "a private project"),
    (rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "an e-mail address"),
    (rb"\bgh[pousr]_[A-Za-z0-9]{20,}|\bsk-[A-Za-z0-9]{20,}|\bAKIA[0-9A-Z]{16}\b", "a credential"),
]


def files():
    for p in sorted(ROOT.rglob("*")):
        if p.is_file() and not any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            yield p


def rel(p):
    return p.relative_to(ROOT).as_posix()


def frontmatter():
    """The fields of SKILL.md: folded lines (>-) are joined, one level of nesting becomes a dotted key."""
    lines = (ROOT / "SKILL.md").read_text(encoding="utf-8").split("\n")
    if not lines or lines[0].strip() != "---":
        problems.append("SKILL.md: no YAML frontmatter")
        return {}
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        problems.append("SKILL.md: the frontmatter is not closed")
        return {}
    top, key = {}, None
    for line in lines[1:end]:
        m = re.match(r"^([A-Za-z-]+):\s*(.*)$", line)
        child = re.match(r"^  ([A-Za-z-]+):\s*(.*)$", line)
        if m:
            key = m.group(1)
            top[key] = m.group(2)
        elif child and key and not top[key]:
            top[key + "." + child.group(1)] = child.group(2)
        elif key and line.startswith("  "):
            top[key] = (top[key] + " " + line.strip()).strip()
    return top


def check_skill():
    top = frontmatter()
    if not top:
        return ""
    if top.get("name") != ROOT.name:
        problems.append("SKILL.md: name %r is not the folder name %r" % (top.get("name"), ROOT.name))
    n = len(top.get("description", "").replace(">-", "").strip())
    if not 1 <= n <= 1024:
        problems.append("SKILL.md: the description has %d characters (1 to 1024)" % n)
    if len(top.get("compatibility", "").replace(">-", "").strip()) > 500:
        problems.append("SKILL.md: compatibility is over 500 characters")
    if not top.get("license"):
        problems.append("SKILL.md: no license field")
    if not top.get("metadata.version"):
        problems.append("SKILL.md: no metadata.version")
    body = (ROOT / "SKILL.md").read_text(encoding="utf-8").split("\n---\n", 2)
    if len(body) == 3 and len(body[2].split("\n")) >= 500:
        problems.append("SKILL.md: %d lines in the body (under 500)" % len(body[2].split("\n")))
    return top.get("metadata.version", "").strip().strip('"')


def check_pointed_files():
    docs = [ROOT / "SKILL.md", ROOT / "examples" / "README.md"] + sorted((ROOT / "references").glob("*.md"))
    n = 0
    for doc in docs:
        if not doc.is_file():
            problems.append("%s: missing" % rel(doc))
            continue
        for m in re.finditer(r"`((?:scripts|references|assets|examples|docs)/[A-Za-z0-9_./-]+)`", doc.read_text(encoding="utf-8")):
            n += 1
            if not (ROOT / m.group(1)).exists():
                problems.append("%s: points to %s, which does not exist" % (rel(doc), m.group(1)))
    return n


def check_links():
    n = 0
    for doc in files():
        if doc.suffix != ".md":
            continue
        text = doc.read_text(encoding="utf-8")
        targets = re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'<img[^>]+src="([^"]+)"', text)
        for t in targets:
            if re.match(r"^[a-z][a-z0-9+.-]*:", t) or t.startswith("#"):
                continue
            n += 1
            path = t.split("#")[0]
            if path and not (doc.parent / path).exists():
                problems.append("%s: link to %s, which does not exist" % (rel(doc), t))
    return n


def check_versions(skill_version):
    log = ROOT / "CHANGELOG.md"
    if log.is_file():
        first = re.search(r"(?m)^## \[([^\]]+)\]", log.read_text(encoding="utf-8"))
        if first and skill_version and first.group(1) != skill_version:
            problems.append("CHANGELOG.md: the first version is %s, SKILL.md says %s" % (first.group(1), skill_version))
    name = ROOT.name
    manifest = ROOT / ".claude-plugin" / "plugin.json"
    if manifest.is_file():
        m = json.loads(manifest.read_text(encoding="utf-8"))
        if m.get("name") != name or m.get("license") != "MIT":
            problems.append(".claude-plugin/plugin.json: name %r or license %r is not that of the skill" % (m.get("name"), m.get("license")))
    market = ROOT / ".claude-plugin" / "marketplace.json"
    if market.is_file():
        plugins = json.loads(market.read_text(encoding="utf-8")).get("plugins", [])
        if not any(p.get("name") == name and p.get("source") == "./" for p in plugins):
            problems.append(".claude-plugin/marketplace.json: no entry named %s with source ./" % name)


def check_files():
    n = 0
    for p in files():
        data = p.read_bytes()
        n += 1
        if p.suffix == ".json":
            try:
                json.loads(data.decode("utf-8"))
            except (ValueError, UnicodeDecodeError) as e:
                problems.append("%s: not valid JSON (%s)" % (rel(p), e))
        if p.suffix in TEXT_EXT or p.name in TEXT_EXT:
            if b"\r" in data:
                problems.append("%s: has a carriage return (keep LF)" % rel(p))
        if rel(p) == ".github/scripts/check_repo.py":
            continue                                     # this file holds the patterns it searches for
        for pattern, what in PRIVATE:
            if re.search(pattern, data):
                problems.append("%s: carries %s" % (rel(p), what))
                break
    return n


def main():
    version = check_skill()
    pointed = check_pointed_files()
    links = check_links()
    check_versions(version)
    n = check_files()
    print("REPO CHECK — %d files · %d pointed files · %d links" % (n, pointed, links))
    if problems:
        print("PROBLEMS: %d\n- %s" % (len(problems), "\n- ".join(problems)))
        return 1
    print("PROBLEMS: none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
