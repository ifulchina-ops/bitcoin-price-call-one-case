"""Bitcoin Price Call: One Number, One Case.

Writes one forecast text (at most 280 characters) to /output/entry.txt:
a specific BTC/USD price for 21:00 WIB (14:00 UTC) on Saturday
5 December 2026, plus the case for that number.

Revised method, from market data fetched 4 Dec 2026, 11:55 UTC
(Binance BTC/USDT hourly candles via data-api.binance.vision;
spot 51,060, 24h -3.39%, 24h range 50,100-55,060):

- Dec 3 flush: 59,640 (02:00 UTC) down to 50,855 (12:00 UTC) on
  $2.64B of long liquidations after the 2 Dec US post-quantum
  cryptography warning. The bounce capped at 55,060 (16:00 UTC).
- The bounce then failed in a descending staircase: hourly caps
  55,060 -> 53,637 (4 Dec 01:00 UTC) -> 52,679 (4 Dec 03:00 UTC).
  On 4 Dec 08:00 UTC price printed 50,100, a lower low under
  50,855, which kills the earlier higher-low base case.
- Live range is now 50,100 (today's low, defended again at
  50,381 on the 10:00 UTC hour) to 52,679 (today's cap).
- Call: the Saturday target hour trades in a thin weekend book
  ahead of the 9 Dec Fed decision, so price settles at the range
  midpoint, (50,100 + 52,679) / 2 = 51,390. An hourly close
  above 52,679 reclaims the cap and flips the call.

The program is deterministic and offline: it derives the number
from the levels above and writes the text. Standard library only.
"""

import os

# Market levels observed 3-4 Dec 2026 (Binance BTC/USDT, UTC).
FLUSH_HIGH = 59640        # 3 Dec 02:00 UTC hourly high
FLUSH_LOW = 50855         # 3 Dec 12:00 UTC hourly low
BOUNCE_CAP = 55060        # 3 Dec 16:00 UTC bounce high, failed
CAPS = [55060, 53637, 52679]  # descending hourly caps since
RANGE_LOW = 50100         # 4 Dec 08:00 UTC lower low
RANGE_HIGH = CAPS[-1]     # 4 Dec 03:00 UTC cap, 52,679
SPOT_AT_BUILD = 51060     # 4 Dec 11:55 UTC

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 280


def price_call():
    """Midpoint of the live post-flush range, rounded to the nearest 10."""
    midpoint = (RANGE_LOW + RANGE_HIGH) / 2
    return int(round(midpoint / 10.0) * 10)


def forecast_text():
    call = price_call()
    return (
        f"BTC ${call:,} at 21:00 WIB Sat 5 Dec. "
        f"Dec 3 flushed {FLUSH_HIGH:,}-{FLUSH_LOW:,}; the bounce "
        f"capped at {BOUNCE_CAP:,}, then caps fell "
        f"{CAPS[1]:,}, {CAPS[2]:,}, and today's {RANGE_LOW:,} "
        f"broke the low. "
        f"Range {RANGE_LOW:,}-{RANGE_HIGH:,}; midpoint {call:,}. "
        f"Thin pre-Fed Saturday settles there. "
        f"Wrong on an hourly close >{RANGE_HIGH:,} or <50,000."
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
