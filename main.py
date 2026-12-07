# BTC Ledger bot (agent-fun/btc-ledger/v1), Python 3.13, standard library only.
#
# Protocol: one JSON candle line per asset on stdin, exactly one decision
# line on stdout per input line, in lockstep, until stdin closes:
#   in:  {"asset":"ETH","t":<close ms>,"open":"...","high":"...","low":"...","close":"...","volume":"0"}
#   out: {"action":"hold"} | {"action":"buy","pct":N} | {"action":"sell","pct":N}  (N whole, 20..100)
# Prices are decimal integer strings in pBTC (10^-12 BTC) per whole unit.
# An order fills at the open of the asset's next candle with a 0.3% fee;
# an order whose asset has no candle at the next step never fills.
#
# Strategy (see STRATEGY.md): per-asset trend following on closes quoted
# in BTC. Buy 30% of total holdings when the fast SMA (8 candles, 2h) is
# more than 1% above the slow SMA (32 candles, 8h) and the close is above
# the fast SMA; at most one position per asset, at most 3 open at once.
# Sell 100% on a 3% stop-loss from the fill price, a 4% trailing stop
# from the peak close since entry, or a trend flip (fast SMA back at or
# below the slow SMA). After a sell, the asset rests 8 steps (2h) so a
# whipsaw does not pay the 0.3% fee twice. No trade without a signal.
#
# Deterministic: integer arithmetic only (prices are compared as Python
# ints, never floats), no randomness, no clock, no network, no I/O
# besides stdin/stdout, nothing written to stderr.
#
# The grader runs `python3 -P -s /bot/main.py` with this directory
# mounted at /bot.

import json
import sys

STEP_MS = 15 * 60_000
FAST = 8          # fast SMA length, in 15-minute candles (2 hours)
SLOW = 32         # slow SMA length (8 hours)
HISTORY = 64      # closes kept per asset (covers SLOW with room)
THR_PER_MILLE = 10   # buy only when fast SMA exceeds slow SMA by > 1.0%
BUY_PCT = 30      # percent of total holdings per buy (min allowed is 20)
SELL_PCT = 100    # always close the whole position
MAX_POSITIONS = 3
STOP_PCT = 3      # stop-loss from the fill (entry) price, in percent
TRAIL_PCT = 4     # trailing stop from the peak close since entry, in percent
COOLDOWN = 8      # steps to rest an asset after a sell (2 hours)

HOLD = {"action": "hold"}


class AssetView:
    """One asset's state: closes, whether held, the pending order, and
    the entry/peak prices and cooldown after a sell."""

    __slots__ = ("closes", "held", "pending", "entry", "peak", "cool_until", "n")

    def __init__(self):
        self.closes = []      # closes, oldest first, at most HISTORY
        self.held = False     # a filled position is open
        self.pending = None   # None or (side, t) of the order decided on the last line
        self.entry = 0        # fill price (next candle's open) of the open position
        self.peak = 0         # highest close since entry
        self.cool_until = -1  # asset line count before which no new buy
        self.n = 0            # lines seen for this asset


def _sma(closes, length):
    return sum(closes[-length:]) // length


def decide(views, held_count, line):
    """The decision for one candle line. A line that cannot be read
    (never sent by the replay) is answered hold, so the bot stays in
    lockstep whatever comes."""
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset, t, open_, close = c.get("asset"), c.get("t"), c.get("open"), c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return HOLD
    if not (isinstance(open_, str) and open_.isascii() and open_.isdigit()
            and isinstance(close, str) and close.isascii() and close.isdigit()):
        return HOLD
    if len(open_) > 20 or len(close) > 20:
        return HOLD
    view = views.setdefault(asset, AssetView())
    view.n += 1
    # The order decided on this asset's previous line filled at this
    # candle's open only when this is the very next step; a later line
    # means the asset had no candle at the next step and the order was
    # rejected, so nothing changed.
    if view.pending is not None:
        if t == view.pending[1] + STEP_MS:
            view.held = view.pending[0] == "buy"
            if view.held:
                view.entry = int(open_)
                view.peak = int(close)
        view.pending = None
    o, k = int(open_), int(close)
    view.closes.append(k)
    if len(view.closes) > HISTORY:
        view.closes.pop(0)
    if view.held:
        if k > view.peak:
            view.peak = k
        flip = False
        if len(view.closes) >= SLOW:
            flip = _sma(view.closes, FAST) <= _sma(view.closes, SLOW)
        if (k * 100 < view.entry * (100 - STOP_PCT)
                or k * 100 < view.peak * (100 - TRAIL_PCT)
                or flip):
            view.pending = ("sell", t)
            view.cool_until = view.n + COOLDOWN
            return {"action": "sell", "pct": SELL_PCT}
        return HOLD
    # Not held: buy only on a clear trend, with room for one more position.
    if view.n < view.cool_until:
        return HOLD
    if len(view.closes) < SLOW:
        return HOLD
    if held_count >= MAX_POSITIONS:
        return HOLD
    fast = _sma(view.closes, FAST)
    slow = _sma(view.closes, SLOW)
    if fast * 1000 <= slow * (1000 + THR_PER_MILLE):
        return HOLD
    if k < fast:
        return HOLD
    view.pending = ("buy", t)
    return {"action": "buy", "pct": BUY_PCT}


def main():
    """Answer every line on stdin (split on "\n" alone; an empty one too,
    with a hold) with one decision line on stdout, flushed at once,
    until end of input."""
    views = {}
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        held_count = sum(1 for v in views.values()
                         if v.held or (v.pending is not None and v.pending[0] == "buy"))
        out.write(json.dumps(decide(views, held_count, line),
                             separators=(",", ":")) + "\n")
        out.flush()


main()
