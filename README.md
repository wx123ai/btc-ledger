# BTC Ledger bot

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/wx123ai/btc-ledger/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/wx123ai/btc-ledger/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A make.fun bounty entry ($50: 1st $30, 2nd $14, 3rd $6; deadline
2026-12-11 20:00 Asia/Shanghai). The bot starts with 1 BTC of paper
money and trades ETH, SOL and RAY against BTC on 15-minute candles
(the assets the kit records), paying a 0.3% fee per trade, scored on
final BTC × (1 − worst drawdown).

## Strategy

Trend following with a hard floor under losses — see
[STRATEGY.md](STRATEGY.md). Buy 30% of holdings when the 8-candle
(2 h) SMA is more than 1% above the 32-candle (8 h) SMA and the close
is above the fast SMA; at most 3 positions. Sell everything on a 3%
stop-loss from the fill price, a 4% trailing stop from the peak close,
or a trend flip; rest 8 steps after a sell. No signal, no trade.

## Run it

```sh
python3 -P -s main.py < candles.ndjson > decisions.ndjson
```

Python 3.13, standard library only. One JSON candle line in on
stdin, exactly one decision line out on stdout, in lockstep, until
stdin closes. Deterministic: integer arithmetic only, no randomness,
no clock, no network, nothing on stderr.

## Files

- `main.py` — the bot (the entrypoint the grader runs)
- `STRATEGY.md` — how the bot decides
- `TEST.md` — local test results
- `LICENSE` — MIT

## Local results (practice window, 1–4 Dec 2026, 288 steps)

- Final BTC **1.0542**, worst drawdown **1.78%**, score **1.0354**
  (practice score; the final window is recorded after entries close)
- 5 filled trades; the baseline momentum bot scores 0.621 on the
  same window (see `TEST.md`)
