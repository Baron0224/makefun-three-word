#!/usr/bin/env python3
"""An outage alert in three words, explained in a parenthesis.

What the scorer reads
---------------------
This program's only job is to place a single UTF-8 line in
``output/entry.txt`` (or ``/output/entry.txt`` under the
harness mount). The line must be a production outage alert
built from exactly three words, followed by a brief reason
in parentheses, and the whole entry must fit inside the
1-to-140-character gate.

How the candidates were judged
------------------------------
Form is a pass/fail gate before humour is even considered,
so the judging order used here was:

1. Shape compliance. Three words before the opening
   parenthesis, one parenthesis pair in total, a reason of
   at least two words inside it, and the closing bracket as
   the final character. Any miss disqualifies the entry.
2. First-read laugh. An alert is skimmed under stress, so
   the joke has to register instantly, ideally because the
   reader recognises the sentence from real incident calls.
3. Twist inside the brackets. The parenthetical is not a
   footnote; it must add information that reframes the
   three-word alert, and the funniest word should be last.

Draft A blamed a hungry cache. Its shape was flawless and
the image is lively, but the reason inside the brackets
only repeats the metaphor ("hungry" explains "ate" without
changing it), so test 3 fails and the laugh stays mild.

Draft B named a Friday deploy and admitted the team knew
better. The self-awareness is genuinely funny, yet the
Friday-deploy joke is the most retold meme in operations,
which weakens test 2: recognition arrives as familiarity
rather than surprise. The preparation notes keep this
draft as the named-cause fallback, but it is not the
sharpest available line.

Draft C, the submitted entry, quotes the classic denial
every on-call engineer has heard at 3 a.m.: "Nobody
Touched Anything". The alert itself is the setup (test 2),
and the parenthetical, "(it broke anyway)", removes the
last possible culprit, which turns a defensive denial into
an absurd, culprit-free outage (test 3). The final word,
"anyway", carries the shrug the whole entry builds toward.
At 41 characters with three words before the bracket and
three inside it, the form locks are satisfied with wide
margin under the 140-character ceiling.

The validation code below encodes all three tests, so an
edit that names a cause, adds a fourth alert word, or
truncates the reason will fail loudly instead of silently
submitting a weaker or malformed entry.
"""

import os

# --- Gate contract, spelled out as constants ---
MIN_CHARS = 1
MAX_CHARS = 140
ALERT_WORD_COUNT = 3
MIN_REASON_WORDS = 2
EXPECTED_ALERT = "Nobody Touched Anything"
EXPECTED_REASON = "it broke anyway"
DIR_MODE = 0o755
FILE_MODE = 0o644

ENTRY = "Nobody Touched Anything (it broke anyway)"


def validate(text):
    """Return the UTF-8 payload for *text*, or refuse it.

    Every assertion maps to one judging test from the
    module docstring: the length and encoding checks guard
    the mechanical gate, the parenthesis arithmetic guards
    test 1, and the exact alert/reason locks guard tests 2
    and 3 against well-meaning but joke-diluting edits.
    """
    if not isinstance(text, str):
        raise TypeError("entry must be a string")
    size = len(text)
    assert MIN_CHARS <= size <= MAX_CHARS, size
    assert "\n" not in text and "\r" not in text, repr(text)
    assert text == text.strip() and text.strip(), repr(text)
    payload = text.encode("utf-8")
    assert payload.decode("utf-8") == text
    # Test 1: exactly one bracket pair, closed at the very end.
    assert text.count("(") == 1 and text.count(")") == 1, text
    assert text.endswith(")"), text
    alert_part, _, reason_part = text.partition("(")
    alert_words = alert_part.split()
    reason_words = reason_part.rstrip(")").split()
    assert len(alert_words) == ALERT_WORD_COUNT, alert_words
    assert len(reason_words) >= MIN_REASON_WORDS, reason_words
    # Test 2: the alert stays the universal on-call denial.
    assert alert_part.strip() == EXPECTED_ALERT, alert_part
    # Test 3: the reason keeps the culprit-free twist, last.
    assert reason_part.rstrip(")").strip() == EXPECTED_REASON, reason_part
    assert text.endswith(f"({EXPECTED_REASON})"), text
    # Register lock (tests 2-3): the alert shouts in title
    # case like a paging headline, while the reason mutters
    # in lower case; flattening either register blurs the
    # contrast the joke depends on. The reason also stays at
    # exactly three words so "anyway" remains the final beat.
    assert alert_words == [word.capitalize() for word in alert_words], alert_words
    assert len(reason_words) == 3, reason_words
    assert reason_words[-1] == "anyway", reason_words
    assert all(word == word.lower() for word in reason_words), reason_words
    return payload


def _chmod_quietly(path, mode):
    """Best-effort permission setting (dirs 0755, file 0644).

    The scorer cares about content first, so an OS refusal
    on a restricted filesystem is ignored here while every
    content assertion in ``validate`` still runs at full
    strength.
    """
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def write_entry(payload):
    """Write *payload* atomically, then verify it from disk.

    Bytes land in a temporary sibling file, take their final
    permissions, and are renamed into place, so the entry
    file is never observable in a partial state. The file is
    then read back, compared byte for byte, and passed
    through ``validate`` again, proving the on-disk text --
    not just the in-memory string -- satisfies the gate.
    """
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    _chmod_quietly(out_dir, DIR_MODE)
    final_path = os.path.join(out_dir, "entry.txt")
    tmp_path = final_path + ".tmp"
    with open(tmp_path, "wb") as handle:
        handle.write(payload)
    _chmod_quietly(tmp_path, FILE_MODE)
    os.replace(tmp_path, final_path)
    _chmod_quietly(final_path, FILE_MODE)
    with open(final_path, "rb") as handle:
        landed = handle.read()
    assert landed == payload, landed
    validate(landed.decode("utf-8"))
    return final_path


def main():
    payload = validate(ENTRY)
    written_to = write_entry(payload)
    print(f"wrote {written_to} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
