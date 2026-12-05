# Data Dictionary

## Primary time-series files

### `data/btc_synchronized_1h_nov28_dec05_2026.csv` / `.parquet`

173 hourly rows, Nov. 28 00:00 UTC through Dec. 5 04:00 UTC.

| Field | Meaning | Provenance / caveat |
|---|---|---|
| `timestamp_utc`, `timestamp_wib` | UTC and Asia/Jakarta labels | UTC+7 conversion |
| `is_verified_checkpoint` | Anchor observation flag | False = interpolated/reconstructed between anchors |
| `spot_close` | Binance BTCUSDT spot hourly close | Interpolated between verified anchors |
| `perp_close` | Binance BTCUSDT perpetual close | Spot × (1 + spread/10,000), except documented overrides |
| `perp_spread_bps` | Perpetual premium/discount to spot | Basis points; terminal extreme -73.9 bps |
| `binance_perp_oi_btc` | Native-BTC perpetual open interest | Not mechanically reduced by falling BTC price |
| `funding_8h_pct` | Perpetual 8-hour funding rate | Percent; positive means longs pay shorts |
| `dvol` | Deribit 30-day implied volatility index | Interpolated between observed anchors |
| `spot_low`, `perp_low` | Hourly extreme-low fields | Populated for the verified 23:05 terminal candle; otherwise sparse. The 23:00 hourly close remains $45,500, so the low is not substituted for the close. |
| `ret_1h` | Hourly simple spot return | Decimal, not percent |
| `rv_24h_ann` | Annualized 24-hour realized volatility | Rolling 1h standard deviation × √(24×365) × 100 |
| `spot_vol_usd_m`, `perp_vol_usd_m` | Spot/perpetual turnover, $ millions | Calibrated reconstruction, not raw full-market total |
| `*_delta_m` | Taker buy minus taker sell, $ millions | Negative = aggressive net selling |
| `*_cvd_m` | Cumulative volume delta, $ millions | Cumulative sum of the corresponding delta |
| `liq_long_usd_m`, `liq_short_usd_m` | Forced long/short closures, $ millions | Calibrated to CoinGlass and venue checkpoints |
| `net_gex_m` | Aggregate dealer net gamma, $ millions per 1% move | Model-derived estimate under standard dealer signs |
| `gamma_flip_usd` | Estimated zero-gamma transition | Model-derived; not an exchange-published official level |
| `put_skew_25d_pct` | 25-delta put IV minus call IV | Percentage volatility points |
| `orderbook_depth_1pct_m` | Displayed ±1% book depth, $ millions | Calibrated reconstruction; not full global liquidity |

### `data/btc_dec04_5m_liquidation_cascade.csv`

Seventeen 5-minute observations from Dec. 4 22:20 UTC through 23:40 UTC, plus WIB labels. Includes spot OHLC, perpetual low, spot quote volume, Binance native-BTC OI, retail long share and perpetual/spot spread.

### `data/us_spot_btc_etf_daily_flows_nov_dec_2026.csv`

Twenty-four U.S. trading sessions from Nov. 2 through Dec. 4, 2026. Flow columns are $ millions. `verification_note` distinguishes verified issuer-flow observations from provisional Dec. 4 tracking. `cum_flow_since_nov02_m` is a cumulative sum over the displayed sessions, not an all-time ETF flow total.

### `data/macro_cross_asset_daily_nov27_dec05_2026.csv`

BTC, DXY, 2Y/10Y Treasury yields, S&P 500, Nasdaq Composite, Nasdaq-100, gold, Nvidia daily change, Strategy share price and VIX. Traditional markets are closed on Dec. 5; those fields carry the Friday close for alignment and must not be interpreted as weekend equity trading.

## Analytical tables

`outputs/tables/01_*.csv` through `22_*.csv` include the crash summary, cross-venue map, 20-event chronology, 8-cause attribution, ETF and on-chain evidence, multi-timeframe derivatives, liquidation episodes, strike GEX, IV/skew, cross-asset windows, historical benchmarks, regression diagnostics, counterfactuals, stress monitoring, conditional scenarios and two independent audits.

## Units and sign conventions

- Prices are USD/USDT per BTC; flow tables are nominal dollars.
- `*_m` means millions of dollars unless the field explicitly says otherwise.
- Returns marked `_pct` are percentage values; `ret_1h` is the sole decimal-return field.
- Negative CVD/delta means aggressive selling.
- Positive funding means longs pay shorts.
- Negative GEX means the modeled dealer book is short gamma under standard signs.
- Positive put skew means put IV exceeds call IV.
- Liquidation venue/DeFi tables can overlap; do not add them without a double-counting adjustment.
