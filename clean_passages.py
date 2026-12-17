"""Clean the Task 03 baseline passages.

Fixes three problems found in the baseline:
  1. Every page ends with the footer "Reprint 2026-27".
  2. Many pages start with a running header: a page number and the book
     or chapter title (for example "4\nBIOLOGY" or "THE LIVING WORLD\n5").
  3. Lines are cut at the PDF line width, so sentences are split by "\n"
     and some words are split with a hyphen ("chemosyn-\nthetic").

passage_id and source_page_ids are copied unchanged.

Usage:
    python clean_passages.py <baseline.jsonl> <improved.jsonl>
"""
import json
import re
import sys

FOOTER = "Reprint 2026-27"


def remove_footer(lines):
    # Problem 1: drop the footer only when it is the last line.
    if lines and lines[-1].strip() == FOOTER:
        return lines[:-1]
    return lines


def is_title(line):
    # Running titles are upper case, such as "BIOLOGY" or "THE LIVING WORLD".
    s = line.strip()
    return len(s) > 2 and s.upper() == s and re.search(r"[A-Z]", s) is not None


def remove_running_header(lines):
    # Problem 2: a number line next to an upper-case title in the first 2 lines.
    if len(lines) >= 3:
        a, b = lines[0].strip(), lines[1].strip()
        if re.fullmatch(r"\d{1,3}", a) and is_title(b):
            return lines[2:]
        if is_title(a) and re.fullmatch(r"\d{1,3}", b):
            return lines[2:]
    return lines


def join_lines(lines):
    # Problem 3: join broken lines back into paragraphs.
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if not out:
            out.append(line)
            continue
        prev = out[-1]
        if re.search(r"[a-z]-$", prev) and re.match(r"[a-z]", line):
            out[-1] = prev[:-1] + line  # "chemosyn-" + "thetic"
        elif is_title(line) or is_title(prev):
            out.append(line)  # keep headings on their own line
        elif re.search(r"[.?!:]$", prev) and re.match(r"[A-Z0-9(]", line):
            out.append(line)  # likely a new paragraph
        else:
            out[-1] = prev + " " + line
    return "\n".join(out)


def clean(text):
    lines = text.splitlines()
    lines = remove_footer(lines)
    lines = remove_running_header(lines)
    return join_lines(lines)


def main(src, dst):
    kept = dropped = 0
    with open(src, encoding="utf-8") as fin, open(
        dst, "w", encoding="utf-8", newline="\n"
    ) as fout:
        for raw in fin:
            row = json.loads(raw)
            row["text"] = clean(row["text"])
            if not row["text"].strip():
                dropped += 1  # nothing left, so no passage and no page ID
                continue
            fout.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
            kept += 1
    print(f"Passages kept: {kept}, dropped: {dropped}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
