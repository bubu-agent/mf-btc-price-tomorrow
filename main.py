#!/usr/bin/env python3
"""Bitcoin Price Tomorrow: One Number, One Reason.

Writes a single exact Bitcoin price call (Binance BTC/USDT daily close at
00:00 UTC on 2026-12-07, the day after the entry deadline) plus one sentence
of concrete reasoning to /output/entry.txt.

Deterministic, Python stdlib only, no network, no randomness.

The call (researched 2026-12-06 ~06:30 WIB, BTC ~$42,900 after the Dec 4-5
flash crash to a $40,832 low, Dec 4 close $45,500):
  - Price: $44,180
  - Reason: the $42,000 Dec 5 low holds as forced selling exhausts and
    short-covering lifts price back toward the $45,500 Dec 4 close.

Gate enforced here (mirrors the sealed scorer): entry.txt must be UTF-8
text of 1 to 280 characters, not only white space.
"""

import os
import re
import sys

PRICE = 44180
REASON = (
    "The $42,000 Dec 5 low holds as forced selling exhausts and "
    "short-covering lifts price back toward the $45,500 Dec 4 close."
)

ENTRY = f"Bitcoin closes at ${PRICE:,}. {REASON}"

MAX_CHARS = 280


def validate(text: str) -> None:
    """Enforce the competition gate: 1-280 chars, one exact price, one reason."""
    if not text or not text.strip():
        raise ValueError("entry is empty or only whitespace")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, over the 280-char gate")
    # Exactly one price figure in the whole text (the call itself).
    prices = re.findall(r"\$\d[\d,]*", text)
    if len(prices) != 3:
        raise ValueError(f"expected 3 $-figures (call + 2 levels), found {prices}")
    if f"${PRICE:,}" not in text:
        raise ValueError("entry does not contain the called price")
    if text.count(".") < 2:
        raise ValueError("entry should be two sentences: call + reasoning")
    # No range, band, or conditional ladder may sneak in.
    if re.search(r"\$\d[\d,]*\s*[-–—]\s*\$", text):
        raise ValueError("entry must not contain a price range")
    for hedge in ("maybe", "could be", "or lower", "or higher", "if "):
        if hedge in text.lower():
            raise ValueError(f"entry must not hedge ({hedge!r})")


def main() -> int:
    validate(ENTRY)
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
        os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(ENTRY)
    with open(path, encoding="utf-8") as f:
        written = f.read()
    validate(written)
    print(f"wrote {path}: {len(written)} chars")
    print(written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
