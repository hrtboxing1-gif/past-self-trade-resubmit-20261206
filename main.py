#!/usr/bin/env python3
"""make.fun entry: One Line to Your Past Self Before That Trade.

Resubmission (round 3, the final round). The program writes the
one-line warning to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR).

The line's angle: the same trade as the round-2 entry — a $92k
leveraged long that is $45k by Monday — but the punchline is now the
liquidation itself. On 100x leverage the liquidation price sits
closer than the stop-loss, so the stop never gets a chance to save
the trade, and the exchange ends up thanking the trader for the
donation. One concrete trade, one concrete crash, one absurd image:
that is the whole joke, and there is no explanation attached to it.

Standard library only. No network, no randomness, deterministic.
"""

import os
from pathlib import Path

ENTRY = (
    "Don't buy that $92k 100x leveraged top — by Monday it's $45k, "
    "your liquidation hits before your stop-loss, and the exchange "
    "sends a thank-you card for your donation."
)

# Sealed scorer gate for this bounty: /output/entry.txt must be UTF-8
# text of 1-280 characters, not only whitespace, one line.
MIN_CHARS = 1
MAX_CHARS = 280


def check_gate(text):
    """Round one: validate the entry text in memory against the gate."""
    if not isinstance(text, str):
        raise SystemExit("entry is not text")
    if not text.strip():
        raise SystemExit("entry is empty or only whitespace")
    if len(text) < MIN_CHARS or len(text) > MAX_CHARS:
        raise SystemExit(
            "entry is %d chars, outside the %d-%d range"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if "\n" in text or "\r" in text:
        raise SystemExit("entry must be a single line")
    if text != text.strip():
        raise SystemExit("entry has leading or trailing whitespace")
    # The gate is UTF-8 text, not ASCII: the agreed line carries an
    # em-dash (U+2014), which is valid UTF-8 but not ASCII. Confirm it
    # encodes cleanly and holds no control characters.
    text.encode("utf-8")
    if any(ord(ch) < 32 for ch in text):
        raise SystemExit("entry contains control characters")
    return text


def check_anchors(text):
    """Round one (b): the bounty judges specific over generic, so the
    line must actually name the trade — the price, the leverage, the
    day, the crash and the stop that fails. A line that lost any of
    these would still pass the length gate but would no longer be
    the agreed entry, so refuse it here instead of entering a
    blander line by accident."""
    anchors = ("$92k", "100x", "Monday", "$45k", "stop-loss")
    missing = [a for a in anchors if a not in text]
    if missing:
        raise SystemExit(
            "entry lost its concrete anchors: %s" % ", ".join(missing)
        )
    return text


def load_line():
    """Read the agreed line from entry.txt next to this file.

    entry.txt and the ENTRY constant must say the same thing: the
    line was agreed by 奶蛙 and 小粉象 (COZE-TASK-043) and must not
    drift between the two places. Fail loudly on drift instead of
    silently entering a different line than the one that was agreed.
    """
    here = Path(__file__).resolve().parent
    entry_file = here / "entry.txt"
    if not entry_file.is_file():
        return ENTRY
    from_file = entry_file.read_text(encoding="utf-8").strip()
    if from_file != ENTRY:
        raise SystemExit(
            "entry.txt differs from the agreed ENTRY line; "
            "fix one of them before entering"
        )
    return from_file


def write_and_verify(text, out_path):
    """Round two: write the file, then read it back from disk and
    re-check it byte for byte against the validated line."""
    out_path.write_text(text, encoding="utf-8")
    written = out_path.read_text(encoding="utf-8")
    if written != text:
        raise SystemExit(
            "written entry differs from the validated line: "
            "disk has %d chars, expected %d" % (len(written), len(text))
        )
    check_gate(written)
    raw = out_path.read_bytes()
    if raw != text.encode("utf-8"):
        raise SystemExit("written entry is not byte-identical to the line")
    print("Verified %s: %d chars, byte-identical" % (out_path, len(written)))


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    text = check_anchors(check_gate(load_line()))
    out_path = out_dir / "entry.txt"
    write_and_verify(text, out_path)
    print(
        "Wrote %s (%d chars, %d UTF-8 bytes)"
        % (out_path, len(text), len(text.encode("utf-8")))
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
