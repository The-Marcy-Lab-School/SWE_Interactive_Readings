#!/usr/bin/env python3
"""Build curriculum/mod2-lessons.json from the SWE curriculum docs repo.

Usage:
    gh repo clone The-Marcy-Lab-School/marcy-curriculum-docs-swe-python /tmp/docs-swe -- --depth 1
    python3 curriculum/build_mod2_manifest.py /tmp/docs-swe

Sources, all in that repo:
- SUMMARY.md gives the lesson list and order (2.1, 2.2, ...). Read from there,
  not hardcoded, so an upstream reorder cannot desync the manifest silently.
- Each chapter's `## Key Terms` section gives the terms. The first bold in a
  bullet is the term. A later bold introduced by "also called" or ", or" is an
  alias and gets `parent` (defined somewhere on the page; no card needed).
  Any other later bold ("Identity ... Equality") is its own term. Terms under
  a bold "Advanced Topics" line get `advanced: true`: optional, may have a card.
- mod-2-oop-python/scope-and-sequence.md gives the objectives, split into
  "In the session" and "By the end of the module". A "Testing - See the 2.N
  row" pointer is replaced by that row's text, filed under its own placement.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

MOD_DIR = "mod-2-oop-python"
# Readings with no GitBook chapter yet. 2.8 System Design and UML is on the
# scope-and-sequence calendar but SUMMARY.md lists no chapter for it, so its
# reading stays until a chapter lands and it can be rebuilt against one.
UNMAPPED_READINGS = {"system-design-uml": "2.8 System Design and UML: scheduled, no GitBook chapter yet"}

GITBOOK_BASE = ("https://marcylabschool.gitbook.io/swe/"
                "computational-thinking-and-responsible-use-of-ai/mod-2-oop-python/")


def lessons_from_summary(repo):
    out = []
    for line in (repo / "SUMMARY.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*- \[(2\.\d+) (.+?)\]\((" + MOD_DIR + r"/[^)]+\.md)\)", line)
        if m:
            out.append((m.group(1), m.group(2).replace("`", ""), m.group(3)))
    return out


def strip_code(md):
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    return re.sub(r"^\s*```.*?^\s*```\s*$", "", md, flags=re.S | re.M)


def key_terms(chapter):
    sec = re.search(r"^## Key Terms\s*$(.*?)^## ", chapter, flags=re.S | re.M).group(1)
    sec = strip_code(sec)
    terms, advanced = [], False
    for line in sec.splitlines():
        if re.match(r"\*\*Advanced Topics\*\*", line.strip()):
            advanced = True
            continue
        if not re.match(r"\s*- ", line):
            continue
        body = re.sub(r"^\s*- ", "", line)
        bolds = list(re.finditer(r"\*\*(.+?)\*\*", body))
        if not bolds:
            continue
        first = bolds[0].group(1).replace("`", "")
        definition = re.sub(r"\*\*|`", "", body).strip()
        entry = {"term": first, "definition": definition}
        if advanced:
            entry["advanced"] = True
        terms.append(entry)
        for prev, b in zip(bolds, bolds[1:]):
            between = body[prev.end():b.start()]
            t = {"term": b.group(1).replace("`", ""), "definition": definition}
            if re.search(r"also called\s+(an?\s+)?$|,\s*or\s+$", between):
                t["parent"] = first
            if advanced:
                t["advanced"] = True
            terms.append(t)
    return terms


def sections(chapter):
    heads = re.findall(r"^## (.+)$", strip_code(chapter), flags=re.M)
    return [h.strip() for h in heads if h.strip() not in ("Key Terms", "Summary")]


def objectives(sas, lesson):
    testing = {}
    for row in re.findall(r"^\| (2\.\d+|Case study)\s*\| (.+?)\s*\| (.+?)\s*\|$", sas, flags=re.M):
        testing[row[0]] = (row[1].strip(), row[2].strip())
    block = re.search(r"^## " + re.escape(lesson) + r" .*?$(.*?)(?=^## )", sas,
                      flags=re.S | re.M).group(1)
    out = {"in": [], "end": []}
    bucket = None
    for line in block.splitlines():
        s = line.strip()
        if s.startswith("_In the session"):
            bucket = "in"
        elif s.startswith("_By the end of the module"):
            bucket = "end"
        elif s.startswith("### "):
            bucket = None
        elif bucket and s.startswith("- "):
            text = s[2:].strip()
            if re.match(r"\*\*Testing\*\*", text):
                if lesson in testing:
                    placement, obj = testing[lesson]
                    tgt = "in" if placement.lower().startswith("in the session") else "end"
                    out[tgt].append(obj)
                continue
            out[bucket].append(text)
    return out["in"], out["end"]


def main():
    repo = Path(sys.argv[1]).resolve()
    sas = (repo / MOD_DIR / "scope-and-sequence.md").read_text(encoding="utf-8")
    commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    lessons = []
    for num, title, src in lessons_from_summary(repo):
        chapter = (repo / src).read_text(encoding="utf-8")
        stem = Path(src).stem
        n, rest = stem.split("-", 1)
        ins, end = objectives(sas, num)
        lessons.append({
            "lesson": num,
            "slug": f"{int(n):02d}-{rest}",
            "title": title,
            "gitbook_page": GITBOOK_BASE + stem,
            "source_file": src,
            "gitbook_sections": sections(chapter),
            "key_terms": key_terms(chapter),
            "objectives_in_session": ins,
            "objectives_end_of_module": end,
        })
    manifest = {
        "_comment": ("Mod 2 lesson map, generated by curriculum/build_mod2_manifest.py from "
                     "The-Marcy-Lab-School/marcy-curriculum-docs-swe-python. Lesson list from "
                     "SUMMARY.md; key terms from each chapter's Key Terms section (`parent` = an "
                     "alias defined on the page, card optional; `advanced` = an Advanced Topics "
                     "term, optional); objectives from mod-2-oop-python/scope-and-sequence.md. "
                     "One reading per lesson; folder slug = `slug`. qa/reading_qa.py enforces "
                     "the card set. Regenerate when _source_commit falls behind that repo's main."),
        "_source_repo": "https://github.com/The-Marcy-Lab-School/marcy-curriculum-docs-swe-python",
        "_source_commit": commit,
        "_unmapped_readings": UNMAPPED_READINGS,
        "lessons": lessons,
    }
    out = Path(__file__).parent / "mod2-lessons.json"
    out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(lessons)} lessons)")


if __name__ == "__main__":
    main()
