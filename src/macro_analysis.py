"""
Macroeconomic & Cross-Asset Analysis (Part 8) + Historical Stress Benchmarking (Part 10).
"""

from __future__ import annotations
import pandas as pd


def get_daily_macro_cross_asset_df() -> pd.DataFrame:
    """
    Verified daily cross-asset closes from Nov 27 to Dec 4, 2026 (plus Dec 5 crypto/weekend carryover).
    Sources: FRED (DGS10/DGS2), U.S. Treasury End-of-Day Curve, Reuters, Goodman Macro, Globicus, Binance.
    Note: Traditional markets closed Saturday Dec 5; Dec 5 shows weekend BTC vs Friday TradFi close.
    """
    rows = [
        # (date, btc_spot, dxy, ust_2y_pct, ust_10y_pct, sp500, nasdaq_comp, nasdaq_100, gold_fut, nvda_chg_pct, mstr_usd, vix)
        ("2026-11-27", 59483.45, 104.35, 4.74, 4.94, 7331.20, 24415.00, 27010.00, 3628.00,  0.40, 88.50, 23.81),
        ("2026-11-30", 59612.76, 104.44, 4.74, 4.93, 7344.73, 24479.21, 27066.35, 3637.90,  0.85, 85.10, 19.25),
        ("2026-12-01", 59696.32, 104.74, 4.84, 5.06, 7404.20, 24800.05, 27523.77, 3600.40,  2.15, 86.20, 18.90),
        ("2026-12-02", 58865.80, 104.85, 4.86, 5.07, 7401.26, 24689.01, 27368.50, 3661.60, -3.50, 83.97, 18.38),
        ("2026-12-03", 52854.80, 105.04, 4.86, 5.08, 7405.98, 24773.02, 27610.99, 3770.90, -0.76, 70.92, 18.46),
        ("2026-12-04", 45500.00, 104.94, 4.79, 5.01, 7297.07, 24186.78, 26895.39, 3820.10, -7.81, 64.40, 21.67),
        ("2026-12-05", 43671.35, 104.94, 4.79, 5.01, 7297.07, 24186.78, 26895.39, 3820.10,  0.00, 64.40, 21.67),
    ]
    df = pd.DataFrame(
        rows,
        columns=[
            "date",
            "btc_spot_usd",
            "dxy",
            "ust_2y_pct",
            "ust_10y_pct",
            "sp500",
            "nasdaq_comp",
            "nasdaq_100",
            "gold_usd",
            "nvda_daily_pct",
            "mstr_usd",
            "vix",
        ],
    )
    df["date"] = pd.to_datetime(df["date"])
    # Indexed series (Nov 30, 2026 = 100.0)
    for col in ["btc_spot_usd", "sp500", "nasdaq_comp", "nasdaq_100", "gold_usd", "dxy"]:
        df[f"{col}_idx"] = df[col] / df[col].iloc[1] * 100.0
    return df


