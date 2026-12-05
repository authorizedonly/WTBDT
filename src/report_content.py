"""Report narrative and section assembly for the Bitcoin crash investigation."""

from __future__ import annotations

import pandas as pd

from src.event_timeline import get_event_timeline_df, get_causal_matrix_df
from src.price_analysis import get_verified_crash_metrics, get_cross_venue_low_comparison_df, build_late_friday_5m_cascade_df
from src.spot_flow_analysis import get_daily_etf_flows_df, get_dec03_fund_level_breakdown_df, get_spot_and_onchain_evidence_df
from src.derivatives_analysis import evaluate_multitimeframe_derivatives, get_price_oi_regime_taxonomy_df
from src.liquidation_analysis import get_liquidation_venue_and_asset_breakdown
from src.options_gex_analysis import get_strike_level_gex_profile_dec04, get_volatility_and_skew_term_structure_dec04, get_gex_regime_evolution_df
from src.macro_analysis import get_daily_macro_cross_asset_df, get_multi_window_cross_asset_returns_df, get_historical_crash_comparisons_df, get_future_stress_monitoring_framework_df
from src.statistical_tests import run_hourly_microstructure_regressions, get_counterfactual_removal_matrix_df, get_conditional_scenarios_df, get_review_audits, get_bibliography_list


def headline_findings() -> list[str]:
    return [
        "PRIMARY CONCLUSION — The decline was a compound market-structure cascade, not evidence that Bitcoin's cryptography was broken. A verified post-quantum policy sequence became a psychological catalyst when the Dec. 3 03:18 UTC industry statement and Cloudflare CEO Matthew Prince's 03:25–03:41 UTC RSA/ECC posts reached a market already weakened by November spot distribution.",
        "VERIFIED PRICE EXTENT — Binance BTCUSDT perpetual fell from the Dec. 1 11:30 UTC local peak of $61,500.00 to $41,689.50 at 23:05 UTC on Dec. 4: -32.21% in 83.58 hours. Binance spot troughed at $42,000.00 (-31.71%); the completed Dec. 4 UTC close was approximately $45,500.00.",
        "LEVERAGE WAS THE TERMINAL ENGINE — Native-BTC Binance perpetual OI rose 21.6% from 102,130 BTC at the Dec. 3 open to 124,239 BTC at 18:00 UTC Dec. 4 while retail account long share reached 81.48% and funding stayed positive. The 22:30–23:20 UTC window then erased 7,927 BTC (-6.5%) of OI.",
        "FORCED FLOW, NOT DIRECTIONAL OI ALONE — Wave 1 liquidated approximately $2.81B and Wave 2 $3.79B (86.1% longs). The second wave concentrated $2.59B in four hours and included a $52.40M Binance BTCUSDT forced long sale at $43,162.69 at 23:07 UTC.",
        "SPOT VULNERABILITY PREDATED THE HEADLINES — November's record -$6.20B ETF outflow and negative Coinbase/Binance spot CVD left a demand vacuum. The verified +$190.2M Dec. 2 ETF inflow argues against an already-running U.S. redemption panic as the immediate Wave-1 trigger.",
        "OPTIONS AMPLIFIED, BUT DID NOT INITIATE — Under standard dealer-sign assumptions, Deribit net GEX reached an estimated -$45.8M per 1% move on Dec. 4, with the $50,000 put wall at -$16.6M. Below that level, the $45,000 and $40,000 strikes carried another -$8.4M and -$7.1M.",
        "MACRO WAS REGIME-DEPENDENT — On Dec. 3 BTC fell -10.21% while the Nasdaq Composite rose +0.34% and the S&P 500 +0.06%. On Dec. 4 BTC followed the AI/semiconductor selloff (NVDA -7.81%, Nasdaq -2.37%) even as the 2-year and 10-year Treasury yields each fell seven basis points and gold rose to $3,820.10.",
        "ON-CHAIN CLAIMS REQUIRE FILTERING — Glassnode's entity-adjusted $4.0B Dec. 3 realized loss is the preferred capitulation benchmark; raw >$8B figures include internal UTXO migrations. Dormant 2009–2010 miner transfers went from exposed P2PK outputs to SegWit self-custody, not exchanges; Metaplanet's 2,100 BTC was a subsidiary contribution, not a sale.",
    ]


