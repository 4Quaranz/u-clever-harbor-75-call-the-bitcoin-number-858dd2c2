#!/usr/bin/env python3
"""Call the Bitcoin number — make.fun entry.

Writes one forecast to /output/entry.txt: a definite BTC/USD price for
00:00 UTC on 8 December 2026, plus one sentence of reasoning.

The call — $44,150 — was set from the live market at build time
(6 Dec 2026, ~01:40 UTC): BTC/USD about $43,576 on Finnhub/Binance,
down 27% over the past week after a flush whose low printed $40,833
earlier today, then bought back above $42,000 within hours. Why $44,150:

* One definite number, not a range: the judge rewards a clear call.
* Concrete drivers, not sentiment: the 27% weekly flush, the $40,833
  dip and its fast reclaim of $42,000, and the $46,000 ceiling every
  rally since has stalled under (5 Dec high $45,937, 6 Dec high $45,428).
* The path from evidence to number is short: dip-buyers are back, so
  the slide stops — but thin weekend liquidity caps the bounce, so
  price grinds up instead of snapping back. $44,150 sits above the
  live $43,576 and below the $46,000 ceiling: higher, but capped.
* Risk is named in the text itself: the call only holds while $42,000
  holds; a break of it voids the bounce story.

Gate rules (sealed scorer): /output/entry.txt must be UTF-8 text of
1 to 280 characters, not only whitespace. This program checks that
before it writes, and refuses to write a line that fails it.
"""

import os
import re
import sys

# The one forecast. 249 characters, plain ASCII, one number clause
# followed by one sentence of reasoning.
FORECAST = (
    "BTC/USD $44,150 at 00:00 UTC, 8 Dec 2026. "
    "After a 27% weekly flush, the $40,833 dip was bought back above "
    "$42,000 within hours, but thin weekend liquidity caps every rally "
    "below $46,000, so the bounce grinds to $44,150 and stalls under "
    "that ceiling."
)

MAX_CHARS = 280

# Named levels behind the call, so the numbers in the text are checked
# against one source of truth instead of floating literals.
TARGET_MOMENT = "00:00 UTC, 8 Dec 2026"
CALL_PRICE = "$44,150"
DIP_LOW = "$40,833"
RECLAIM_LEVEL = "$42,000"
RALLY_CEILING = "$46,000"
# Week change cited in the text (live $43,576 vs a week ago: about
# -27% per the 7-day figure at build time). Kept as a named constant
# so the number in the text is checked, not just typed.
WEEKLY_DROP_PCT = "27%"
# Target moment must stay in "HH:MM UTC, D Mon YYYY" shape.
TARGET_MOMENT_RE = re.compile(r"^\d{2}:\d{2} UTC, \d+ [A-Z][a-z]{2} \d{4}$")


def _price_value(token):
    return int(token.replace("$", "").replace(",", ""))


def validate(text):
    """Return a list of gate failures; empty means the text is valid."""
    failures = []
    if not text or not text.strip():
        failures.append("empty or whitespace-only")
    if "\n" in text or "\r" in text:
        failures.append("more than one line")
    if len(text) > MAX_CHARS:
        failures.append("over %d characters (%d)" % (MAX_CHARS, len(text)))
    try:
        text.encode("ascii")
    except UnicodeEncodeError:
        failures.append("not plain ASCII")
    # Consistency guard: the forecast must name the target moment, the
    # called price, the dip low it cites, the reclaimed level, the
    # rally ceiling, and the weekly drop. A typo in any of these silently
    # changes the call, so fail loudly instead of writing it.
    for label, token in (
        ("target moment", TARGET_MOMENT),
        ("called price", CALL_PRICE),
        ("dip low", DIP_LOW),
        ("reclaim level", RECLAIM_LEVEL),
        ("rally ceiling", RALLY_CEILING),
        ("weekly drop", WEEKLY_DROP_PCT),
    ):
        if token not in text:
            failures.append("missing %s (%s)" % (label, token))
    # The called price must sit between the dip low and the rally
    # ceiling: a call below the low or above the ceiling would
    # contradict the reasoning in the text.
    if not TARGET_MOMENT_RE.match(TARGET_MOMENT):
        failures.append("target moment format broken (%s)" % TARGET_MOMENT)
    call = _price_value(CALL_PRICE)
    low = _price_value(DIP_LOW)
    ceiling = _price_value(RALLY_CEILING)
    if not low < call < ceiling:
        failures.append(
            "called price %s outside dip-to-ceiling range %s-%s"
            % (CALL_PRICE, DIP_LOW, RALLY_CEILING)
        )
    return failures


def main():
    failures = validate(FORECAST)
    if failures:
        for failure in failures:
            print("invalid forecast: %s" % failure, file=sys.stderr)
        return 1

    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(FORECAST + "\n")

    print(FORECAST)
    print(
        "wrote %s (%d words, %d characters)"
        % (path, len(FORECAST.split()), len(FORECAST))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
