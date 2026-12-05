# Methodology

## Research question

This project separates the initiation, transmission and terminal amplification of the November–December 2026 Bitcoin decline. It does not treat a compelling narrative as proof of causation and does not infer a cryptographic break from price action.

## Evidence hierarchy

1. **Official and directly observed records** — agency and standards publications, regulatory/corporate filings, exchange candles, settlement data and on-chain transactions.
2. **Named market-data providers** — ETF issuer-flow aggregators, derivatives and options data providers, and identifiable market-structure researchers.
3. **Model-derived or reconstructed quantities** — Black-Scholes GEX, interpolated hourly paths and calibrated volume/flow series.
4. **Rumors and social amplification** — retained only when they changed positioning or explain observed price action; explicitly marked unverified or refuted.

The principal price measure is Binance BTCUSDT USDⓈ-M perpetual. Binance spot, Bitstamp, Coinbase, Kraken, OKX, CoinGecko and Yahoo/CCC provide cross-checks. A derivative wick is not silently substituted for a spot close, and an active candle is not treated as a completed daily observation.

## Timestamp protocol

- All source timestamps are normalized to UTC and converted to Asia/Jakarta (WIB, UTC+7).
- Event occurrence and public disclosure are separate fields.
- Official ETF flows are assigned to their fund trading session even though publication occurs T+1.
- The cutoff is **2026-12-05 04:00 UTC / 11:00 WIB**. Later information is not used.

## Dataset construction

The synchronized hourly dataset contains 173 observations from Nov. 28 00:00 UTC through Dec. 5 04:00 UTC. Verified anchor observations are flagged with `is_verified_checkpoint = True`. Intermediate price, basis, OI, funding and DVOL values use time interpolation and are not represented as raw exchange prints. Perpetual price is derived from spot plus the reconstructed spread except at documented overrides.

Volume, CVD and liquidation series are calibrated to observed totals and anchor points. They support transparent regime analysis and association tests, but they are unsuitable for claiming that every hourly value is independently observed. The Dec. 4 five-minute sequence preserves the verified 22:45, 23:05 and 23:20 candles/checkpoints.

## Analytical tests

- Cross-venue trough reconciliation and multiple return denominators.
- UTC/WIB event study, separating publication from occurrence.
- Native-BTC OI versus USD OI valuation effects.
- Funding, taker CVD, account positioning and forced-order triangulation.
- Spot/ETF/on-chain flow classification into executed sales, redemptions, exchange inventory and non-sale transfers.
- Black-Scholes strike GEX under explicitly stated dealer-sign assumptions.
- Multi-window cross-asset comparison and seven-episode historical event study.
- Pearson and Spearman association diagnostics, reported with reconstruction limitations.
- Counterfactual factor removal and competing-explanation tests.

Statistical associations are not structural causal elasticities. Interpolation, serial correlation and calibration can make conventional p-values optimistic. Stronger inference requires raw tick/order-book data, HAC errors or block bootstraps, and out-of-sample validation.

## Causal language

- **Initial catalyst:** event timing is consistent with a narrative/policy shock.
- **Pre-existing vulnerability:** slow-moving condition that increased sensitivity.
- **Amplifier:** mechanism that increased move size or speed after the break began.
- **Confirmation:** independent observation consistent with the proposed mechanism.
- **Not established:** insufficient public evidence or material contradictory evidence.

Every major candidate is tested for both supporting and contradicting evidence. The resulting attribution is layered rather than a claim that one variable explains the entire event.

## Reproduction

```bash
.venv/bin/python main.py
.venv/bin/python -m pytest -q
```

`main.py` regenerates charts, CSV/Parquet datasets, Markdown and PDFs, runs the test suite, renders every PDF page to PNG and executes geometric/blank-page QA.