def full_sections() -> list[dict]:
    """Build the 25-section institutional report specification."""
    metrics = get_verified_crash_metrics()
    venues = get_cross_venue_low_comparison_df()
    timeline = get_event_timeline_df().copy()
    timeline["time_wib"] = timeline["time_utc"].map(
        lambda x: pd.Timestamp(x, tz="UTC").tz_convert("Asia/Jakarta").strftime("%Y-%m-%d %H:%M WIB")
    )
    causal = get_causal_matrix_df()
    etf = get_daily_etf_flows_df()
    funds = get_dec03_fund_level_breakdown_df()
    spot = get_spot_and_onchain_evidence_df()
    deriv = evaluate_multitimeframe_derivatives()
    oi_tax = get_price_oi_regime_taxonomy_df()
    liq = get_liquidation_venue_and_asset_breakdown()
    gex = get_strike_level_gex_profile_dec04()
    iv = get_volatility_and_skew_term_structure_dec04()
    gex_regime = get_gex_regime_evolution_df()
    macro = get_daily_macro_cross_asset_df()
    windows = get_multi_window_cross_asset_returns_df()
    hist = get_historical_crash_comparisons_df()
    monitor = get_future_stress_monitoring_framework_df()
    stats_df = run_hourly_microstructure_regressions()
    counter = get_counterfactual_removal_matrix_df()
    scenarios = get_conditional_scenarios_df()
    audits = get_review_audits()
    cascade = build_late_friday_5m_cascade_df()
    bibliography = get_bibliography_list()

    s: list[dict] = []

    def add(number, title, kicker, paragraphs, **kwargs):
        s.append({"number": number, "title": title, "kicker": kicker, "paragraphs": paragraphs, **kwargs})

    add(1, "Executive Finding & Research Mandate",
        "A catalyst-led break became a leverage-and-gamma cascade; no cryptographic break is established.",
        [
            "This investigation reconstructs Bitcoin's November–December 2026 decline, with primary emphasis on the Dec. 1–5 crash window. It asks three separate questions: what initiated the break, what transmitted it across venues and asset classes, and why the terminal low reached $41,689.50 rather than stopping near commonly cited support.",
            "Binance BTCUSDT perpetual is the primary reference market, with Binance spot and independent venues used as cross-checks. The chronology records UTC and Asia/Jakarta time (WIB, UTC+7), and separates event occurrence from later publication. Traditional-market observations end at the Dec. 4 cash close; crypto observations continue through the cutoff.",
            "This is educational market-structure research, not investment advice. Conditional scenarios are monitoring frameworks, not predictions, recommendations, price targets or instructions to trade.",
        ],
        bullets=headline_findings(),
        callout={"label": "BOTTOM LINE", "text": "Quantum/AI security headlines supplied the timing shock. November spot/ETF distribution supplied fragility. Counter-trend leverage supplied the fuel. Negative dealer gamma, thin books and forced liquidations supplied the acceleration. Dec. 4 macro/AI weakness helped open the second leg."})

    add(2, "Scope, Definitions & Verified Price Anchors",
        "A single headline number conceals material differences in venue, instrument and sampling convention.",
        [
            "The principal measure uses Binance BTCUSDT USDS-M perpetual. Its $41,689.50 trough was $310.50 (-73.9 bps) below the simultaneous Binance spot low of $42,000.00. Bitstamp printed $41,666.00 four minutes later, while CoinGecko's aggregate and Yahoo/CCC composite showed shallower lows of $42,614.99 and $42,715.00.",
            "The Dec. 1 local peak followed Anthropic's release and a short squeeze, but the market could not hold $60,000. The Dec. 1 open of $59,612.76 is also reported to avoid denominator cherry-picking: peak-to-perp-trough was -32.21%, Dec. 1 open to spot trough -29.55%, and Dec. 1 open to completed Dec. 4 close -23.67%.",
            "The latest candle is not treated as a completed session. At 03:15 UTC Dec. 5, BTC was approximately $43,671.35, followed by observations in the low $43,000s. Weekend crypto prices are not directly comparable with closed traditional-market sessions.",
        ],
        table={"title": "Table 2.1 — Cross-venue trough verification", "df": venues,
               "columns": ["venue_pair", "instrument_type", "wave1_low_dec03_usd", "wave2_low_dec04_usd", "low_timestamp_utc", "peak_to_low_pct"]},
        callout={"label": "DENOMINATOR DISCIPLINE", "text": f"Peak-to-perp-trough: {metrics['percentage_declines']['peak_to_perp_trough_pct']:.2f}%. Peak-to-spot-trough: {metrics['percentage_declines']['peak_to_spot_trough_pct']:.2f}%. Peak-to-active Dec. 5 observation: {metrics['percentage_declines']['dec01_peak_to_dec05_active_pct']:.2f}%. ATH-to-perp-trough: {metrics['percentage_declines']['ath_to_perp_trough_pct']:.2f}%."},
        chart="btc_price_timeline.png")

    add(3, "Evidence Hierarchy, Provenance & Reconstruction Method",
        "Observed prints, reported statistics, model estimates, interpolated paths and refuted rumors are not interchangeable.",
        [
            "The evidence hierarchy prioritizes official agency statements, NIST publications, regulatory/corporate filings and direct exchange tapes; then named market-data providers and on-chain forensics; then model-derived quantities such as dealer gamma and interpolated series; and finally social-media claims. Rumors remain in the chronology only when they altered positioning or explain subsequent price action.",
            "The 173-hour dataset uses verified checkpoints for price, perpetual spread, native-BTC OI, funding and DVOL. Intermediate values are time-interpolated and flagged with is_verified_checkpoint = False. Volume, taker delta, liquidation and GEX series are calibrated to observed totals and anchor points. They support transparent regime visualization and association diagnostics, not the claim that every interpolated point is a raw observation.",
            "The 5-minute Dec. 4 sequence is anchored to exchange candles and verified 22:30, 23:05 and 23:20 UTC checkpoints. The hourly file keeps the 23:00 UTC close at $45,500 while storing $42,000 spot and $41,689.50 perpetual as separate low fields; the low is never substituted for the close. Statistical p-values are interpreted cautiously: serial correlation and reconstruction smoothness can overstate significance. Timing, sign, cross-provider corroboration and economic mechanism therefore take precedence over correlation.",
        ],
        bullets=[
            "VERIFIED_OBSERVED: direct agency, exchange, regulatory or official prints.",
            "PARTIALLY_VERIFIED: credible named reporting with provider variance or provisional settlement status.",
            "MODEL_DERIVED: Black-Scholes dealer GEX, interpolated paths, CVD/liquidation calibrations and derived ratios.",
            "UNVERIFIED_RUMOR: the Nov. 29 RSA-2048 claim and Dec. 4 19:54 UTC P=BQP claim; neither is evidence of a technical break.",
            "CUTOFF: Dec. 5 04:00 UTC / 11:00 WIB. Dec. 4 ETF figures remain provisional pending complete T+1 issuer publication.",
        ])

    add(4, "Chronological Event Reconstruction",
        "The official advisory's muted first session and the violent following-session break are different observations.",
        [
            "The sequence begins before December: the October 2025 liquidity shock, June Executive Order 14412, November's failed recovery above $81,000, the Nov. 14 negative-gamma regime and the Nov. 21 $55,130 low formed the pre-existing state.",
            "The key timing test is Dec. 2 versus Dec. 3. ONCD/NSA/CISA material became public on Dec. 2, yet BTC closed that UTC day at $58,865.80 after a modest decline and U.S. spot ETFs attracted +$190.2M. The decisive break followed the Dec. 3 technology-industry statement and Matthew Prince's explicit RSA/ECC amplification during thinner liquidity.",
            "Event and publication times diverge repeatedly: Anthropic privately briefed experts on Nov. 16 but published on Nov. 30/Dec. 1; official ETF flows settle T+1; some on-chain articles appeared after the moves they describe. Market knowledge is not backdated.",
        ],
        table={"title": "Table 4.1 — Event chronology (UTC source event; WIB conversion)", "df": timeline,
               "columns": ["event_id", "time_utc", "time_wib", "event", "phase", "evidence_quality"]})

    add(5, "Pre-Crash Structural Vulnerabilities",
        "The December shock landed on a market that had already lost sponsorship, depth and volatility support.",
        [
            "Bitcoin's cycle high of $126,200 on Oct. 6, 2025 and the October 2025 $19B liquidation episode reduced risk appetite and market-maker capacity. By late 2026, displayed depth remained below pre-shock levels, allowing the same dollar flow to produce larger gaps.",
            "The November decline began from $77,582.02 on Oct. 31 and included an $81,196.01 Nov. 4 high before ending at $59,612.76, a -23.16% monthly change. Sticky inflation, Treasury yields above 5%, a firm dollar and compressed CME basis encouraged redemptions and reduced carry demand. Short-term holders entered December with average cost basis near $71,900.",
            "The Nov. 27 $6.8B options expiry rolled hedges into lower strikes; Greeks.Live had already identified a negative-GEX regime on Nov. 14. December therefore began with a weak spot bid, dealer short convexity and trapped recent buyers rather than neutral positioning.",
        ],
        bullets=[
            "Spot/ETF: record November outflow and a ten-session -$4.18B redemption sequence into Dec. 1.",
            "Microstructure: post-October-2025 depth impairment and low weekend/overnight liquidity.",
            "Derivatives: negative GEX since at least Nov. 14; put OI rolled toward $55k/$52k/$50k/$45k.",
            "On-chain: price below short-term-holder cost basis and 54.76% of supply in loss by late November.",
            "Macro: long-end yields above 5%, firm DXY and a Dec. 9 Fed decision still ahead.",
        ],
        chart="multifactor_stress_dashboard.png")

    add(6, "Causal Architecture & Attribution Matrix",
        "Causes operate at different layers: catalyst, vulnerability, transmission, amplification and confirmation.",
        [
            "A useful causal account must explain both the initial break and terminal overshoot. The official quantum/AI sequence has high explanatory value for Dec. 3 timing but negligible support as an immediate technical compromise. Leverage and short gamma explain why a $58,000 break became a $42,000 cascade, but cannot explain the first move without a catalyst.",
            "ETF redemptions and spot selling explain the weakened starting state and U.S.-session reinforcement. Macroeconomic and AI/semiconductor weakness mattered most on Dec. 4. Dormant-miner and corporate-treasury narratives were largely misclassified as executed supply. The matrix assigns roles rather than forcing a single winner.",
        ],
        table={"title": "Table 6.1 — Causal Attribution Matrix", "df": causal,
               "columns": ["candidate_cause", "classification", "timing", "assessment"]},
        subsections=[
            {"title": f"6.{i+1} {r.candidate_cause}",
             "paragraphs": [f"Supporting evidence: {r.supporting_evidence}", f"Contradicting evidence / limitation: {r.contradicting_evidence}"]}
            for i, r in causal.iterrows()
        ])

    add(7, "Wave 1: Policy Sequence, Rumor Transmission & the Dec. 3 Break",
        "The important observation is the delayed reaction after official publication, not an instantaneous government-headline crash.",
        [
            "The ONCD/NSA/CISA joint statement said there was no immediate and widespread threat, while the separate NSA advisory pressed National Security Systems to accelerate post-quantum migration. The next day's eight-company statement broadened migration urgency. Matthew Prince's verified posts then explicitly named RSA and elliptic-curve cryptography. Bitcoin's ECDSA/Schnorr signature exposure made that wording salient even though the cited lattice work did not break secp256k1.",
            "Price broke the $57,336 shelf after 05:00 UTC and reached the $50,855 Binance spot low at 12:15 UTC. CoinGlass recorded a $944M hourly crypto liquidation peak; Hyperliquid's $737M Dec. 3 total was approximately fourteen times its normal daily pace. Dormant miner alerts intensified the narrative, but the transfers were defensive key rotations rather than exchange deposits.",
            "The U.S. session supplied fundamental confirmation through -$715.6M ETF redemptions and negative spot CVD. Yet equities rose, cybersecurity names rallied and gold advanced. Wave 1 was crypto-specific, not a universal macro liquidation.",
        ],
        bullets=[
            "03:18 UTC / 10:18 WIB: eight-company joint PQC statement.",
            "03:25–03:41 UTC: Prince flags RSA/ECC; 05:18 UTC: high-profile social amplification.",
            "06:00–12:15 UTC: $56,700 → $50,855; liquidation pressure peaks around 09:00–10:00 UTC.",
            "14:30–21:00 UTC: U.S. ETF/spot follow-through; Dec. 3 close $52,854.80 (-10.21%).",
            "21:15 UTC: nine Bitcoin Core contributors prioritize PQC work, confirming an engineering response—not a demonstrated network break.",
        ],
        chart="price_vs_spot_volume.png")

    add(8, "Wave 2: Leverage Reloading, Macro/AI Contagion & Terminal Cascade",
        "The most dangerous positioning developed after Wave 1, as traders bought the decline with leverage while spot demand failed to recover.",
        [
            "Between the Dec. 3 open and 18:00 UTC Dec. 4, Binance perpetual OI expanded from 102,130 to 124,239 BTC (+21.6%). Funding remained positive and account-level long share reached 81.48%. This is consistent with retail limit buyers opening longs against better-informed seller/hedger flow, not proof that every new contract was a naked short.",
            "Metaplanet's policy revision and 2,100 BTC subsidiary transfer added headline supply anxiety without an executed sale. The December weekly expiry and $50,000 put wall became the central mechanical level. The U.S. -6,000 payroll print and AI/semiconductor selloff weakened risk appetite, while falling yields and a weaker dollar failed to support BTC.",
            "The terminal sequence was two-stage. At 22:45 UTC a five-minute candle carried spot from $47,423.31 to $44,800. At 23:05 UTC the second candle opened at $45,487.52, printed $42,000 and closed at $42,964.16; perpetuals reached $41,689.50. Price rebounded to $45,250 by 23:24 UTC, demonstrating forced-flow overshoot rather than a smooth fundamental repricing.",
        ],
        table={"title": "Table 8.1 — Verified 5-minute terminal cascade", "df": cascade,
               "columns": ["time_utc", "time_wib", "spot_open", "spot_low", "spot_close", "perp_low", "spot_quote_vol_m", "binance_perp_oi_btc", "retail_long_account_pct"]},
        callout={"label": "RUMOR DID NOT CAUSE THE WHOLE MOVE", "text": "The unverified 19:54 UTC P=BQP post was refuted at 22:52 UTC, before the 23:05 UTC terminal low. The market nevertheless made a lower low, demonstrating that positioning and forced flow had become self-reinforcing."})

    add(9, "Executed Spot Selling & U.S. Spot ETF Redemptions",
        "Redemptions, executed secondary-market sells, CME basis unwinds and AP inventory adjustments must be distinguished.",
        [
            "Spot selling was persistent and material. Coinbase spot CVD was deeply negative into the event, with additional net ask-wall pressure; Binance's multi-week CVD also showed distribution. On Dec. 4, gross exchange inflows reached 133,000 BTC ($6.9B), the largest since November 2022. Inflows are potential supply or margin collateral, however, not proof that every coin was sold.",
            "November's U.S. spot ETF outflow was approximately $6.20B, including a ten-session -$4.18B sequence. Dec. 3 produced -$715.6M on $10.85B turnover. The Dec. 2 +$190.2M inflow is the critical counterfactual: U.S. fund flows had just turned positive before the Wave-1 catalyst, so they cannot be the sole explanation for its timing.",
            "ETF outflows also embed non-directional mechanics. A compressed CME basis can force cash-and-carry unwinds in which redemptions coincide with futures short covering, while July 2025 in-kind rules permit AP settlement without a one-for-one immediate market sell. The strongest conclusion is demand withdrawal plus inventory pressure, not a mechanical flow identity.",
            "The Dec. 4 -$451.8M figure is retained as provisional on-chain tracking (-8,712 BTC), not a finalized Farside issuer print. It is visually hatched in the chart and should be replaced when the issuer table is fully available.",
        ],
        table={"title": "Table 9.1 — Daily U.S. spot Bitcoin ETF flows", "df": etf,
               "columns": ["date", "total_net_flow_m", "ibit_m", "fbtc_m", "gbtc_m", "cum_flow_since_nov02_m", "btc_close_usd", "verification_note"]},
        chart="etf_flow_timeline.png")

    add(10, "Dec. 3 Fund-Level Flows & Flow-to-Execution Mapping",
        "IBIT and FBTC supplied most of the verified Dec. 3 redemption; MSBT was the sole positive constituent in the tracked set.",
        [
            "BlackRock's IBIT accounted for -$420.4M and Fidelity's FBTC for -$203.6M of the Dec. 3 total, together representing 87.2% of the net -$715.6M. Grayscale's GBTC contributed -$59.4M, while MSBT's +$4.5M was the only inflow among the listed products.",
            "The fund table is a primary-market measure. Secondary-market ETF turnover can exceed creations/redemptions without changing shares outstanding, and AP hedging can net across venues and time zones. Fund flows therefore measure institutional risk appetite and structural bid; spot CVD and candle prints measure executed secondary-market pressure.",
        ],
        table={"title": "Table 10.1 — Dec. 3 fund-by-fund breakdown", "df": funds},
        subsections=[
            {"title": "10.1 What can be concluded", "bullets": [
                "Confirmed: aggregate primary-share redemptions and extremely heavy secondary ETF turnover.",
                "Confirmed: simultaneous negative U.S. spot CVD and failure of intraday BTC bounces.",
                "Not established: a one-to-one mapping from every redeemed share to a same-minute Binance market sell.",
            ]},
            {"title": "10.2 Basis and in-kind qualification", "paragraphs": [
                "A compressed futures basis makes some ETF outflows balance-sheet neutral in directional exposure. In-kind settlement can transfer inventory to an AP rather than immediately hitting a public spot bid. This reduces mechanical elasticity estimates but does not erase the information in a record outflow regime."
            ]},
        ],
        chart="spot_flow_analysis.png")

    add(11, "On-Chain Capitulation, Dormant Miners & Corporate Treasuries",
        "The largest on-chain numbers were not all sales—and the most viral wallet story was not an exchange dump.",
        [
            "Glassnode's entity-adjusted realized loss of $4.0B on Dec. 3 exceeded the June 2022 record of approximately $3.2B. This is strong evidence of capitulation among recent buyers. Raw >$8B calculations mixed economic disposals with internal UTXO migrations and should not be presented as a clean loss figure.",
            "Four 50-BTC 2009/2010 P2PK wallets moved 200 BTC, and broader early-miner activations totaled 3,050 BTC across 61 wallets over 26 hours. Bitquery's tracing found movements from exposed-public-key P2PK outputs to hashed SegWit ('bc1q') self-custody, with zero exchange deposits. The rational interpretation is key hygiene prompted by quantum headlines; the market effect was sentiment amplification through alert services.",
            "Strategy disclosed 852,500 BTC and remained a holder; Metaplanet's approximately 44,055 BTC remained treasury inventory. Metaplanet's 2,100 BTC transfer to Coinbase Prime was a disclosed contribution to its Superplanet subsidiary. Its later authorization to sell up to roughly 15% is an unexecuted policy option, not evidence of a completed sale.",
            "Coinbase Wrapped BTC (cbBTC) and other wrapped collateral did create genuine on-chain forced sales in lending markets, but these are separate from dormant miner transfers. Morpho on Base recorded approximately $101M of cbBTC-collateral liquidations across 3,187 wallets, largely small Coinbase Smart Wallet positions.",
        ],
        table={"title": "Table 11.1 — Flow classification and economic meaning", "df": spot,
               "columns": ["category", "metric", "observed_value", "is_confirmed_sale"]})

    add(12, "Open Interest, Funding & Positioning Regimes",
        "Falling price plus rising coin-denominated OI did not mean 'shorts only'; every contract has both sides.",
        [
            "The positioning regime is best described as counter-trend leveraged dip-buying meeting aggressive seller/hedger flow. Binance native-BTC OI increased 21.6% into the decline, funding remained positive, and account-level long share rose toward 82%. At the same time aggregate perpetual CVD was negative, showing that aggressive selling overwhelmed the resting long crowd's absorption.",
            "USD-denominated OI can create a valuation illusion: OI_usd = OI_BTC × price. When price falls faster than contracts expand, USD OI can decline while native leverage grows. This explains conflicting screenshots showing USD OI down while BTC OI was up.",
            "Funding was informative but imperfect. Binance's clamped funding mechanism compressed observations near the +0.01% baseline and then lower positive values, masking distributional changes visible in CVD, account positioning and basis. The terminal perp-minus-spot spread of -73.9 bps is stronger evidence of forced derivative-led overshoot than funding alone.",
        ],
        table={"title": "Table 12.1 — Multi-timeframe derivatives evaluation", "df": deriv,
               "columns": ["timeframe", "window_utc", "price_change_pct", "oi_pct_change", "funding_8h_pct", "total_liq_usd_m", "perp_spot_divergence"]},
        chart="open_interest_analysis.png")

    add(13, "Price/OI Taxonomy & Funding Diagnostics",
        "Direction, leverage, aggressiveness and forced closure require four separate measurements.",
        [
            "Open interest counts contracts, not buyers versus sellers in aggregate. A new long and new short are created together; net changes reflect which closing/opening combinations dominated. Funding measures the cost of holding imbalance, CVD measures aggressive execution, and liquidation feeds measure involuntary closure. The taxonomy prevents common false inferences.",
        ],
        table={"title": "Table 13.1 — Price/OI regime taxonomy", "df": oi_tax},
        subsections=[
            {"title": "13.1 Four-way diagnostic", "bullets": [
                "Coin-denominated OI: native contract leverage, unaffected mechanically by BTC price.",
                "Funding + perp/spot basis: crowded-side carrying cost and immediate derivative dislocation.",
                "Taker CVD: whether market orders were aggressive buys or sells.",
                "Account vs top-trader positioning + forced-order feeds: who was crowded and when closure became involuntary.",
            ]},
            {"title": "13.2 Interpretation limit", "paragraphs": [
                "The report does not claim that retail traders were the counterparty to every institutional short. The supported statement is narrower: account-level long crowding and positive funding expanded while aggressive selling and seller/hedger activity pressed prices through those longs' liquidation bands."
            ]},
        ],
        chart="funding_analysis.png")

    add(14, "Liquidation Forensics: CeFi, DeFi & Venue Concentration",
        "The second wave was larger, faster and more one-sided than Wave 1.",
        [
            "Wave 1 liquidated approximately $2.81B, with $2.19B from longs and 329,025 affected traders. Wave 2 liquidated $3.79B in 24 hours, including $3.264B of longs (86.1%), 519,793 traders and $2.18B of BTC positions. Approximately $2.59B—68.3% of the daily total—was concentrated in the final four-hour window.",
            "Binance accounted for an estimated $1.482B (39.1%) of Wave-2 liquidations and Hyperliquid $985.4M (26.0%). Bybit and OKX followed. Cross-venue totals aggregate provider-reported forced closures and should not be summed with the DeFi lending table, which describes a subset of collateral mechanisms rather than an independent total.",
            "The largest single Binance BTCUSDT long liquidation was $52.40M at $43,162.69, inside the 23:05–23:10 UTC interval. Forced market closure therefore continued after perpetuals had already dislocated below spot.",
        ],
        table={"title": "Table 14.1 — Liquidation episodes", "df": liq["by_wave"]},
        chart="liquidation_analysis.png")

    add(15, "Venue, Asset & Lending-Protocol Breakdown",
        "On-chain perpetual liquidation and on-chain loan liquidation are different transmission channels.",
        [
            "Hyperliquid demonstrates transparent on-chain perpetual forced closure; Morpho and Aave demonstrate collateral seizure in credit markets. Both channels convert declining collateral value into market supply, but their margin engines and counterparty structures differ.",
            "Ledn's partial-liquidation design reportedly reduced full-loan seizures, offering a useful contrast in risk-engine design. Coinbase Smart Wallet concentration on Base also shows that small retail credit positions were exposed to the same collateral gap as centralized perpetual traders.",
        ],
        table={"title": "Table 15.1 — Wave-2 venue distribution", "df": liq["by_venue_wave2"]},
        subsections=[
            {"title": "15.1 DeFi and CeFi collateral liquidations", "table": {"df": liq["defi_lending"]},
             "paragraphs": ["Provider-reported DeFi/CeFi totals overlap the broader liquidation narrative and are not additive to the $3.79B headline without double-counting adjustments."]},
            {"title": "15.2 Risk-engine observation", "paragraphs": [
                "Transparent forced-order feeds support liquidation's causal role, but venue timestamps and consolidated-provider windows vary. Venue shares are estimates reconciled to the $3.79B top-level total rather than exchange-audited market shares."
            ]},
        ])

    add(16, "Options Gamma Exposure & Dealer Hedging",
        "GEX is a model-derived convexity estimate; its value lies in identifying conditional hedging zones, not proving dealer intent.",
        [
            "For each strike, the report uses Net_GEX_strike = (OI_call × Gamma_call − OI_put × Gamma_put) × Spot² × 0.01 under the conventional assumption that dealers are long calls and short puts. Inputs are strike OI, implied volatility, time to expiry and a 4.20% risk-free rate. Unobserved OTC positions, overwriting funds and dynamic hedge rebalancing are material limitations.",
            "The 14 displayed strikes net to -$47.2M per 1% move; the separate full-chain reference is approximately -$45.8M after the remaining strikes are included. The $50,000 strike contributed -$16.6M. Once spot breached it, the next large negative pockets were $45,000 (-$8.4M) and $40,000 (-$7.1M), while positive call walls were far overhead at $60,000–$70,000.",
            "Short-gamma hedging is pro-cyclical: falling prices encourage dealers to sell delta into weakness. It cannot explain why price first reached the wall, and estimated flow is smaller than the liquidation complex. Its strongest role is explaining poor bounce quality and velocity between strikes.",
        ],
        table={"title": "Table 16.1 — Dec. 4 strike-level GEX profile", "df": gex,
               "columns": ["strike_usd", "call_oi_btc", "put_oi_btc", "call_gex_m", "put_gex_m", "net_gex_m", "strike_role"]},
        chart="gex_analysis.png")

    add(17, "Volatility, Skew & Gamma-Regime Evolution",
        "DVOL and put skew confirm a genuine tail-risk repricing rather than a quiet drift lower.",
        [
            "DVOL rose from 45.6 in the calm Dec. 1–2 window to 95.6 at the terminal flush, while one-month 25-delta put skew reached 29.3%. Both were the most extreme observations since November 2022. The front end was sharply inverted: one-day ATM IV reached 106.24%, versus 96.80% for two days and 71.40% for the 56-day point.",
            "This pattern is consistent with urgent short-dated downside protection layered onto an already short-gamma book. By Dec. 5, DVOL remained above 90 and the estimated net GEX profile remained negative; the market had not yet demonstrated a stable volatility or dealer-positioning reset.",
        ],
        table={"title": "Table 17.1 — Dec. 4 implied-volatility and skew term structure", "df": iv},
        chart="volatility_analysis.png")

    add(18, "Macroeconomic & Cross-Asset Transmission",
        "Macro changed from background tightening to a Wave-2 co-driver; it does not explain Wave 1's equity divergence.",
        [
            "November's rise in long-end yields and DXY tightened financial conditions and reduced the relative appeal of an unlevered BTC allocation. Yet timing rejects a simple 'higher yields caused the December crash' account. On Dec. 3 BTC fell while stocks rose; on Dec. 4 both the 2-year and 10-year yields fell seven basis points while BTC accelerated lower.",
            "The Dec. 4 -6,000 payroll print, -78,000 two-month revision and AI/semiconductor selloff created a cross-asset risk channel. Nvidia fell 7.81%, Nasdaq Composite 2.37%, Nasdaq-100 2.59% and S&P 500 1.47%. BTC traded with that distressed growth complex into the U.S. close rather than with gold or duration.",
            "Gold's rise to $3,820.10 (+5.01% for the week) is especially informative: capital sought a traditional haven while Bitcoin's quantum narrative was debated. DXY ended the week stronger overall despite a small Dec. 4 decline, and the Dec. 9 FOMC decision remained a forward risk rather than a settled outcome at the cutoff.",
        ],
        table={"title": "Table 18.1 — Daily cross-asset closes", "df": macro,
               "columns": ["date", "btc_spot_usd", "dxy", "ust_2y_pct", "ust_10y_pct", "sp500", "nasdaq_comp", "gold_usd", "nvda_daily_pct", "vix"]},
        chart="macro_comparison.png")

    add(19, "Synchronized Return Windows & Historical Crash Benchmarking",
        "The event's closest volatility analogue is FTX; its mechanism is different because there was no exchange insolvency.",
        [
            "Synchronized windows prevent denominator and timezone errors. The 48-hour core fell -22.71% on closing prices and -29.2% to the wick, compared with -2.03% for Nasdaq and +4.33% for gold. The weekly window fell -26.74% on the observed close/active basis and -32.2% peak-to-trough.",
            "Historical comparisons show that March 2020 was a universal dollar-liquidity seizure, May 2021 began with much more euphoric funding, and August 2024 was a synchronized yen/equity unwind. November 2022 is closest in DVOL, skew and exchange-inflow intensity; December 2026 is unusual because similar derivatives/volatility readings occurred without a known centralized-counterparty failure.",
            "The report does not claim this was Bitcoin's largest historical drawdown. March 2020 and May 2021 were larger. Its distinguishing feature is the combination of a base-layer security narrative, pre-existing ETF distribution, reactive leveraged dip-buying and a large short-gamma put wall.",
        ],
        table={"title": "Table 19.1 — Synchronized return windows", "df": windows,
               "columns": ["window", "btc_pct", "nasdaq_comp_pct", "sp500_pct", "gold_pct", "ust_2y_bps", "ust_10y_bps"]},
        subsections=[{"title": "19.1 Historical episode comparison", "table": {"df": hist,
                     "columns": ["episode", "peak_to_trough_pct", "duration_days", "primary_catalyst", "key_similarity_or_difference"]}}],
        chart="treasury_yields_btc_comparison.png")

    add(20, "Statistical Diagnostics & Association Limits",
        "Correlations support the transmission map; they do not convert a reconstructed path into causal identification.",
        [
            "Six diagnostics were run on the synchronized series. The highest associations are between hourly absolute returns and turnover/depth, hourly returns and changes in perpetual/Coinbase CVD, and the build-window inverse relationship between price and native-BTC OI. These are consistent with the proposed market-microstructure mechanism.",
            "The results must not be read as structural elasticities or independent causal proof. The 1H series includes interpolation; CVD, GEX and liquidations are calibrated reconstructions; returns and volatility are serially correlated; and mechanical relationships exist by construction. HAC or block-bootstrap inference on raw tick/order-book data would be required for publication-grade econometric confirmation.",
            "The strongest evidence remains cross-source timing and accounting: verified candles, official timestamps, issuer flows, native-BTC OI checkpoints, liquidation prints and on-chain transaction tracing.",
        ],
        table={"title": "Table 20.1 — Hourly and daily statistical diagnostics", "df": stats_df,
               "columns": ["test_id", "specification", "sample_n", "pearson_r", "r_squared", "spearman_rho", "p_value"]},
        subsections=[{"title": f"20.{i+1} {r.test_id} interpretation", "paragraphs": [r.interpretation]}
                     for i, r in stats_df.iterrows()])

    add(21, "Counterfactual Removal Analysis",
        "Removing any one layer changes the outcome; removing leverage and gamma most changes the terminal tail.",
        [
            "Counterfactuals are disciplined thought experiments, not alternative observed histories. Each factor is removed in isolation while the others remain. The exercise tests whether a candidate explains initiation, path dependence, or terminal depth.",
        ],
        subsections=[
            {"title": f"21.{i+1} {r.removed_factor}", "paragraphs": [
                f"Expected trajectory without the factor: {r.expected_trajectory_without_factor}",
                f"Unique explanatory contribution: {r.what_the_factor_uniquely_explained}",
                f"Verdict: {r.counterfactual_verdict}",
            ]} for i, r in counter.iterrows()
        ],
        callout={"label": "COUNTERFACTUAL SYNTHESIS", "text": "Without the Dec. 2–3 catalyst, a >30% three-day decline to $41.7k is unlikely. Without counter-trend leverage, a spot/ETF repricing need not have produced a vertical $41.7k wick. Both statements can be true simultaneously."})

    add(22, "Independent Review A — Evidence Audit",
        "The report's most important corrections are refusals to overclaim.",
        [
            "Review A tests whether the language exceeds the evidence. It specifically downgrades claims of an actual quantum break, raw realized-loss precision, exact dealer books, dormant-miner exchange dumping, finalized Dec. 4 ETF flows and executed corporate sales.",
        ],
        subsections=[
            {"title": f"22.{i+1} {r.audit_item}", "paragraphs": [
                f"Naive claim challenged: {r.naive_claim_challenged}",
                f"Finding: {r.audit_finding}",
                f"Correction applied: {r.report_correction_applied}",
            ]} for i, r in audits["review_a"].iterrows()
        ])

    add(23, "Independent Review B — Alternative Explanations & Invalidation",
        "Four single-cause narratives were tested against observable predictions.",
        [
            "Review B asks what each alternative should imply if true, then compares that implication with flows, timing and cross-asset prices. Pure leverage, pure ETF distribution, pure macro and insolvency/manipulation each fail at least one decisive test. A layered account survives because each component explains the part the others cannot.",
        ],
        subsections=[
            {"title": f"23.{i+1} {r.competing_hypothesis}", "paragraphs": [
                f"Testable prediction: {r.testable_prediction}",
                f"Empirical result: {r.empirical_test_result}",
                f"Verdict: {r.audit_verdict}",
            ]} for i, r in audits["review_b"].iterrows()
        ])

    add(24, "Forward Stress Monitoring & Conditional Scenarios",
        "The framework is explicitly non-predictive: indicators confirm or invalidate regimes; they do not provide trade instructions.",
        [
            "Future monitoring should start with native-BTC OI and funding, not USD OI alone; pair that with ETF flows, Coinbase spot CVD, displayed depth, DVOL/put skew and primary-source cryptographic developments. Thresholds are research heuristics. Conditions marked experimental require out-of-sample validation before systematic use.",
        ],
        table={"title": "Table 24.1 — Future market-stress monitoring framework", "df": monitor,
               "columns": ["category", "metric", "timeframe", "normal_range", "elevated_condition", "extreme_condition"]},
        subsections=[
            {"title": f"24.{i+1} {r.scenario}", "paragraphs": [
                f"Defining regime: {r.defining_regime}",
                f"Confirming indicators: {r.confirming_indicators}",
                f"Invalidation: {r.invalidating_conditions}",
            ]} for i, r in scenarios.iterrows()
        ] + [{"title": "24.5 Data limitations and next validation steps", "bullets": [
            "Replace provisional Dec. 4 ETF estimates with finalized issuer/Farside data when available.",
            "Re-estimate associations on raw tick, order-book and funding history with HAC errors and out-of-sample windows.",
            "Track Dec. 9 FOMC, Dec. 25 options expiry, January 2027 Bitcoin PQC drafts and corporate sale filings as new observations—not assumed outcomes.",
            "Separate quantum narrative intensity from actual cryptanalytic resource estimates; social-media virality is not technical evidence.",
        ]}],
        chart="multifactor_stress_dashboard.png")

    add(25, "Conclusion, Research Limitations & Numbered Bibliography",
        "The most defensible account is layered, time-ordered and explicit about what remains unknown.",
        [
            "Bitcoin's decline from $61,500 to $41,689.50 was initiated by a psychological/policy catalyst transmitted through a structurally weak spot market and completed by crowded leverage in a negative-gamma, low-liquidity environment. Dec. 4 macro/AI stress helped trigger the second leg. The evidence does not establish a break of secp256k1, RSA, NIST standards or Bitcoin consensus.",
            "The November ETF/spot regime explains fragility; the Dec. 2 inflow and muted initial response explain why government headlines alone are insufficient. The Dec. 3 Prince/industry sequence explains timing; the +21.6% OI build explains fuel; $6.60B of two-wave liquidations and negative GEX explain speed; cross-asset data bound the macro contribution.",
            "Residual uncertainties are material: exact dealer OTC books, AP hedge timing, revised ETF settlements, venue-level full order-book history, raw on-chain entity classification and causal elasticities. Evidence grades are therefore explicit rather than implying certainty.",
            "Data and code are included with this report. CSV tables, Parquet time series, chart-generation code, tests and methodology notes permit independent inspection. Nothing in this report is investment, legal, tax or security advice.",
        ],
        table={"title": "Table 25.1 — Numbered bibliography", "df": pd.DataFrame(bibliography), "columns": ["id", "citation"]},
        callout={"label": "FINAL ASSESSMENT", "text": "A verified narrative shock met a pre-weakened spot market. Leveraged dip-buyers supplied the fuel; negative gamma and forced liquidation supplied the acceleration. The terminal wick was a market-structure event, not evidence of an accomplished cryptographic break."})

    return s
