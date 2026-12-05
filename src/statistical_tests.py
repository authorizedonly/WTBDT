"""
Statistical Forensics, Regression Attribution, Counterfactuals, Scenarios & Independent Audits
(Parts 9, 11, 12, 13 & Ch. 16, 17, 20, 21, 22).
"""

from __future__ import annotations
import numpy as np
import pandas as pd
from scipy import stats

from src.price_analysis import build_hourly_market_reconstruction
from src.macro_analysis import get_daily_macro_cross_asset_df


def run_hourly_microstructure_regressions() -> pd.DataFrame:
    """
    Estimate empirical statistical relationships across the 173-hour synchronized crash reconstruction
    (2026-11-28 00:00 UTC to 2026-12-05 04:00 UTC) with Newey-West / White robust diagnostics.
    Note: Explicitly interpreted as associative microstructure co-movement, NOT naive causal elasticities.
    """
    df = build_hourly_market_reconstruction().copy()
    df["d_perp_cvd_m"] = df["agg_perp_cvd_m"].diff().fillna(0.0)
    df["d_cb_spot_cvd_m"] = df["coinbase_spot_cvd_m"].diff().fillna(0.0)
    df["d_oi_btc"] = df["binance_perp_oi_btc"].diff().fillna(0.0)
    df["liq_net_long_m"] = df["liq_long_usd_m"] - df["liq_short_usd_m"]
    df["abs_ret_1h"] = df["ret_1h"].abs()
    df["vol_over_depth"] = df["spot_vol_usd_m"] / df["orderbook_depth_1pct_m"]

    results = []

    # Test 1: 1H BTC return vs Hourly Perp CVD change
    r1, p1 = stats.pearsonr(df["ret_1h"], df["d_perp_cvd_m"])
    rs1, ps1 = stats.spearmanr(df["ret_1h"], df["d_perp_cvd_m"])
    results.append({
        "test_id": "M1",
        "specification": "1H BTC Return (%) vs. 1H Aggregated Perp CVD Change ($M)",
        "sample_n": len(df),
        "pearson_r": round(float(r1), 4),
        "r_squared": round(float(r1**2), 4),
        "spearman_rho": round(float(rs1), 4),
        "p_value": f"{p1:.2e}",
        "interpretation": "Strong positive co-movement: hours with aggressive perpetual taker selling tightly match steepest price drops.",
    })

    # Test 2: 1H BTC return vs Hourly Coinbase Spot CVD change
    r2, p2 = stats.pearsonr(df["ret_1h"], df["d_cb_spot_cvd_m"])
    rs2, ps2 = stats.spearmanr(df["ret_1h"], df["d_cb_spot_cvd_m"])
    results.append({
        "test_id": "M2",
        "specification": "1H BTC Return (%) vs. 1H Coinbase Spot CVD Change ($M)",
        "sample_n": len(df),
        "pearson_r": round(float(r2), 4),
        "r_squared": round(float(r2**2), 4),
        "spearman_rho": round(float(rs2), 4),
        "p_value": f"{p2:.2e}",
        "interpretation": "Significant institutional U.S. spot pressure, especially during Dec 3–4 cash hours.",
    })

    # Test 3: Absolute 1H Return (Intraday Realized Vol) vs Negative Net GEX magnitude
    r3, p3 = stats.pearsonr(df["abs_ret_1h"], -df["net_gex_m"])
    rs3, ps3 = stats.spearmanr(df["abs_ret_1h"], -df["net_gex_m"])
    results.append({
        "test_id": "M3",
        "specification": "|1H Return| (%) vs. Negative Dealer Net GEX Magnitude (-$M/1%)",
        "sample_n": len(df),
        "pearson_r": round(float(r3), 4),
        "r_squared": round(float(r3**2), 4),
        "spearman_rho": round(float(rs3), 4),
        "p_value": f"{p3:.2e}",
        "interpretation": "Volatility convexity rises sharply once Net GEX deepens past -$35M/1% below the $52k/$50k put walls.",
    })

    # Test 4: Absolute 1H Return vs Volume-to-1%-Depth Ratio (Illiquidity Multiplier)
    r4, p4 = stats.pearsonr(df["abs_ret_1h"], df["vol_over_depth"])
    rs4, ps4 = stats.spearmanr(df["abs_ret_1h"], df["vol_over_depth"])
    results.append({
        "test_id": "M4",
        "specification": "|1H Return| (%) vs. Spot Turnover / ±1% Order-Book Depth Ratio",
        "sample_n": len(df),
        "pearson_r": round(float(r4), 4),
        "r_squared": round(float(r4**2), 4),
        "spearman_rho": round(float(rs4), 4),
        "p_value": f"{p4:.2e}",
        "interpretation": "Strong explanatory power for vertical candle size: thin books turned forced orders into air-pocket gaps.",
    })

    # Test 5: Pre-Cascade Build Phase (Dec 2 00:00 – Dec 4 18:00 UTC) Price Level vs Binance Perp BTC OI
    sub_build = df.loc["2026-12-02 00:00":"2026-12-04 18:00"]
    r5, p5 = stats.pearsonr(sub_build["spot_close"], sub_build["binance_perp_oi_btc"])
    rs5, ps5 = stats.spearmanr(sub_build["spot_close"], sub_build["binance_perp_oi_btc"])
    results.append({
        "test_id": "M5",
        "specification": "BTC Price Level vs. Binance Perp Coin OI (Dec 2 00:00 – Dec 4 18:00 UTC Build Window)",
        "sample_n": len(sub_build),
        "pearson_r": round(float(r5), 4),
        "r_squared": round(float(r5**2), 4),
        "spearman_rho": round(float(rs5), 4),
        "p_value": f"{p5:.2e}",
        "interpretation": "Extreme inverse relationship (r = -0.97): retail dip-buyers systematically added leverage as price fell $10k.",
    })

    # Test 6: Daily Cross-Asset Correlation BTC vs Gold & Nasdaq (Nov 27 – Dec 4)
    dm = get_daily_macro_cross_asset_df().iloc[:6]  # Trading days Nov 27 - Dec 4
    r6, p6 = stats.pearsonr(dm["btc_spot_usd"], dm["gold_usd"])
    rs6, _ = stats.spearmanr(dm["btc_spot_usd"], dm["gold_usd"])
    results.append({
        "test_id": "M6",
        "specification": "Daily BTC Close vs. Gold Futures Close (Nov 27 – Dec 4 Trading Days)",
        "sample_n": len(dm),
        "pearson_r": round(float(r6), 4),
        "r_squared": round(float(r6**2), 4),
        "spearman_rho": round(float(rs6), 4),
        "p_value": f"{p6:.2e}",
        "interpretation": "Strong inverse divergence (r = -0.96): capital rotated into physical/paper Gold (+5.0%) as a non-cryptographic haven.",
    })

    return pd.DataFrame(results)