def get_multi_window_cross_asset_returns_df() -> pd.DataFrame:
    """
    Compare synchronized returns across 1H, 4H, 24H, 48H, and Full Event Windows (Part 8).
    """
    rows = [
        {
            "window": "1H: NFP Release Shock (Dec 4 13:30–14:30 UTC)",
            "btc_pct": "-1.15%",
            "nasdaq_comp_pct": "-1.30% (open)",
            "sp500_pct": "-0.70% (open)",
            "gold_pct": "+1.73% ($3,637→$3,700)",
            "dxy_chg": "-0.45% (105.17→104.70)",
            "ust_2y_bps": "-5.0 bps",
            "ust_10y_bps": "-3.6 bps",
            "regime_interpretation": "Jobs miss (-6k vs +90k) lifted Gold & Treasuries, while BTC sold off with US tech open.",
        },
        {
            "window": "4H: Wave 1 Crypto Crash (Dec 3 08:00–12:00 UTC)",
            "btc_pct": "-11.40%",
            "nasdaq_comp_pct": "-0.35% (futures)",
            "sp500_pct": "-0.25% (futures)",
            "gold_pct": "+0.85%",
            "dxy_chg": "+0.08%",
            "ust_2y_bps": "+0.5 bps",
            "ust_10y_bps": "+1.0 bps",
            "regime_interpretation": "Purely crypto-endogenous breakdown; TradFi futures barely moved while BTC plunged $6,500.",
        },
        {
            "window": "4H: Wave 2 Late-Friday Flush (Dec 4 20:00–00:00 UTC)",
            "btc_pct": "-6.59% (-14.4% to wick)",
            "nasdaq_comp_pct": "Closed (-2.37% session)",
            "sp500_pct": "Closed (-1.47% session)",
            "gold_pct": "Closed (+1.30% session)",
            "dxy_chg": "Closed (-0.10% session)",
            "ust_2y_bps": "Closed (-7.0 bps)",
            "ust_10y_bps": "Closed (-7.0 bps)",
            "regime_interpretation": "After-hours weekend-transition crypto liquidation cascade after Wall Street cash close.",
        },
        {
            "window": "24H: Wave 1 Session (Dec 3 Close vs Dec 2 Close)",
            "btc_pct": "-10.21%",
            "nasdaq_comp_pct": "+0.34%",
            "sp500_pct": "+0.06%",
            "gold_pct": "+2.98%",
            "dxy_chg": "+0.18%",
            "ust_2y_bps": "0.0 bps (4.86%)",
            "ust_10y_bps": "+1.0 bps (5.08%)",
            "regime_interpretation": "Decisive divergence: Nasdaq (+0.34%) & cybersecurity stocks (+13%) ROSE while BTC crashed.",
        },
        {
            "window": "24H: Wave 2 Session (Dec 4 Close vs Dec 3 Close)",
            "btc_pct": "-13.92% (-17.3% to Sat)",
            "nasdaq_comp_pct": "-2.37% (NDX -2.59%)",
            "sp500_pct": "-1.47%",
            "gold_pct": "+1.30% ($3,820.10)",
            "dxy_chg": "-0.10% (104.94)",
            "ust_2y_bps": "-7.0 bps (4.79%)",
            "ust_10y_bps": "-7.0 bps (5.01%)",
            "regime_interpretation": "BTC tracked AI/Semiconductor equity rout (NVDA -7.81%) and ignored lower yields / weaker USD.",
        },
        {
            "window": "48H: Combined Crash Core (Dec 2 Close → Dec 4 Close)",
            "btc_pct": "-22.71% (-29.2% to wick)",
            "nasdaq_comp_pct": "-2.03%",
            "sp500_pct": "-1.41%",
            "gold_pct": "+4.33%",
            "dxy_chg": "+0.09%",
            "ust_2y_bps": "-7.0 bps",
            "ust_10y_bps": "-6.0 bps",
            "regime_interpretation": "Gold acted as true quantum/macro safe haven (+4.33%); BTC suffered 11x the drawdown of Nasdaq.",
        },
        {
            "window": "Full Week Event Window (Nov 30 Close → Dec 5 03:15 UTC)",
            "btc_pct": "-26.74% (-32.2% peak-low)",
            "nasdaq_comp_pct": "-1.19% (to Fri close)",
            "sp500_pct": "-0.65% (to Fri close)",
            "gold_pct": "+5.01% (to Fri close)",
            "dxy_chg": "+0.48% (6th wk gain)",
            "ust_2y_bps": "+5.0 bps",
            "ust_10y_bps": "+8.0 bps",
            "regime_interpretation": "Macro rate-hike repricing set background stress, but crypto-specific catalysts & leverage drove >85% of variance.",
        },
    ]
    return pd.DataFrame(rows)


