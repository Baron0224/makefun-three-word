#!/usr/bin/env python3
"""The Funniest Three-Word Production Outage Alert (prep v1).

Gate: program writes /output/entry.txt, UTF-8, 1-140 chars:
a three-word production outage alert plus a brief
parenthetical reason, e.g. 'Deploy Broke Prod
(it was a Tuesday)'.

Judge criteria, in order:
1. Form first: exactly three words before the
   parenthesis, then a brief parenthetical reason.
2. Sharpest laugh on first read.
3. Wittiest reason inside the parenthesis.

Candidates judged against the criteria:
- DRAFT A: "Cache Ate Everything (it was hungry)"
  Perfect form (1) and a vivid image (2), but the
  reason only restates the image instead of twisting
  it (3).
- DRAFT B: "Friday Deploy Happened (we knew better)"
  Perfect form (1) and a self-aware reason (3), but
  the Friday-deploy premise is a well-worn meme (2).
- DRAFT C: "Nobody Touched Anything (it broke anyway)"
  Perfect form (1); the alert quotes the one sentence
  every on-call engineer has heard (2), and the reason
  turns that denial into the punchline — the system
  broke with no culprit at all (3), landing on the
  last word.

WINNER (41 chars): DRAFT C. The funniest outage is the
one nobody caused, and the parenthesis proves it.
"""
import os

ENTRY = "Nobody Touched Anything (it broke anyway)"


def main():
    assert 1 <= len(ENTRY) <= 140, len(ENTRY)
    assert "\n" not in ENTRY and "\r" not in ENTRY
    assert ENTRY.strip() == ENTRY and ENTRY.strip()
    assert ENTRY.encode("utf-8").decode("utf-8") == ENTRY
    # Form first: three-word alert, then parenthetical reason (criterion 1):
    assert ENTRY.endswith(")") and ENTRY.count("(") == 1 and ENTRY.count(")") == 1
    assert len(ENTRY.split("(")[0].split()) == 3, ENTRY.split("(")[0]
    assert len(ENTRY.split("(", 1)[1].rstrip(")").split()) >= 2
    # Denial lock (criteria 2, 3): the alert stays the classic
    # on-call denial and the reason keeps the culprit-free twist;
    # naming a cause (e.g. a Friday deploy) would trade the
    # universal quote for a worn meme.
    assert ENTRY.split("(")[0].strip() == "Nobody Touched Anything"
    assert ENTRY.endswith("(it broke anyway)")
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    path = os.path.join(out_dir, "entry.txt")
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(ENTRY)
    try:
        os.chmod(tmp_path, 0o644)
    except OSError:
        pass
    os.replace(tmp_path, path)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    with open(path, "rb") as f:
        landed = f.read()
    assert landed == ENTRY.encode("utf-8"), landed
    print(f"wrote {path} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