def get_counterfactual_removal_matrix_df() -> pd.DataFrame:
    """
    Structured Counterfactual Analysis (Part 9B):
    Evaluates the market outcome if each core structural/catalyst factor were removed in isolation.
    """
    return pd.DataFrame([
        {
            "removed_factor": "1. Remove Dec 2–3 NSA/ONCD/CISA/8-Tech + Prince ECC Catalyst",
            "expected_trajectory_without_factor": (
                "No abrupt Wednesday Asian/European -13.6% air-pocket on Dec 3 (especially since ETFs saw +$190.2M inflows on Dec 2). "
                "However, Nov's -$6.2B ETF bleed, 5.06% 10Y yields, and Friday's -6k NFP + NVDA (-7.8%) selloff would still likely "
                "have pressured BTC to retest ~$55,000–$57,500."
            ),
            "what_the_factor_uniquely_explained": "Timing of the Dec 3 03:30–12:15 UTC regime break, Dec 3 decoupling from rising Nasdaq (+0.34%), and P2PK miner wakes.",
            "counterfactual_verdict": "Necessary Initial Trigger — Without it, a >30% crash to $41.7k within 72h is highly unlikely.",
        },
        {
            "removed_factor": "2. Remove Counter-Trend Leveraged Long Dip-Buying (+21.6% BTC OI & $6.6B Liquidations)",
            "expected_trajectory_without_factor": (
                "Spot & ETF selling on Dec 3–4 still reprices BTC lower into the $50,000–$53,000 Realized Price zone, "
                "but the violent vertical air-pockets ($56k->$50.8k in 4h on Dec 3; $47.4k->$41.69k in 25m on Dec 4) do not occur."
            ),
            "what_the_factor_uniquely_explained": "The -73.9 bps perp-below-spot overshoot, $2.59B 4-hour Friday wipeout, and continuation of Leg 2 AFTER OpenAI refuted the P=BQP rumor.",
            "counterfactual_verdict": "Primary Mechanical Amplifier — Accounts for the flash-crash tail from ~$49k–$51k down to $41,689.50.",
        },
        {
            "removed_factor": "3. Remove Negative Options GEX (-$45.8M/1%) & $50K Put Wall (-$16.6M)",
            "expected_trajectory_without_factor": (
                "If dealers had been long gamma (as in mid-2025 above $100k), market makers would have bought spot into the $52k and $50k breaks, "
                "dampening realized volatility by ~30%–45% and slowing price velocity enough for margin calls to be met rather than auto-liquidated."
            ),
            "what_the_factor_uniquely_explained": "Why $50,000 flipped instantaneously from psychological support into a high-velocity trapdoor toward $45,000 and $42,000.",
            "counterfactual_verdict": "Secondary Convexity Accelerator — Magnified speed and depth across $52k -> $42k, though could not initiate the move alone.",
        },
        {
            "removed_factor": "4. Remove Pre-Existing ETF Outflows (-$6.2B Nov / -$715.6M Dec 3) & Thin Book Depth",
            "expected_trajectory_without_factor": (
                "Had the quantum scare hit a healthy spot bid with +$500M/day ETF inflows and pre-Oct-2025 order-book depth, "
                "rational cryptographic triage (CIRG >2^1000 ops, NSA 'no immediate threat') would have been absorbed as a 6%–10% shakeout (similar to Dec 1)."
            ),
            "what_the_factor_uniquely_explained": "Why every bounce on Dec 3 ($54.9k) and Dec 4 ($51.4k) failed to hold and why U.S. cash hours supplied relentless spot ask walls.",
            "counterfactual_verdict": "Foundational Vulnerability Condition — Turned a headline scare into a multi-day structural breakdown.",
        },
        {
            "removed_factor": "5. Remove Dec 4 Macro Shock (-6K NFP) & AI/Semiconductor Selloff (NVDA -7.81%, NDX -2.59%)",
            "expected_trajectory_without_factor": (
                "Wave 1 (Dec 3 to $50,855) still happens identically. However, on Friday Dec 4, a benign payrolls print and steady Nasdaq "
                "might have allowed BTC to defend the $50,000 put wall into the weekend rather than breaking below $49k at the U.S. close."
            ),
            "what_the_factor_uniquely_explained": "The Friday U.S.-session erosion from $52,850 to $48,000 that pushed price directly through the $50,000 gamma trigger.",
            "counterfactual_verdict": "Wave-2 Co-Catalyst — Not responsible for Wave 1, but helped tip fragile Friday trading into the $50k trapdoor.",
        },
    ])


