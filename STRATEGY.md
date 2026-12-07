# STRATEGY.md — BTC Ledger bot

## Goal

Start with 1 BTC of paper money, trade ETH, SOL and RAY against BTC on
15-minute candles (the assets the kit actually records; the brief's
other eleven are not recorded), pay 0.3% per trade, and maximise
final BTC × (1 − worst drawdown). Keeping BTC matters as much as
growing it: a deep drawdown multiplies the final BTC down, so the bot
trades rarely, only on a clear trend, and cuts losers fast.

## How the bot decides

One decision per candle line, per asset, from that asset's own closes
quoted in BTC. All arithmetic is exact integer math on the pBTC price
strings; no floats, no randomness, no clock, no network.

- **Trend filter (entry).** Fast SMA of 8 closes (2 h) vs slow SMA of
  32 closes (8 h). Buy only when the fast SMA is more than 1.0% above
  the slow SMA **and** the latest close is above the fast SMA. No
  signal, no trade.
- **Size.** Buy 30% of total holdings per asset, at most one position
  per asset and at most 3 open positions, so at least 10% stays in BTC
  and three same-step buys (90%) can never be rejected for
  insufficient BTC.
- **Exits (sell 100%).** Whichever comes first: a 3% stop-loss from
  the fill price (the next candle's open), a 4% trailing stop from the
  highest close since entry, or a trend flip (fast SMA back at or
  below the slow SMA).
- **Cooldown.** After a sell, the asset rests 8 steps (2 h) before it
  can be bought again, so a whipsaw does not pay the 0.3% fee twice.
- **Fill tracking.** An order fills at the next candle's open, so the
  bot marks a position held (and records its entry price) only when
  the asset's next line closes exactly one step later; a later line
  means the order was rejected for a missing candle and nothing
  changed.

## Why this shape

The baseline momentum bot buys every up candle and sells every down
one: on the practice window it makes 440 fills and finishes at
0.788 BTC with a 21.2% drawdown (score 0.621). A trend filter with a
1% threshold, a stop-loss and a cooldown makes 5 fills on the same
window and finishes at 1.054 BTC with a 1.78% drawdown (score 1.035).
The parameters sit on a plateau — neighbouring settings (fast 8–12,
slow 24–48, threshold 0.5–1.5%) all score 1.03–1.04 — so the result
does not depend on one tuned number.

## Risks

The final window (11–14 Dec 2026) is recorded after entries close
and may trend the other way; the stop-loss and the trend-flip exit
are what limit the damage then. A sideways market means few or no
trades, in which case the bot keeps close to 1 BTC rather than
churning it away in fees.