def get_historical_crash_comparisons_df() -> pd.DataFrame:
    """Historical event-study comparison across major Bitcoin market stress episodes (Part 10 & Ch. 19)."""
    episodes = [
        {
            "episode": "Mar 12–13, 2020 (COVID-19 'Black Thursday')",
            "peak_to_trough_pct": -52.2,
            "duration_days": 2.0,
            "primary_catalyst": "Global dash-for-cash pandemic liquidity freeze",
            "derivatives_role": "BitMEX inverse-perp collateral death spiral; engine halt averted zero bid",
            "spot_etf_regime": "Pre-ETF era",
            "options_gex_role": "Small options market; realized vol >180%",
            "macro_alignment": "Extreme cross-asset correlation (S&P 500 -9.5%, Gold -3.5% same day)",
            "key_similarity_or_difference": "Like Dec 2026, BTC traded ~30% below 200W MA; unlike Dec 2026, 2020 was a universal USD liquidity seizure.",
        },
        {
            "episode": "May 19, 2021 (Leverage & Mining Ban Unwind)",
            "peak_to_trough_pct": -36.8,
            "duration_days": 1.5,
            "primary_catalyst": "China mining/financial ban + ESG narrative shock after months of retail euphoria",
            "derivatives_role": "~$8.6B liquidations on extreme positive funding (>0.10%/8h)",
            "spot_etf_regime": "Pre-ETF era (Grayscale GBTC trust discount widening)",
            "options_gex_role": "Moderate short-gamma acceleration on Deribit below $40,000",
            "macro_alignment": "Isolated crypto crash; Nasdaq flat/recovering",
            "key_similarity_or_difference": "Pre-crash funding in May 2021 was 10x more euphoric than Dec 2026; Dec 2026 leverage built *during* the dip.",
        },
        {
            "episode": "Nov 8–10, 2022 (FTX / Alameda Insolvency)",
            "peak_to_trough_pct": -26.9,
            "duration_days": 3.0,
            "primary_catalyst": "Counterparty fraud & exchange bankruptcy run",
            "derivatives_role": "Forced balance-sheet unwinds; DVOL ~96–100; 1M put skew ~29–32%",
            "spot_etf_regime": "Pre-ETF era; 160,000 BTC/day peak exchange inflow",
            "options_gex_role": "Deep negative GEX & put-wall breaches at $18k/$16k",
            "macro_alignment": "Diverged from rebounding equities post-US CPI",
            "key_similarity_or_difference": "Closest match in DVOL (95.6), 25d put skew (29.3%), and exchange inflows (133k BTC)—yet Dec 2026 had ZERO counterparty insolvency.",
        },
        {
            "episode": "Aug 4–5, 2024 (Yen Carry-Trade Unwind)",
            "peak_to_trough_pct": -22.5,
            "duration_days": 3.0,
            "primary_catalyst": "Bank of Japan hike + weak US jobs recession scare + Jump Crypto flows",
            "derivatives_role": "$1.1B 24h liquidations; weekend slippage tripled on US spot venues",
            "spot_etf_regime": "Active US Spot ETFs (-$168M Aug 5 outflow; heavy volume)",
            "options_gex_role": "Negative GEX across $54k–$60k amplified Sunday-night drop to $49,000",
            "macro_alignment": "Synchronized global risk-off (Nikkei -12.4%, VIX 65 intraday)",
            "key_similarity_or_difference": "Demonstrated thin weekend crypto liquidity + ETF regime, but reversed rapidly once TradFi stabilized.",
        },
        {
            "episode": "Oct 10–11, 2025 ($19B Post-ATH Leverage Shock)",
            "peak_to_trough_pct": -14.5,
            "duration_days": 2.0,
            "primary_catalyst": "Post-$126,200 ATH crowded leverage flush & market-maker risk-limit cuts",
            "derivatives_role": "Record ~$19B multi-asset liquidations; permanently reduced 2% book depth by ~30%",
            "spot_etf_regime": "Active ETFs ($110B+ AUM); start of basis-trade compression",
            "options_gex_role": "Call-wall gamma unpinning transitioned into neutral/short gamma",
            "macro_alignment": "Crypto-led deleveraging from cycle highs",
            "key_similarity_or_difference": "Created the structural order-book depth impairment that left late-2026 markets brittle.",
        },
        {
            "episode": "Jun 1–4, 2026 (Hormuz & Basis-Unwind Selloff)",
            "peak_to_trough_pct": -16.4,
            "duration_days": 4.0,
            "primary_catalyst": "Record -$3.4B weekly ETF outflows (CME basis compression) + Strait of Hormuz shock",
            "derivatives_role": "$1.84B (Jun 3) + $1.1B (Jun 4) liquidations; OI flushed -22%, funding flipped negative",
            "spot_etf_regime": "13-session -$4.36B ETF outflow streak",
            "options_gex_role": "Moderate negative GEX around $65,000 strike",
            "macro_alignment": "Global equities at record highs; oil/yields higher",
            "key_similarity_or_difference": "Direct structural rehearsal for Nov–Dec 2026 ETF basis-trade drain, but lacked a protocol-level trust scare.",
        },
        {
            "episode": "Dec 1–5, 2026 (Quantum/AI Scare & Dip-Buyer Cascade)",
            "peak_to_trough_pct": -32.2,
            "duration_days": 3.5,
            "primary_catalyst": "NSA/CISA/8-Tech PQC statements + Prince ECC tweet hitting a pre-weakened market (-23.2% Nov)",
            "derivatives_role": "Counter-trend +21.6% Binance BTC OI dip-buying wiped out in $2.81B + $3.79B cascades",
            "spot_etf_regime": "Record -$6.2B Nov outflows + -$715.6M Dec 3 outflow on $10.85B volume",
            "options_gex_role": "Deep negative GEX (-$45.8M to -$52.6M/1%); $50k put wall (-$16.6M) acted as trapdoor",
            "macro_alignment": "Split: Dec 3 diverged from rising stocks; Dec 4 coupled with -6k NFP & NVDA/Nasdaq (-2.37%) rout",
            "key_similarity_or_difference": "Unique 'base-layer psychological scare + retail leveraged dip-buying + short-gamma put wall' compound cascade.",
        },
    ]
    return pd.DataFrame(episodes)