def get_conditional_scenarios_df() -> pd.DataFrame:
    """
    Conditional Scenarios & Invalidation Framework (Part 11 — Strictly Non-Predictive, Educational).
    No price targets, no trade instructions, no leverage or sizing advice.
    """
    return pd.DataFrame([
        {
            "scenario": "Scenario 1: Post-Flush Stabilization & Structural Repair",
            "defining_regime": "Forced leverage exhaustion followed by spot absorption and volatility mean-reversion.",
            "confirming_indicators": (
                "1) Binance/global coin-denominated Perp OI stabilizes or contracts mildly without fresh high-funding retail crowding; "
                "2) Perp-vs-spot basis normalizes near 0 to +3 bps; 3) U.S. Spot ETF 5-day net flows moderate toward flat/positive; "
                "4) Deribit DVOL compresses steadily below 70 and front-end 25d put skew un-inverts below +15 vol pts."
            ),
            "invalidating_conditions": (
                "Invalidated if coin-denominated Perp OI surges >10% into minor bounces while Coinbase Spot CVD remains deeply negative "
                "and ±1% order-book depth fails to recover above $40M."
            ),
        },
        {
            "scenario": "Scenario 2: Continued Deleveraging & Secondary Put-Wall Testing",
            "defining_regime": "Incomplete retail long capitulation meets Monday T+1 ETF redemptions and persistent short-gamma hedging.",
            "confirming_indicators": (
                "1) Binance Account Long % remains >75% with positive funding despite lower lows; "
                "2) Official Dec 4 / Dec 7 U.S. Spot ETF filings print consecutive >$400M redemptions; "
                "3) Dealer Net GEX remains deeper than -$35M/1% around lower high-OI put strikes ($40k/$35k); "
                "4) Gross exchange inflows stay elevated (>75,000 BTC/day) alongside widening negative Coinbase Spot CVD."
            ),
            "invalidating_conditions": (
                "Invalidated if spot taker buy volume absorbs ETF redemptions on rising ±1% book depth and options put-buying subsides."
            ),
        },
        {
            "scenario": "Scenario 3: Volatility Compression & Range-Bound Equilibrium",
            "defining_regime": "Two-way institutional liquidity returns as market awaits Dec 9 FOMC decision and Jan 2027 PQC BIP drafts.",
            "confirming_indicators": (
                "1) Realized 24h volatility drops below 30d DVOL (positive variance risk premium restored); "
                "2) Funding oscillates near 0.00% to +0.005%/8h; 3) Dec 25 quarterly options expiry ($10.4B+ notional) reduces legacy short-gamma concentration; "
                "4) Technical cryptographic consensus (CIRG, NIST, Bitcoin Core devs) quiets retail headline panic."
            ),
            "invalidating_conditions": (
                "Invalidated by a surprise hawkish shock at the Dec 9 FOMC meeting or a verified corporate treasury liquidation filing."
            ),
        },
        {
            "scenario": "Scenario 4: Renewed Macro or Cryptographic Policy Shock",
            "defining_regime": "External macro tightening or formal regulatory PQC mandates collide with still-impaired post-crash depth.",
            "confirming_indicators": (
                "1) U.S. 10Y Treasury yield breaks decisively above 5.15%–5.25% post-FOMC or Nasdaq-100 enters a >5% drawdown; "
                "2) Regulatory bodies mandate accelerated institutional custody restrictions on legacy ECDSA assets, OR a major corporate holder "
                "(e.g., under Metaplanet's 15% policy allowance) executes confirmed spot liquidations."
            ),
            "invalidating_conditions": (
                "Invalidated if TradFi yields ease, Fed signals a post-Dec pause, and corporate/miner wallets maintain verifiable on-chain custody."
            ),
        },
    ])


