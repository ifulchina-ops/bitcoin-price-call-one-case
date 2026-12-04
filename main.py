"""Bitcoin Price Call: One Number, One Case.

Writes one forecast text (at most 280 characters) to /output/entry.txt:
a specific BTC/USD price for 21:00 WIB (14:00 UTC) on Saturday
5 December 2026, plus the case for that number.

Method, from market data fetched 4 Dec 2026, 03:41 UTC (Coinbase
BTC-USD hourly candles and ticker; crash reporting the same morning):

- Crash leg: 59,374 (3 Dec 04:00 UTC) down to 50,730 (3 Dec 12:00 UTC),
  the lowest print since August 2024, after the 2 Dec US post-quantum
  cryptography warning. Spot at build time: 52,382.
- The bounce retraced only about 19% of that leg and kept failing
  lower: hourly highs 54,468 -> 53,725 -> 53,527 -> 53,404, still
  under the 52,884 on-chain realized price. 133k BTC moved to
  exchanges during the selloff, capping relief rallies.
- The floor held as a higher-low base (50,730 / 50,896 / 51,074):
  RSI near 17 and $2.64B of liquidations flushed leveraged longs,
  so a fresh low needs new fuel.
- Call: the Saturday target hour trades in a thin weekend book
  (no spot-ETF or CME flow) ahead of the 9 Dec Fed decision, so
  price settles at the base midpoint, (50,730 + 53,404) / 2 = 52,067,
  rounded to 52,070. An hourly close above 53,527 breaks the
  lower-high cap and flips the call.

The program is deterministic and offline: it derives the number
from the levels above and writes the text. Standard library only.
"""

import os

# Market levels observed 3-4 Dec 2026 (Coinbase BTC-USD, UTC).
CRASH_HIGH = 59374        # 3 Dec 04:00 UTC hourly high
CRASH_LOW = 50730         # 3 Dec 12:00 UTC hourly low
SPOT_AT_BUILD = 52382     # 4 Dec 03:41 UTC ticker
REALIZED_PRICE = 52884    # on-chain realized price, regained then lost
BOUNCE_CAPS = [54468, 53725, 53527, 53404]  # descending hourly highs
EXCHANGE_INFLOW_BTC = 133000  # BTC moved to exchanges in the selloff
RSI = 17
LIQUIDATIONS_USD = "2.64B"

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 280


def retrace_percent():
    """How much of the crash leg spot had retraced at build time."""
    leg = CRASH_HIGH - CRASH_LOW
    return round((SPOT_AT_BUILD - CRASH_LOW) / leg * 100)


def price_call():
    """Base midpoint of the post-crash range, rounded to the nearest 10."""
    midpoint = (CRASH_LOW + BOUNCE_CAPS[-1]) / 2
    return int(round(midpoint / 10.0) * 10)


def forecast_text():
    call = price_call()
    pct = retrace_percent()
    return (
        f"BTC ${call:,} at 21:00 WIB Sat 5 Dec. "
        f"Quantum crash {CRASH_HIGH:,}-{CRASH_LOW:,} "
        f"bounced back {pct}%: caps {BOUNCE_CAPS[0]:,}-{BOUNCE_CAPS[-1]:,}, "
        f"under {REALIZED_PRICE:,} realized price, "
        f"{EXCHANGE_INFLOW_BTC // 1000}k BTC to exchanges. "
        f"RSI {RSI}, ${LIQUIDATIONS_USD} flushed longs: higher low holds; "
        f"thin pre-Fed Sat settles at midpoint ({CRASH_LOW:,}+{BOUNCE_CAPS[-1]:,})/2. "
        f"Flip: close >{BOUNCE_CAPS[2]:,}."
    )


def main():
    text = forecast_text()
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"forecast is {len(text)} chars, cap is {MAX_CHARS}")
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    print(f"chars: {len(text)}")


if __name__ == "__main__":
    main()
