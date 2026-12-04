"""Bitcoin Price Call: One Number, One Case.

Writes one forecast text (at most 280 characters) to /output/entry.txt:
a specific BTC/USD price for 21:00 WIB (14:00 UTC) on Saturday
5 December 2026, plus the case for that number.

Revised method, from market data fetched 5 Dec 2026, 06:32 WITA
(4 Dec 22:32 UTC; Binance BTC/USDT hourly and 15-minute candles via
data-api.binance.vision, cross-checked on Coinbase spot):

- Spot 48,277 (Binance 22:32 UTC), 24h -10.77%, 24h range
  47,500-54,252. Coinbase spot 48,164 at the same minute.
- The post-flush floor at 50,100 held twice on 4 Dec (08:00 and
  17:00 UTC hours), then broke: hourly closes 49,005 (18:00 UTC),
  48,786 (19:00), 48,792 (20:00), 48,077 (21:00), 48,260 (22:00).
  The flush low printed 47,500 in the 20:00 UTC hour.
- Rebounds since the break are capped lower each time: 48,980
  (20:30 UTC), 48,895 (21:00), 48,779 (22:00), 48,407 (22:15),
  while 15-minute lows rise off 47,500. The live range is now
  47,500-48,980.
- Call: the Saturday target hour trades in a thin weekend book
  ahead of the 9 Dec Fed decision, so price settles at the new
  range midpoint, (47,500 + 48,980) / 2 = 48,240, just under
  spot. An hourly close above 48,980 reclaims the cap and flips
  the call; a close under 47,500 extends the flush.

The program is deterministic and offline: it derives the number
from the levels above and writes the text. Standard library only.
"""

import os

# Market levels observed 4-5 Dec 2026 (Binance BTC/USDT, UTC).
FLOOR = 50100             # defended 08:00 + 17:00 UTC, lost 18:00 UTC
BREAK_CLOSES = [49005, 48786, 48792, 48077, 48260]  # hourly closes <50k
RANGE_LOW = 47500         # 4 Dec 20:00 UTC flush low
CAPS = [48980, 48895, 48779, 48407]  # falling rebound caps since
RANGE_HIGH = CAPS[0]      # first post-break cap, 48,980
SPOT_AT_BUILD = 48277     # 4 Dec 22:32 UTC

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 280


def price_call():
    """Midpoint of the live post-breakdown range, nearest 10."""
    midpoint = (RANGE_LOW + RANGE_HIGH) / 2
    return int(round(midpoint / 10.0) * 10)


def forecast_text():
    call = price_call()
    return (
        f"BTC ${call:,} at 21:00 WIB Sat 5 Dec. "
        f"The {FLOOR:,} floor held twice Dec 4, then broke: "
        f"closes {BREAK_CLOSES[0]:,}, {BREAK_CLOSES[3]:,}, "
        f"flush low {RANGE_LOW:,}, rebounds capped "
        f"{CAPS[0]:,}, {CAPS[1]:,}. "
        f"Range {RANGE_LOW:,}-{RANGE_HIGH:,}; midpoint {call:,}. "
        f"Thin pre-Fed Saturday settles there. "
        f"Wrong on a close >{RANGE_HIGH:,} or <{RANGE_LOW:,}."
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