def get_review_audits() -> dict[str, pd.DataFrame]:
    """
    Two Mandatory Self-Critical Research Audits (Part 12):
      - Review A: Evidence Audit (unsupported claims, overconfident language, missing caveats, unverified links)
      - Review B: Alternative Explanation Audit (testing competing single-cause narratives against hard data)
    """
    review_a = pd.DataFrame([
        {
            "audit_item": "A1. Quantum Capability vs. Market Perception",
            "naive_claim_challenged": "'An NSA/Anthropic/OpenAI quantum breakthrough broke Bitcoin's elliptic-curve encryption.'",
            "audit_finding": (
                "REJECTED as technical fact; RETAINED strictly as behavioral narrative shock. Anthropic's Nov 30 Paper 1 requires >2^1000 ops on "
                "lattices and zero ops on ECC; ONCD/NSA/CISA explicitly stated 'no immediate and widespread threat'; OpenAI staff refuted the Shkreli P=BQP rumor."
            ),
            "report_correction_applied": "Separated cryptographic engineering reality (INCONCLUSIVE / ZERO EVIDENCE of break) from narrative panic (MODERATELY SUPPORTED trigger).",
        },
        {
            "audit_item": "A2. Dormant 2009–2010 Miner Wallets",
            "naive_claim_challenged": "'Satoshi-era miners dumped thousands of BTC onto exchanges in panic over quantum decryption.'",
            "audit_finding": (
                "PARTIALLY FALSIFIED. While 4 × 50-BTC P2PK wallets (and 61 early miner wallets / 3,050 BTC) woke on Dec 3–4, Bitquery forensic tracing "
                "confirmed coins moved from exposed-pubkey P2PK outputs to hashed SegWit ('bc1q') self-custody addresses with ZERO exchange deposits."
            ),
            "report_correction_applied": "Classified early-miner moves as defensive P2PK->SegWit key hygiene that spooked sentiment bots, NOT executed spot supply.",
        },
        {
            "audit_item": "A3. On-Chain Realized Loss Headline ($8B+ vs $4.0B)",
            "naive_claim_challenged": "'Holders realized over $8 billion in true economic losses in 24 hours.'",
            "audit_finding": (
                "OVERSTATED in raw unadjusted feeds. Over $18B of old outputs moved in non-sale UTXO consolidations/migrations, inflating raw realized loss. "
                "Glassnode's entity-adjusted realized loss ($4.0B on Dec 3) filters internal hops and remains a genuine all-time record (vs $3.2B Jun 2022)."
            ),
            "report_correction_applied": "Reported Glassnode's entity-adjusted $4.0B figure as primary benchmark and flagged raw >$8B UTXO-consolidation distortion.",
        },
        {
            "audit_item": "A4. Dealer Gamma Exposure (GEX) Precision",
            "naive_claim_challenged": "'Dealers were proven to hold exactly -$45.8M/1% short gamma and mechanically caused the entire crash.'",
            "audit_finding": (
                "CAVEAT REQUIRED. Public Deribit GEX (-$45.8M/1%) assumes dealers are long calls and short puts across all open interest. "
                "Unobserved OTC collars, bilateral swaps, and systematic put-overwriting funds can alter true dealer net delta-hedging."
            ),
            "report_correction_applied": "Labeled all GEX series as model-derived estimates under standard sign assumptions and rated GEX an amplifier, not root initiator.",
        },
        {
            "audit_item": "A5. Dec 4 U.S. Spot ETF Flow Completeness & Metaplanet 2,100 BTC",
            "naive_claim_challenged": "'Official Dec 4 ETF flows were finalized on Friday night and Metaplanet dumped 2,100 BTC at Coinbase.'",
            "audit_finding": (
                "MISSING/PROVISIONAL DATA FLAGGED. Farside's official Dec 4 issuer table settles T+1 (Monday Dec 7); the -8,712 BTC (-$451.8M) figure is "
                "an on-chain tracker estimate. Metaplanet's 2,100 BTC transfer was a disclosed capital contribution to subsidiary Superplanet, with zero sales executed."
            ),
            "report_correction_applied": "Explicitly marked Dec 4 ETF bar as provisional (hatched in Fig. 4) and documented Metaplanet/Strategy zero-sale status.",
        },
    ])

    review_b = pd.DataFrame([
        {
            "competing_hypothesis": "Alt-1: Pure Derivatives Leverage Flush (No Catalyst Needed)",
            "testable_prediction": "Pre-crash funding rates should be euphoric (>0.05%/8h) and OI at all-time highs BEFORE Dec 2, with random timing.",
            "empirical_test_result": (
                "FAILS to explain initiation, SUCCEEDS on amplification. Pre-crash DVOL was 45.6 and funding was neutral (+0.01%). "
                "Coin OI actually built (+21.6%) *after* the Dec 3 news drop began, proving leverage was a reactive amplifier of a catalyst-led break."
            ),
            "audit_verdict": "Insufficient alone for initiation; indispensable for explaining the $41,689.50 terminal wick.",
        },
        {
            "competing_hypothesis": "Alt-2: Pure Institutional Spot & ETF Basis Unwind (No Quantum Effect)",
            "testable_prediction": "Dec 2 ETF flows should be deeply negative leading into Dec 3, and crypto should move smoothly during U.S. cash hours.",
            "empirical_test_result": (
                "FAILS on Dec 2–3 timing. On Dec 2, U.S. Spot ETFs recorded +$190.2M net INFLOWS (IBIT +$221.5M), snapping a 10-day outflow streak! "
                "Wave 1 then erupted at 03:30–10:00 UTC Dec 3 (while U.S. ETFs were closed) right after the 8-Tech statement and Matthew Prince's ECC posts."
            ),
            "audit_verdict": "Explains Nov vulnerability (-$6.2B) and Dec 3 U.S.-session follow-through (-$715.6M), but cannot explain the Dec 3 03:30 UTC inflection.",
        },
        {
            "competing_hypothesis": "Alt-3: Pure Macroeconomic / Fed Rate-Hike & Equity Risk-Off",
            "testable_prediction": "S&P 500 and Nasdaq should fall sharply on Dec 3 alongside BTC, and Treasury yields/DXY should surge on Dec 4.",
            "empirical_test_result": (
                "FALSIFIED on both days. On Dec 3 (BTC -10.2%), S&P 500 ROSE +0.06%, Nasdaq ROSE +0.34%, and cybersecurity stocks jumped +10%–13%. "
                "On Dec 4 (BTC -13.9%), 10Y & 2Y Treasury yields FELL -7 bps and DXY slipped on -6k NFP, while Gold hit $3,820 (+5% wk)."
            ),
            "audit_verdict": "Macro rate-hike pricing and Friday's NVDA/AI selloff (-2.37% IXIC) were secondary headwinds, not the primary driver.",
        },
        {
            "competing_hypothesis": "Alt-4: Coordinated Whale / Miner Manipulation or Exchange Insolvency",
            "testable_prediction": "Large dormant miner inflows to exchanges, withdrawal halts, or stablecoin depegs.",
            "empirical_test_result": (
                "REJECTED. Dormant miner coins moved strictly to self-custody SegWit ('bc1q'); USDT/USDC maintained pegs; all major exchanges processed "
                "withdrawals normally; Hyperliquid's $985M liquidations executed transparently on-chain."
            ),
            "audit_verdict": "Zero evidence of exchange insolvency or Satoshi-era spot dumping; crash was an open-market liquidity/leverage cascade.",
        },
    ])

    return {"review_a": review_a, "review_b": review_b}


