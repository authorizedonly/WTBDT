# Why The Btc Down Today? — Forensic Investigation

**Quantitative Market Research**  
Evidence cutoff: **05 December 2026, 04:00 UTC / 11:00 WIB**

This repository contains a reproducible forensic reconstruction of the November–December 2026 Bitcoin decline, including the Dec. 1–5 crash from a $61,500 local peak to a $41,689.50 Binance perpetual trough.

## Principal conclusion

A verified post-quantum policy and industry sequence became a **psychological catalyst** when it reached a market already weakened by November spot/ETF distribution. Leveraged dip-buying then supplied fuel for two liquidation cascades, while negative dealer gamma, thin order books and forced selling accelerated the terminal move. Dec. 4 AI/semiconductor weakness helped open the second leg.

The evidence **does not establish a break of Bitcoin's secp256k1 signatures, RSA, NIST post-quantum standards or Bitcoin consensus**. Dormant miner transfers were key-hygiene migrations rather than exchange sales; raw realized-loss figures require entity adjustment; Dec. 4 ETF figures remain provisional at the cutoff.

## Deliverables

- `outputs/reports/BTC_Market_Crash_Forensic_Investigation.pdf` — full 25-section institutional report.
- `outputs/reports/BTC_Market_Crash_Executive_Summary.pdf` — decision-focused executive edition.
- Matching Markdown editions in `outputs/reports/`.
- `outputs/charts/` — 12 300-DPI institutional figures.
- `outputs/tables/` — 22 CSV audit, flow, derivatives, macro, statistical and review tables.
- `data/` — hourly CSV/Parquet reconstruction, 5-minute cascade, daily ETF flows and macro closes.
- `outputs/qa_pages/` — all 91 rendered PDF pages plus automated layout QA.
- `outputs/reports/Final_Completion_Report.md` — 14-point delivery and verification report.
- `docs/methodology.md` and `docs/data_dictionary.md` — provenance, limitations and field definitions.

## Verified headline numbers

| Measure | Observation |
|---|---:|
| Dec. 1 local peak | $61,500.00 |
| Binance perpetual trough, Dec. 4 23:05 UTC | $41,689.50 |
| Peak-to-perpetual-trough | **-32.21%** in 83.58 hours |
| Binance spot trough | $42,000.00 (-31.71%) |
| Perpetual/spot trough spread | -$310.50 (-73.9 bps) |
| Completed Dec. 4 UTC close | ~$45,500.00 |
| Dec. 5 03:15 UTC active observation | $43,671.35 |
| Native-BTC Binance OI build | +21.6% to 124,239 BTC |
| Wave-1 / Wave-2 liquidations | ~$2.81B / ~$3.79B |
| Estimated Dec. 4 full-chain net GEX | -$45.8M per 1% move |

## Repository layout

```text
src/                  Analysis, statistics, chart and publishing modules
data/                 Exported CSV/Parquet research datasets
outputs/charts/        12 300-DPI figures
outputs/tables/        22 structured CSV tables
outputs/reports/       Full and executive Markdown/PDF editions + build manifest
outputs/qa_pages/      Per-page PDF renders and QA report
tests/                 18 unit and data-integrity tests
docs/                  Methodology and data dictionary
main.py                End-to-end build, test and render-QA pipeline
```

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install pandas numpy matplotlib scipy reportlab pypdf pymupdf pillow duckdb pyarrow pytest tabulate
```

## Reproduce everything

```bash
.venv/bin/python main.py
```

Useful options:

```bash
.venv/bin/python main.py --skip-tests       # rebuild artifacts and render QA
.venv/bin/python main.py --reports-only     # rebuild reports from existing charts/data
.venv/bin/python main.py --skip-qa          # skip PDF rendering (not used for final QA)
.venv/bin/python -m pytest -q               # run unit and integrity tests
```

## Evidence boundaries

- Intermediate hourly observations are interpolated and explicitly flagged; not every point is a raw exchange print.
- CVD, volume, depth, liquidation and GEX series include calibrated/model-derived elements.
- GEX assumes dealers are long calls and short puts; OTC and dynamic books are not observed.
- ETF redemptions are not assumed to map one-for-one to immediate market sells, particularly with in-kind settlement and basis unwinds.
- Liquidation venue and DeFi tables can overlap and must not be blindly summed.
- Statistical associations do not establish structural causal elasticities.

## Risk notice

Educational research only. This repository is not investment, legal, tax or security advice and contains no recommendation to buy, sell, hedge or size a position. Conditional scenarios are monitoring frameworks, not forecasts or price targets.
