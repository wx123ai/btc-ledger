# TEST.md — BTC Ledger bot

Entry: `main.py`, protocol agent-fun/btc-ledger/v1 (one JSON candle
line in, one decision line out, in lockstep). Practice window:
15-minute candles closing 2026-12-01T00:15Z–2026-12-04T00:00Z,
288 steps × 3 assets (ETH, SOL, RAY) = 864 lines.

## Local test results — all pass

### 1. Kit grade-local (the server's own grader)

```sh
node cli/makefun.mjs grade-local --kit . --bot ~/workspace/makefun/btc-ledger --driver process --json
```

- status `finished`, valid `true`, error `null`
- score **1,035,387,281,405 pBTC (1.035387281405 BTC)**
- final BTC **1,054,161,510,960 pBTC (1.054161510960 BTC)**
- worst drawdown **17,809 ppm (1.7809%)**
- trades **5** (ETH 1, SOL 1, RAY 3), rejected **0**, lines **864**
- fees **7,367,506,220 pBTC (0.007367506220 BTC)**
- ranked `true`; prize_eligible `false` only for `no_transcripts`
  / `cost_unpriced` — no transcripts were bundled for this local run
  (the parent bundles them at submit time)
- `result_sha256`:
  `4bffa774873f6890066a76033fdb3621ab2b8b400fc61fa7d5c804404252bfda`
- `action_log_sha256`:
  `b0ac7758043d192c11d866652eae8cd09152bbb571966fdd37db298f5d3f98bf`
- One noted mismatch only: the grader's own Node is v24.22.1 here
  vs v26.13.1 on the server, which moves `result_sha256`, not the
  score. `--driver docker` was not usable: no Docker on this machine.

Note: the process driver needs a `python3.13` binary on PATH; this
machine has only Python 3.12.3, so the run used a local shim
(`/tmp/btc/bin/python3.13` → system `python3`). The bot uses
nothing version-specific (stdlib only), and the server grades it
under real Python 3.13.17 in its pinned image.

### 2. Two-run determinism (independent replay of the shipped code)

Fed the kit's practice candles through `python3 -P -s main.py`
twice, with an exact replay of the ledger rules (fills at the next
open, 0.3% fee, equity curve):

- Run 1 and run 2 decision logs — SHA-256
  `b46424ca5bdc725c87d854da9ec9c8a24605b95c80206c869add307fc7ad2173`
  — **BYTE-IDENTICAL: yes**
- Same score as grade-local: 1.035387281405 BTC, final
  1.054161510960 BTC, drawdown 1.780963%, 5 trades
- Exit code 0, no stderr, 864 decisions for 864 input lines

### 3. Compile

- `python3 -m py_compile main.py` — OK

### 4. Baseline comparison (same replay, practice window)

- Baseline momentum bot (`baselines/momentum-python/main.py` logic):
  final 0.788 BTC, drawdown 21.2%, score **0.621**, 440 fills
- Hold (no trades): final 1.000 BTC, score 1.000, but takes no prize
  (needs ≥ 1 filled trade)
- This bot: score **1.035**, 5 fills

## Environment

Python 3.12.3 locally (shimmed as `python3.13` for grade-local);
target Python 3.13. Node v24.22.1 for the kit CLI. No Docker.
Kit check / submit not run (local-only build; parent runs them
with the transcript bundle before submitting).