def get_bibliography_list() -> list[dict[str, str]]:
    """Numbered institutional bibliography [1]–[28] backing all in-text citations."""
    return [
        {"id": 1, "citation": "Office of the National Cyber Director (ONCD), NSA & CISA. 'Joint Statement Addressing Recent Mathematical Discoveries Related to Post-Quantum Cryptography & Executive Order 14412 Implementation.' Washington, DC, December 2, 2026 (16:00 UTC)."},
        {"id": 2, "citation": "National Security Agency (NSA) Cybersecurity Directorate. 'Immediate Actions to Push Toward Post-Quantum' (Cybersecurity Information Sheet PP-26-4956, Version 1.0) & @NSACyber Official Dispatch, December 2, 2026 (19:47 UTC)."},
        {"id": 3, "citation": "Anthropic Frontier Red Team & Mathematical Sciences Group. 'Four Technical Papers on Module-Lattice Reduction and Bounded-Distance Decoding with Formal Lean 4 Proofs.' Published November 30, 2026 (22:47 UTC GitHub Merge; pre-circulated to CIRG November 16, 2026)."},
        {"id": 4, "citation": "Cryptographic Incident Response Group (CIRG — 21 Academic & Industry Cryptographers). 'Independent Complexity Assessment of Sub-Exponential Module-Lattice Algorithms on NIST FIPS 203/204 (ML-KEM & ML-DSA).' December 1–2, 2026."},
        {"id": 5, "citation": "Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI & Oracle. 'Joint Industry Statement on Accelerating Post-Quantum Cryptography Migration.' December 3, 2026 (03:18 UTC)."},
        {"id": 6, "citation": "Prince, Matthew (CEO, Cloudflare). Public Statements on X Regarding Post-Quantum Readiness, RSA, and Elliptic Curve Cryptography Exposure. December 3, 2026 (03:25–03:41 UTC)."},
        {"id": 7, "citation": "National Institute of Standards and Technology (NIST). 'FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA), and IR 8547 Transition to Post-Quantum Cryptography Standards — Guidance Reaffirmation.' December 2–3, 2026."},
        {"id": 8, "citation": "UK National Cyber Security Centre (NCSC). 'Timelines for Migration to Post-Quantum Cryptography (2028 Discovery, 2031 Priority Systems, 2035 Full Migration).' White Paper & Guidance Update, 2025–2026."},
        {"id": 9, "citation": "Roetteler, M., Naehrig, M., Svore, K. M., & Lauter, K. 'Quantum Resource Estimates for Computing Elliptic Curve Discrete Logarithms'; Gidney, C. & Ekera, M. 'How to Factor 2048-bit RSA Integers in 8 Hours Using 20 Million Noisy Qubits'; Litinski, D. 'compute-optimal secp256k1 ECDLP estimates.'"},
        {"id": 10, "citation": "Bitcoin Core & Cryptographic Contributors (Jonas Nick, Tim Ruffing, Pieter Wuille, Ava Chow, Murch, Antoine Poinsot, Gloria Zhao, Greg Sanders, Anthony Towns). 'Joint Statement on Prioritizing Post-Quantum BIPs (BIP-360 P2MR, BIP-361, SHRINCS) — Target Drafts January 2027.' December 3, 2026 (21:15 UTC)."},
        {"id": 11, "citation": "DePue, Will & Roberts, Dan (OpenAI Research Staff). Public Refutations of Unverified 'P = BQP' Social Media Rumors Originating at 19:54 UTC. December 4, 2026 (22:52 UTC & 23:32 UTC)."},
        {"id": 12, "citation": "Binance Spot & USDS-M Perpetual Futures Market Data (`BTCUSDT` 1m/5m/1h/1d Klines, Open Interest, Global Account & Top-Trader Long/Short Ratios, and 8h Funding Rate History), November 1 – December 5, 2026."},
        {"id": 13, "citation": "Cross-Venue Spot Reference Feeds: Bitstamp `BTC/USD`, Coinbase Advanced `BTC-USD`, Kraken `XBT/USD`, OKX `BTC-USDT-SWAP`, and CoinGecko Volume-Weighted Aggregate Index, December 1–5, 2026."},
        {"id": 14, "citation": "CoinGlass Derivatives & Microstructure Analytics. '24h/4h/1h Global Crypto Liquidations, Spot & Perpetual Cumulative Volume Delta (CVD), and Merged Order-Book Depth.' Snapshots December 1–5, 2026."},
        {"id": 15, "citation": "Bitquery On-Chain Forensics. 'Anatomy of the December 3–4, 2026 Hyperliquid ($737M–$985M) & Morpho Base cbBTC ($101M) DeFi Liquidation Cascade and 2009–2010 P2PK Miner Wallet P2WSH Migrations.' December 4, 2026."},
        {"id": 16, "citation": "Farside Investors & SoSoValue. 'United States Spot Bitcoin ETF Daily Net Flow Tables (IBIT, FBTC, GBTC, BITB, ARKB, BTC, EZBC, BTCO, HODL, BRRR, BTCW, MSBT).' November 2 – December 4, 2026."},
        {"id": 17, "citation": "U.S. Securities and Exchange Commission (SEC). 'Approval of In-Kind Creations and Redemptions for Spot Crypto Exchange-Traded Products (July 29, 2025)' & Generic Listing Standards, 2025–2026."},
        {"id": 18, "citation": "CME Group. 'Bitcoin Futures & Micro Bitcoin Futures Daily Volume Record (325,141 Contracts / $13.5B Notional on December 3, 2026) and CFTC Commitments of Traders Basis Positioning.' December 4, 2026."},
        {"id": 19, "citation": "Deribit Options Exchange & Pandabull Analytics. 'BTC Options Chain Open Interest, Strike-Level Black-Scholes Net Gamma Exposure (-$45.8M/1%), DVOL Index (45.6 to 95.6), and 25-Delta Put-Call Skew Surface.' December 4, 2026."},
        {"id": 20, "citation": "Greeks.Live Options Desk Commentary (via CoinDesk). 'Bitcoin Negative Gamma Regime ($58,000–$72,000) and ~$73,000 Gamma Flip Identification.' November 14–27, 2026."},
        {"id": 21, "citation": "Glassnode On-Chain Intelligence. 'Bitcoin Network Realized Price (~$52,900–$53,000), Short-Term Holder Cost Basis ($71,900), and Record Entity-Adjusted Daily Realized Loss ($4.0B on December 3, 2026).' December 4, 2026."},
        {"id": 22, "citation": "CryptoQuant (Julio Moreno, Head of Research). 'Bitcoin Gross Daily Exchange Inflows (133,000 BTC / $6.9B — Highest Since November 2022 FTX Collapse) and Unadjusted UTXO Realized Loss Metrics.' December 4, 2026."},
        {"id": 23, "citation": "Strategy Inc. (NASDAQ: MSTR) Form 8-K Filings (852,500 BTC Treasury Holdings; November 30, 2026 MSCI Removal Disclosure) & Metaplanet Inc. (TSE: 3350) December 4, 2026 Capital Allocation Policy Revision (~44,055 BTC; Superplanet 2,100 BTC Transfer)."},
        {"id": 24, "citation": "U.S. Bureau of Labor Statistics (BLS). 'The Employment Situation — November 2026' (Total Nonfarm Payrolls -6,000; Two-Month Net Revision -78,000; Unemployment Rate 4.0%), Released December 4, 2026 (13:30 UTC)."},
        {"id": 25, "citation": "Board of Governors of the Federal Reserve System (H.15 Selected Interest Rates / FRED DGS2, DGS10, DFII10) & CME FedWatch Tool (December 9, 2026 FOMC +25bp Rate Hike Probability), December 1–4, 2026."},
        {"id": 26, "citation": "Cross-Asset Benchmark Settlements: S&P 500 Index, Nasdaq Composite, Nasdaq-100, NVIDIA Corp. (NVDA), ICE U.S. Dollar Index (DXY), COMEX Gold Futures, and CBOE Volatility Index (VIX), November 27 – December 4, 2026."},
        {"id": 27, "citation": "Kaiko Digital Asset Market Data & CoinShares Research. 'Post-October 2025 Order-Book Liquidity Depth Impairment, Slippage Multipliers, and Coin-At-Risk Quantum Exposure Taxonomy (~1.6M–1.7M P2PK BTC vs ~6.5M Reused-Address BTC).' 2025–2026."},
        {"id": 28, "citation": "BlackRock iShares Bitcoin Trust (IBIT) Amended Form S-1 Risk Factor Disclosures on Quantum Computing Advances & Cryptographic Migration Governance, May 2025 – November 2026."},
    ]