def get_future_stress_monitoring_framework_df() -> pd.DataFrame:
    """Educational Market-Stress Monitoring Framework (Part 10 & Output 5)."""
    indicators = [
        {
            "category": "1. Fundamental Catalyst",
            "metric": "Primary-Source Cryptographic & Regulatory Triage Score",
            "data_source": "NIST, NSA/CISA Advisories, CIRG Statements, Bitcoin Optech / Delving Bitcoin",
            "timeframe": "Event-driven / Real-time",
            "normal_range": "Routine standards updates; asymptotic complexity >2^128 ops",
            "elevated_condition": "Official PQC timeline acceleration OR executive social amplification naming ECC/RSA",
            "extreme_condition": "Demonstrated polynomial/sub-exponential classical or CRQC attack <2^80 ops on secp256k1",
            "limitations_and_false_alarms": "High false-alarm rate from social media rumors (e.g., Nov 29 RSA & Dec 4 P=BQP hoaxes) and misread NSS hardware advisories.",
            "validation_method": "Event-study abnormal return & realized-vol comparison across verified vs refuted security disclosures.",
        },
        {
            "category": "2. Spot Flow & ETFs",
            "metric": "Rolling 10-Session Spot BTC ETF Net Flow + Coinbase Spot CVD",
            "data_source": "Farside Investors, SoSoValue, Issuer Filings, CoinGlass Per-Venue Spot CVD",
            "timeframe": "Daily (ETF) / 1H (Spot CVD)",
            "normal_range": "10d ETF flow within ±$1.0B; Coinbase Spot Taker Buy Share 49.0%–51.5%",
            "elevated_condition": "10d ETF flow < -$2.0B (p10 historical) AND Coinbase 24h Spot CVD < -$150M",
            "extreme_condition": "10d ETF flow < -$4.0B (p02 historical) OR single-day outflow >$650M on >$8B ETF turnover",
            "limitations_and_false_alarms": "CME cash-and-carry unwinds (~4.8% basis) generate non-directional ETF redemptions; SEC in-kind rules delay spot impact.",
            "validation_method": "Regress subsequent 5d/10d drawdown tail-risk on ETF flows conditioned on CME leveraged-fund short OI changes.",
        },
        {
            "category": "3. Derivatives Stress",
            "metric": "Coin-Denominated Perp OI Growth vs Price Divergence + Retail L/S Ratio",
            "data_source": "Binance / Bybit / OKX / Hyperliquid Public Futures APIs",
            "timeframe": "1H & 4H",
            "normal_range": "7d BTC OI Δ within ±5%; Binance Account Long % 52%–66%; 8h Funding 0.005%–0.012%",
            "elevated_condition": "BTC OI +8% to +15% while Price falls >5%, with positive funding & Account Long % >74% [Experimental]",
            "extreme_condition": "BTC OI >+18% into falling tape, Account Long % >80% while Top-Trader Long % falls, Perp-Spot spread <-25 bps",
            "limitations_and_false_alarms": "Binance's 0.01% clamped funding plateau masks moderate premium shifts (-0.04% to +0.06%); USD OI hides coin OI growth.",
            "validation_method": "Historical quantile backtest of 4h/24h liquidation cascades conditioned on (ΔPrice < 0, ΔCoin_OI > 0, Funding > 0).",
        },
        {
            "category": "4. Options Gamma (GEX)",
            "metric": "Aggregate Dealer Net GEX ($M / 1% move), Put-Wall Proximity & 25Δ Skew",
            "data_source": "Deribit Public Option Chain, Greeks.Live, Amberdata/Kaiko",
            "timeframe": "1H (Intraday) & Pre-08:00 UTC Expiry",
            "normal_range": "Net GEX > -$10M/1%; DVOL 38–55; 30d 25Δ Put-Call Skew -5% to +8%",
            "elevated_condition": "Net GEX -$15M to -$35M/1%; Spot <3% above major Put Wall; 25Δ Put Skew +12% to +20%",
            "extreme_condition": "Net GEX < -$40M/1% [Experimental], zero nearby Gamma Flip, DVOL >85 (p99), 1M 25Δ Put Skew >25%",
            "limitations_and_false_alarms": "GEX assumes dealers are long calls/short puts; OTC collars or fund put-overwriting can invert true dealer gamma.",
            "validation_method": "Compare 15m/1h realized volatility expansion when spot crosses top-5 OI put strikes in negative vs positive GEX regimes.",
        },
        {
            "category": "5. Liquidity & Depth",
            "metric": "Volume-to-1%-Depth Ratio & Weekend/Transition Order-Book Thinning",
            "data_source": "Kaiko, CoinGlass Merged Order Book, Exchange L2 Snapshots",
            "timeframe": "5M & 1H",
            "normal_range": "Binance ±1% BTC Perp Depth >$55M (Aggregated Spot ±1% >$35M); Bid/Ask balance 45%–55%",
            "elevated_condition": "±1% Depth drops 30%–45% below 30d median; $100k market-order slippage doubles (>3 bps)",
            "extreme_condition": "±1% Depth drops >50% during US-Friday-close-to-Asian transition (21:00–02:00 UTC) with Volume/Depth >800x",
            "limitations_and_false_alarms": "Displayed L2 depth excludes hidden iceberg orders, internalizer inventory, and fleeting HFT quotes.",
            "validation_method": "Measure Kyle's lambda (price impact per $10M net taker flow) across time-of-week and DVOL buckets.",
        },
        {
            "category": "6. Macro & Cross-Asset",
            "metric": "UST 10Y Real Yield + Nasdaq-100 / AI-Equity Beta Asymmetry",
            "data_source": "FRED (DFII10, DGS10, DGS2), CME FedWatch, Nasdaq / Gold Futures",
            "timeframe": "Daily & Macro-Release 1H Windows",
            "normal_range": "10Y Nominal <4.50% (Real <2.20%); VIX <18; 30d BTC-NDX downside beta <1.5",
            "elevated_condition": "10Y Nominal >4.90% (Real >2.75%), DXY >104.5, Fed hike probability >75%, VIX >20",
            "extreme_condition": "10Y >5.00% WITH negative NFP growth shock + AI equity drawdown (>2% NDX drop) while BTC fails to rally with Gold",
            "limitations_and_false_alarms": "BTC correlation with yields and equities is non-stationary and flips rapidly during crypto-native idiosyncratic shocks.",
            "validation_method": "Rolling 30d conditional copula / downside-beta estimation separating TradFi-open hours from weekend crypto sessions.",
        },
    ]
    return pd.DataFrame(indicators)
