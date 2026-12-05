"""
Chronological Event Reconstruction & Verified Data Registry.

All timestamps are maintained internally in UTC and paired with Asia/Jakarta (WIB, UTC+7).
Every empirical observation carries an explicit data provenance classification:
- VERIFIED_OBSERVED: Direct exchange, agency, or regulatory print from public disclosures.
- PARTIALLY_VERIFIED: Reported by reputable market intelligence with minor cross-provider variance.
- UNVERIFIED_RUMOR: Circulated on social channels without substantiating evidence (or later refuted).
- MODEL_DERIVED: Option dealer GEX or interpolated intraday series reconstructed from verified checkpoints.
"""

from __future__ import annotations
from datetime import datetime, timezone, timedelta
import pandas as pd


WIB_OFFSET = timedelta(hours=7)


def utc_to_wib_str(utc_iso: str) -> str:
    """Convert YYYY-MM-DD HH:MM UTC string to YYYY-MM-DD HH:MM WIB."""
    dt = datetime.strptime(utc_iso, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    wib_dt = dt.astimezone(timezone(WIB_OFFSET))
    return wib_dt.strftime("%Y-%m-%d %H:%M WIB")


def get_event_timeline_df() -> pd.DataFrame:
    """
    Build the complete chronological event reconstruction separating:
    1. Event occurrence time (UTC & WIB)
    2. Public publication / disclosure time
    3. Initial market reaction & observed BTC price move
    4. Potential significance & evidence quality
    """
    events = [
        {
            "event_id": "E01",
            "date_utc": "2025-10-06",
            "time_utc": "2025-10-06 14:00",
            "event": "Bitcoin reaches cycle all-time high ($126,200 Binance BTCUSDT; $124,752.50 record daily close) before Oct 10–11 $19B liquidation shock.",
            "source": "Binance Exchange Data; CoinGecko; Kaiko Market Structure Reports",
            "publication_time_utc": "2025-10-06 14:00 UTC (Real-time tape)",
            "market_condition": "Peak bull-cycle euphoria; Binance 1% market depth >$600M; CME annualized basis ~7.9%.",
            "price_reaction": "Subsequent Oct 10–11 crash drops BTC to ~$104,783 and permanently impairs 2% order-book depth by ~27–30%.",
            "significance": "Establishes structural post-peak liquidity fragility and initiates CME cash-and-carry basis compression.",
            "evidence_quality": "Verified",
            "phase": "Pre-Crash Structural Vulnerability",
        },
        {
            "event_id": "E02",
            "date_utc": "2026-06-22",
            "time_utc": "2026-06-22 18:00",
            "event": "U.S. President signs Executive Order 14412 ('Securing the Nation Against Advanced Cryptographic Attacks', 91 FR 38483), mandating 180-day NSA PQC status report due Dec 2026.",
            "source": "U.S. Federal Register (91 FR 38483, published June 25, 2026)",
            "publication_time_utc": "2026-06-22 18:00 UTC (Federal Register 2026-06-25)",
            "market_condition": "BTC recovering from June 2026 ETF outflow selloff ($58,566 June 30 low).",
            "price_reaction": "Negligible immediate BTC price reaction in June; establishes bureaucratic December statutory deadline.",
            "significance": "Proves December 2026 federal PQC advisories had an administrative 180-day statutory trigger alongside AI disclosures.",
            "evidence_quality": "Verified",
            "phase": "Pre-Crash Policy Baseline",
        },
        {
            "event_id": "E03",
            "date_utc": "2026-11-04",
            "time_utc": "2026-11-04 20:00",
            "event": "BTC peaks at $81,196.01 (Binance November high) before sticky U.S. inflation (Oct CPI +0.4% MoM) reprices Fed policy toward a Dec 9 rate hike.",
            "source": "Binance Spot BTCUSDT; U.S. BLS; CME FedWatch",
            "publication_time_utc": "2026-11-05 00:00 UTC (Daily close & ETF flow tape)",
            "market_condition": "10Y Treasury yield climbing toward 5.0%; CME basis compressed to ~4.74%, eroding cash-and-carry yield.",
            "price_reaction": "Initiates an 8-week losing streak and record -$6.2B November US spot BTC ETF outflow cycle.",
            "significance": "Demonstrates primary macro and institutional spot distribution began nearly 4 weeks before any Dec cryptography headlines.",
            "evidence_quality": "Verified",
            "phase": "Pre-Crash Distribution",
        },
        {
            "event_id": "E04",
            "date_utc": "2026-11-14",
            "time_utc": "2026-11-14 12:37",
            "event": "Greeks.Live documents Bitcoin options slipping into deep negative gamma exposure (Net GEX negative across $58,000–$72,000; Gamma Flip at ~$73,000).",
            "source": "Greeks.Live Options Analytics; CoinDesk Market Structure Report",
            "publication_time_utc": "2026-11-14 12:37 UTC",
            "market_condition": "BTC at $67,191; Coinbase spot CVD at -$1.08B (Oct 31–Nov 15); ETF 7-day outflows -$1.91B.",
            "price_reaction": "BTC breaks $65,000 and drops to $62,006 on Nov 15 amid >$1.65B in 24h crypto liquidations.",
            "significance": "Confirms BTC entered a dealer short-gamma regime 18 days BEFORE the Dec 2 NSA/CISA announcement.",
            "evidence_quality": "Verified",
            "phase": "Pre-Crash Derivatives Regime",
        },
        {
            "event_id": "E05",
            "date_utc": "2026-11-16",
            "time_utc": "2026-11-16 17:00",
            "event": "Anthropic privately shares draft AI-discovered structured lattice cryptography papers with CIRG (21 cryptographers) and briefs U.S. government.",
            "source": "Cryptography Incident Review Group (CIRG) Statement 1; Anthropic Repository Log",
            "publication_time_utc": "2026-11-30 22:47 UTC (Disclosed 14 days after private briefing)",
            "market_condition": "BTC trading near $64,000; spot ETF outflow streak restarting on Nov 17.",
            "price_reaction": "No immediate public reaction on Nov 16; unverified 'AI broke RSA-2048' rumors leak onto X by Nov 28–29.",
            "significance": "Separates actual private event date (Nov 16) from rumor propagation (Nov 29) and public release (Nov 30).",
            "evidence_quality": "Verified",
            "phase": "Information Incubation",
        },
        {
            "event_id": "E06",
            "date_utc": "2026-11-21",
            "time_utc": "2026-11-21 15:00",
            "event": "BTC breaks $60,000 and hits November cycle low of $55,130 (Binance spot) as VIX spikes to 35.89 and Nov 20 ETF outflows hit -$669.2M.",
            "source": "Binance Spot BTCUSDT; Farside Investors; CBOE VIX",
            "publication_time_utc": "2026-11-21 15:00 UTC",
            "market_condition": "54.76% of BTC supply in loss (7d avg); 7-day realized losses reach $9.1B by Nov 26.",
            "price_reaction": "BTC drops to $55,130, then rebounds into a fragile $57,300–$62,250 consolidation range.",
            "significance": "Establishes the $55,130–$57,336 structural support shelf and traps short-term holders (avg cost $71,900) underwater.",
            "evidence_quality": "Verified",
            "phase": "Pre-Crash Capitulation Test",
        },
        {
            "event_id": "E07",
            "date_utc": "2026-11-27",
            "time_utc": "2026-11-27 08:00",
            "event": "Deribit settles 112,323 BTC ($6.8B notional) November options expiry (put/call ratio 0.94, max pain $72,000; 70% of puts in-the-money).",
            "source": "Deribit Exchange Settlement Data; KuCoin Research",
            "publication_time_utc": "2026-11-27 08:00 UTC",
            "market_condition": "BTC Index $60,206; DVOL at 55.45; ETF outflows -$389.0M on Nov 27.",
            "price_reaction": "Post-expiry flush at 15:00 UTC drops BTC from $61,775 to $58,910, liquidating $411.7M ($331.7M longs).",
            "significance": "Clears November hedges and concentrates fresh December downside put walls at $55,000, $52,000, $50,000, and $45,000.",
            "evidence_quality": "Verified",
            "phase": "Options Positioning Reset",
        },
        {
            "event_id": "E08",
            "date_utc": "2026-11-29",
            "time_utc": "2026-11-29 19:30",
            "event": "Unverified rumors circulate on X claiming a frontier AI lab broke RSA-2048; Elon Musk replies 'I've heard this from a few people.'",
            "source": "Public X posts; Tiger Research & MIT Technology Review timelines",
            "publication_time_utc": "2026-11-29 19:30 UTC",
            "market_condition": "BTC futures OI rebuilding from 632.1k to 680.8k BTC with positive funding; thin Sunday liquidity.",
            "price_reaction": "BTC dips from ~$60,013 close (Nov 29) to $57,848 intraday low on Nov 30; Nov 30 ETF outflows -$423.5M.",
            "significance": "First observable market test of AI-cryptanalysis anxiety; illustrates rumor-driven pre-positioning.",
            "evidence_quality": "Partially Verified",
            "phase": "Rumor Phase",
        },
        {
            "event_id": "E09",
            "date_utc": "2026-11-30",
            "time_utc": "2026-11-30 22:47",
            "event": "Anthropic merges 4 lattice cryptography papers + Lean 4 proofs to GitHub at 22:47 UTC (X thread Dec 1 04:01 UTC); CIRG confirms >2^1000 ops ('galactic', zero practical threat; RSA/ECC untouched).",
            "source": "Anthropic GitHub (formal-math); CIRG Statement 1",
            "publication_time_utc": "2026-11-30 22:47 UTC (GitHub) / 2026-12-01 04:01 UTC (X thread)",
            "market_condition": "November monthly candle closes at $59,612.76 (-23.16% MoM); crowded tactical shorts anticipating RSA break.",
            "price_reaction": "Relief short-squeeze rallies BTC +3.7% on Dec 1 to $61,500.00 intraday high ($205M–$256M shorts liquidated), before fading to $59,696.32 close.",
            "significance": "Refutes RSA-break rumor; however, failure to hold $60,000 despite relief rally + Dec 1 -$314.4M ETF outflow reveals exhausted spot demand.",
            "evidence_quality": "Verified",
            "phase": "Relief Rally & Rejection",
        },
        {
            "event_id": "E10",
            "date_utc": "2026-12-01",
            "time_utc": "2026-12-01 11:30",
            "event": "Crash Reference Peak: Binance BTCUSDT hits $61,500.00 intraday high; U.S. 10Y Treasury yield surges +12 bps back above 5.05% and DXY hits 104.74.",
            "source": "Binance Spot & Perp Data; U.S. Treasury H.15 / FRED",
            "publication_time_utc": "2026-12-01 11:30 UTC (BTC high) / 21:00 UTC (UST close)",
            "market_condition": "DVOL compressed to ~45.6; Binance Perp OI ~102k BTC; 10th consecutive day of US Spot BTC ETF outflows (-$314.4M).",
            "price_reaction": "BTC rejected from $61,500 down to $59,696.32 UTC close as macro yields tighten financial conditions.",
            "significance": "Marks the exact local top ($61,500.00) preceding the December crash sequence.",
            "evidence_quality": "Verified",
            "phase": "Reference Peak",
        },
        {
            "event_id": "E11",
            "date_utc": "2026-12-02",
            "time_utc": "2026-12-02 16:00",
            "event": "ONCD, NSA, and CISA issue Joint Statement on 'SI' mathematical discoveries ('no immediate and widespread threat'); NSA separately issues Advisory PP-26-4956 urging NSS to 'immediately accelerate' PQC transition.",
            "source": "NSA Press Release & CSA PP-26-4956; CISA / White House ONCD Joint Statement",
            "publication_time_utc": "2026-12-02 16:00–19:47 UTC (@NSACyber X post at 19:47 UTC)",
            "market_condition": "BTC trading calmly between $59,450 and $60,682 during US cash hours; US Spot BTC ETFs actually record +$190.2M net inflow (IBIT +$221.5M) on Dec 2.",
            "price_reaction": "Muted initial U.S.-session reaction: BTC slips only ~1.4% from ~$59,800 to close Dec 2 UTC at $58,865.80.",
            "significance": "Crucial chronological finding: the official government advisory alone did NOT trigger an immediate flash crash during US hours.",
            "evidence_quality": "Verified",
            "phase": "Initial Catalyst (Delayed Transmission)",
        },
        {
            "event_id": "E12",
            "date_utc": "2026-12-03",
            "time_utc": "2026-12-03 03:18",
            "event": "Eight tech giants (Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI, Oracle) publish joint PQC statement (03:18 UTC); Cloudflare CEO Matthew Prince posts 'Do not ignore this... Assume anything that uses RSA or Elliptic Curve cryptography' (03:25–03:41 UTC).",
            "source": "Anthropic/OpenAI/Google Joint Statement; @eastdakota (Matthew Prince) verified X posts",
            "publication_time_utc": "2026-12-03 03:18–03:41 UTC (10:18–10:41 WIB)",
            "market_condition": "Thin Asian/overnight order books; leveraged long liquidation shelf resting at $57,336; Elon Musk amplifies NSA link at 05:18 UTC.",
            "price_reaction": "Immediate breakdown: BTC drops from ~$58,600 (05:00 UTC) through $57,336 shelf, plunging to $50,855 (Binance spot) by 12:00–13:00 UTC (-13.6% on day).",
            "significance": "Explicitly bridges unnamed government 'SI discoveries' to Elliptic Curve Cryptography (Bitcoin's signature family), igniting Wave 1 selling.",
            "evidence_quality": "Verified",
            "phase": "Wave 1 Catalyst & Breakdown",
        },
        {
            "event_id": "E13",
            "date_utc": "2026-12-03",
            "time_utc": "2026-12-03 08:30",
            "event": "Dormant 2009–2010 Satoshi-era miner wallets move coins (four 50-BTC P2PK wallets move 200 BTC to P2WSH bc1q addresses; 61 early miner wallets holding 3,050 BTC activate over 26h); Wave 1 liquidations hit $262M/hr on Hyperliquid (09:00–10:00 UTC).",
            "source": "Whale Alert; Bitquery On-Chain Forensics; CoinGlass; Glassnode",
            "publication_time_utc": "2026-12-03 08:56–10:30 UTC (Whale Alert & CoinDesk)",
            "market_condition": "BTC slicing from $55,875 to $50,855; Hyperliquid force-closes $737M (14x normal); $944M–$1B crypto positions liquidated in single peak window.",
            "price_reaction": "On-chain alerts amplify 'compromised keys' panic on social media, though forensics confirm P2PK-to-SegWit migration (zero sent to exchanges).",
            "significance": "Distinguishes defensive key-hygiene migration by early miners from actual spot exchange dumping, while leveraged longs suffer $2.2B–$2.81B 24h wipeout.",
            "evidence_quality": "Verified",
            "phase": "Wave 1 Liquidation Cascade",
        },
        {
            "event_id": "E14",
            "date_utc": "2026-12-03",
            "time_utc": "2026-12-03 14:30",
            "event": "U.S. cash market opens: Spot BTC ETFs trade $4.5B in first hour ($10.85B full day) and suffer -$715.6M net outflows (IBIT -$420.4M, FBTC -$203.6M); on-chain realized losses hit all-time record $4.0B (Glassnode entity-adj; >$8B raw CryptoQuant).",
            "source": "Farside Investors; SoSoValue; Bloomberg (Eric Balchunas); Glassnode; CryptoQuant",
            "publication_time_utc": "2026-12-03 14:30–21:00 UTC (Flows published ~02:00 UTC Dec 4)",
            "market_condition": "BTC falls below $52,900–$53,000 network Realized Price; S&P 500 (+0.06%) and Nasdaq (+0.34%) finish HIGHER while cybersecurity stocks rally +13%.",
            "price_reaction": "Two BTC relief bounces fail at $54,700–$54,800; BTC closes Dec 3 UTC at $52,854.80 (-10.21% daily close).",
            "significance": "Proves Wave 1 (Dec 3) was strictly crypto-specific—equities rose while BTC suffered record spot capitulation and ETF redemptions.",
            "evidence_quality": "Verified",
            "phase": "Institutional & On-Chain Capitulation",
        },
        {
            "event_id": "E15",
            "date_utc": "2026-12-03",
            "time_utc": "2026-12-03 21:15",
            "event": "Nine Bitcoin Core contributors (Wuille, Corallo, Nick, Ruffing, et al.) declare post-quantum signatures 'top priority' with Jan 2027 draft target; UK NCSC CTO & ex-NSA Cyber Director Rob Joyce state ECC/RSA are NOT broken.",
            "source": "Delving Bitcoin Forum; Matt Corallo X post (16:15 ET); UK NCSC; Rob Joyce statement",
            "publication_time_utc": "2026-12-03 21:15 UTC (04:15 WIB Dec 4)",
            "market_condition": "Binance BTCUSDT Perp OI paradoxically RISING (+12.1% on Dec 3 toward 120,140 BTC) with positive funding as retail traders buy the dip on leverage.",
            "price_reaction": "Stabilizes BTC briefly around $52,000–$53,800, but crowded retail dip-buying rebuilds fragile long leverage without spot follow-through.",
            "significance": "Confirms technical reality (no concrete attack), yet reloads the derivatives powder keg as Binance retail account long ratio climbs toward 81–82%.",
            "evidence_quality": "Verified",
            "phase": "Leverage Reloading",
        },
        {
            "event_id": "E16",
            "date_utc": "2026-12-04",
            "time_utc": "2026-12-04 06:00",
            "event": "Metaplanet (44,000 BTC corporate treasury) revises capital policy to permit selling up to ~15% (~6,600 BTC) and drops 2026 100k BTC target; Deribit Dec 4 weekly options expire at 08:00 UTC; exchange inflows reach 133,000 BTC ($6.9B, highest since FTX).",
            "source": "Metaplanet TSE Filings; Deribit; CryptoQuant (Julio Moreno)",
            "publication_time_utc": "2026-12-04 06:00–09:00 UTC (13:00–16:00 WIB)",
            "market_condition": "Deribit Net GEX deeply negative at -$45.8M per 1% move; spot pressing directly on $50,000 put wall (-$16.6M GEX); DVOL surging past 85.",
            "price_reaction": "BTC breaks $51,000 in European hours and tests $50,001–$50,271 live against the $50,000 options put wall.",
            "significance": "Dealer short-gamma hedging around the $50,000 strike and treasury-sale headline erode psychological $50k support.",
            "evidence_quality": "Verified",
            "phase": "Gamma Wall Test",
        },
        {
            "event_id": "E17",
            "date_utc": "2026-12-04",
            "time_utc": "2026-12-04 13:30",
            "event": "U.S. November Nonfarm Payrolls unexpectedly contract by -6,000 (vs +86k/+90k expected; -78k prior revisions); AI equities sell off sharply (Nvidia -7.8% on 10-Q delay report; Nasdaq -2.37%, S&P 500 -1.47%) while 10Y yield drops 7 bps to 5.01% and Gold rallies +1.3% to $3,820.",
            "source": "U.S. Bureau of Labor Statistics (BLS); Reuters; U.S. Treasury",
            "publication_time_utc": "2026-12-04 13:30 UTC (NFP) / 14:30–21:00 UTC (US Equities)",
            "market_condition": "Dec 9 Fed 25bp hike remains ~90–95% priced due to sticky inflation; Binance Perp OI hits peak of 124,239 BTC at 18:00 UTC (+21.6% since Wed) with 81.5% of accounts net long.",
            "price_reaction": "BTC decouples from falling yields/rising gold and tracks the Nasdaq/AI equity rout lower, breaking $49,000 by 21:00 UTC ($1.02B 24h liquidations).",
            "significance": "Cross-asset tech/AI de-risking pushes BTC definitively below the $50,000 put wall into the -$8.4M ($45k) and -$7.1M ($40k) negative-gamma pocket.",
            "evidence_quality": "Verified",
            "phase": "Macro & Tech Contagion",
        },
        {
            "event_id": "E18",
            "date_utc": "2026-12-04",
            "time_utc": "2026-12-04 19:54",
            "event": "Martin Shkreli posts unverified claim on X (14:54 ET / 19:54 UTC) alleging OpenAI shared a 'P = BQP' proof with US intelligence breaking most cryptography; OpenAI staff (Will DePue 22:52 UTC, Dan Roberts 23:32 UTC) publicly refute the rumor as false.",
            "source": "Public X posts; CoinGecko / CryptoTimes / Coindoo forensic timelines",
            "publication_time_utc": "2026-12-04 19:54 UTC (02:54 WIB Dec 5)",
            "market_condition": "U.S. equity cash markets closing (21:00 UTC); weekend liquidity thinning; DVOL hitting 91.2–95.6; 1M 25d put skew hitting 29.3% (post-FTX high).",
            "price_reaction": "BTC grinds from ~$48,700 (20:35 UTC) to $47,423 (22:40 UTC); crucially, the second crash leg at 23:05 UTC occurs AFTER initial 22:52 UTC refutation.",
            "significance": "Demonstrates how an unverified social-media rumor acted as psychological spark, while mechanical liquidations continued even after refutation.",
            "evidence_quality": "Unverified (Refuted Rumor)",
            "phase": "Rumor Spark & Late-Friday Flush",
        },
        {
            "event_id": "E19",
            "date_utc": "2026-12-04",
            "time_utc": "2026-12-04 22:45",
            "event": "Wave 2 Two-Leg Flash Crash: Leg 1 (22:45 UTC 5m candle) drops Binance Spot BTCUSDT from $47,423.31 to $44,800.00 ($215M vol); Leg 2 (23:05 UTC 5m candle) plunges from $45,487.52 to $42,000.00 exact spot low ($223M vol) and $41,689.50 Binance BTCUSDT Perp low ($41,666 Bitstamp at 23:09 UTC).",
            "source": "Binance Spot & Futures 5m Kline Data; Bitstamp; CoinGlass; OKX Forced-Order API",
            "publication_time_utc": "2026-12-04 22:45–23:10 UTC (05:45–06:10 WIB Dec 5)",
            "market_condition": "Binance Perp OI collapses by 7,927 BTC in 50 mins (121,944 to 114,017 BTC); single $52.40M Binance BTCUSDT long liquidated at $43,162.69 (23:07 UTC); 24h crypto liquidations hit $3.79B ($2.59B in 4h; 519,793 traders).",
            "price_reaction": "Perp trades -$310.50 (-0.74%) below spot at trough, proving derivatives forced selling led the final flush; bounces to $45,250–$45,500 by 00:00 UTC.",
            "significance": "Smoking-gun microstructure proof: the move from $47,423 to $41,689.50 was a textbook leveraged dip-buyer liquidation cascade in thin Friday-night books.",
            "evidence_quality": "Verified",
            "phase": "Terminal Liquidation Cascade",
        },
        {
            "event_id": "E20",
            "date_utc": "2026-12-05",
            "time_utc": "2026-12-05 03:13",
            "event": "Early Saturday Asian-session aftershocks: BTC fades from $45,500 UTC open back below $44,000, trading at $43,648–$43,902 (01:53–03:13 UTC) with market cap ~$880B and 24h volume ~$100.4B.",
            "source": "CoinMarketCap; CoinGecko; Binance Spot & Perp Tape",
            "publication_time_utc": "2026-12-05 01:53–03:13 UTC (08:53–10:13 WIB)",
            "market_condition": "DVOL elevated near 90+; Binance retail long share reduced from 81.5% to 76.9%; Friday Dec 4 US ETF flow settlements pending weekend/Monday reconciliation.",
            "price_reaction": "Consolidating in the $43,500–$44,200 zone (-28.6% to -29.0% from Dec 1 $61,500 high; -32.2% peak-to-trough on perp).",
            "significance": "Marks the active observation boundary of this forensic investigation as of December 5, 2026.",
            "evidence_quality": "Verified",
            "phase": "Post-Cascade Stabilization Test",
        },
    ]

    df = pd.DataFrame(events)
    df["time_wib"] = df["time_utc"].apply(utc_to_wib_str)
    cols = [
        "event_id",
        "date_utc",
        "time_utc",
        "time_wib",
        "phase",
        "event",
        "source",
        "publication_time_utc",
        "market_condition",
        "price_reaction",
        "significance",
        "evidence_quality",
    ]
    return df[cols]


def get_causal_matrix_df() -> pd.DataFrame:
    """Return the structured Causal Attribution Matrix (Part 9)."""
    rows = [
        {
            "candidate_cause": "Quantum / AI Cryptography Security News",
            "classification": "1. Initial Psychological Catalyst & Tail-Risk Narrative",
            "supporting_evidence": (
                "Dec 2 ONCD/NSA/CISA statement & NSA CSA PP-26-4956 followed at 03:18–03:41 UTC Dec 3 by 8-tech-giant PQC call and "
                "Cloudflare CEO flagging RSA/ECC immediately preceded Wave 1 break below $57,336; 9 Bitcoin Core devs elevated PQC to top priority."
            ),
            "contradicting_evidence": (
                "Joint statement explicitly found 'no immediate and widespread threat'; Anthropic's Nov 30 papers targeted Module-LWE (>2^1000 ops), "
                "not secp256k1; UK NCSC & ex-NSA Dir. Rob Joyce confirmed no RSA/ECC break; BTC barely moved during US hours on Dec 2 after official release."
            ),
            "timing": "Private briefing Nov 16; rumors Nov 29; official release Dec 2 ~16:00 UTC; market break Dec 3 03:25–05:00 UTC; refuted rumor Dec 4 19:54 UTC.",
            "assessment": "STRONGLY SUPPORTED (as Psychological Catalyst); WEAKLY SUPPORTED (as Immediate Technical Compromise)",
        },
        {
            "candidate_cause": "Spot Bitcoin ETF Outflows",
            "classification": "3. Primary Pre-Crash Spot Distribution & Demand Vacuum",
            "supporting_evidence": (
                "Record -$6.20B Nov net outflows (IBIT -$5.24B), 10-day -$4.18B streak (Nov 17–Dec 1), and -$715.6M net outflow on Dec 3 "
                "(largest since May 27) on $10.85B volume drained structural institutional bid and forced AP/inventory adjustments."
            ),
            "contradicting_evidence": (
                "Dec 2 recorded +$190.2M net INFLOW (IBIT +$221.5M) right before the Dec 3 crash; ~50% of 2026 ETF outflows reflect delta-neutral "
                "CME basis unwinds (4.8% basis) rather than directional dumping; in-kind redemptions (approved July 2025) decouple redemptions from instant exchange market sells."
            ),
            "timing": "Preceded crash (Nov 2–Dec 1 -$6.5B+) and reinforced Wave 1 during US cash hours on Dec 3 (-$715.6M).",
            "assessment": "STRONGLY SUPPORTED (as Structural Vulnerability & Secondary Spot Pressure)",
        },
        {
            "candidate_cause": "Executed Spot-Market Selling Pressure",
            "classification": "3. Primary Selling Pressure (Co-Driver)",
            "supporting_evidence": (
                "Coinbase spot CVD hit -$1.08B in Nov and remained negative (-$362.6M window delta, -$456M net ask walls); Binance spot CVD fell -$7.42B "
                "(Oct 5–Dec 3); 133,000 BTC ($6.9B) flowed into exchanges by Dec 4 morning (highest since FTX); record $4.0B entity-adjusted realized losses."
            ),
            "contradicting_evidence": (
                "Spot volume (~10.9% of combined tape) was dwarfed ~8–9x by perpetual futures volume ($210B–$408.7B); during Dec 4 23:05 UTC flush, "
                "Binance spot held $42,000.00 while perp wicked to $41,689.50, showing futures led the terminal low."
            ),
            "timing": "Persistent Oct–Nov distribution; intensified Dec 3 05:00–21:00 UTC and Dec 4 morning inflows.",
            "assessment": "STRONGLY SUPPORTED",
        },
        {
            "candidate_cause": "Negative Options Gamma Exposure (GEX)",
            "classification": "4. Derivatives & Dealer Hedging Amplification",
            "supporting_evidence": (
                "BTC entered negative GEX ($58k–$72k, flip ~$73k) by Nov 14; by Dec 4 Deribit Net GEX reached -$45.8M per 1% move with zero nearby positive flip; "
                "breach of $52k (-$5.0M) and $50k (-$16.6M) put walls mechanically required short-gamma dealers to sell underlying/futures into -$8.4M ($45k) strike."
            ),
            "contradicting_evidence": (
                "GEX is model-derived under standard dealer-sign assumptions (long calls/short puts), not audited dealer books; -$45.8M/1% hedging flow is meaningful "
                "against ~$30M–$62M 1% visible depth, but smaller than multi-billion-dollar perpetual liquidations and cannot initiate a move without a price trigger."
            ),
            "timing": "Pre-existing regime (since Nov 14); sharpest amplification as spot crossed $52,000 (Dec 3) and broke $50,000 put wall (Dec 4 18:00–23:05 UTC).",
            "assessment": "MODERATELY SUPPORTED (as Pro-Cyclical Mechanical Amplifier)",
        },
        {
            "candidate_cause": "Leveraged Long Liquidations",
            "classification": "4. Primary Derivatives Cascade Engine",
            "supporting_evidence": (
                "$2.56B–$2.81B liquidated in Wave 1 (Dec 3–4) and $3.79B in Wave 2 (24h to Dec 5, 86.1% longs; $2.18B BTC; $2.59B in 4 hours; 519,793 traders); "
                "retail aggressively bought dips on leverage (BinanceBTCUSDT Perp OI +21.6% from 102,130 to 124,239 BTC while long account share hit 81.48%) right before the $41,689.50 flush."
            ),
            "contradicting_evidence": (
                "Liquidations are endogenous threshold events requiring price to reach margin-call bands ($57,336 on Dec 3; $47,400/$45,000 on Dec 4); "
                "forced selling explains cascade velocity and overshoot, not the initial break from $60,000."
            ),
            "timing": "Triggered after $57,336 broke (Dec 3 05:00–10:00 UTC) and climaxed Dec 4 22:45–23:10 UTC ($52.4M single Binance liq at 23:07 UTC).",
            "assessment": "STRONGLY SUPPORTED (as Dominant Crash Amplifier)",
        },
        {
            "candidate_cause": "Open Interest Build-Up & Forced Reduction",
            "classification": "4. Positioning Fuel & Deleveraging Accounting",
            "supporting_evidence": (
                "Counter-trend OI expansion (+22,109 BTC on Binance Perp Dec 2–4 with positive funding +0.0078% to +0.0092%/8h) proved leveraged dip-buying absorbed spot sales, "
                "followed by violent -7,927 BTC (-6.5%) OI purge in 50 minutes (22:30–23:20 UTC Dec 4)."
            ),
            "contradicting_evidence": (
                "Aggregate USD OI appeared flat/down (-5.97%) only due to BTC price depreciation, masking coin-margined and linear BTC OI expansion; "
                "OI changes alone measure net contract count, not directional intent without funding/CVD cross-checks."
            ),
            "timing": "Build-up Nov 24–29 (+48.7k BTC) and Dec 2–4 (+22.1k BTC Binance); forced flush Dec 4 22:30–23:24 UTC.",
            "assessment": "STRONGLY SUPPORTED",
        },
        {
            "candidate_cause": "Macroeconomic & Cross-Asset Tech Pressure",
            "classification": "6. Background Headwind (Nov) & Wave 2 Co-Driver (Dec 4)",
            "supporting_evidence": (
                "10Y Treasury yield >5.05%, DXY at 21-month high (105.31), and ~90–95% odds of a Dec 9 Fed rate hike tightened liquidity; on Dec 4, "
                "-6k US NFP shock + Nvidia (-7.8% on 10-Q delay report) sank Nasdaq -2.37% and S&P 500 -1.47% hours before BTC's Friday-night flush."
            ),
            "contradicting_evidence": (
                "On Dec 3 (Wave 1, BTC -10.2%), S&P 500 (+0.06%) and Nasdaq (+0.34%) ROSE; on Dec 4, 10Y yields FELL 7 bps to 5.01%, DXY slipped to 104.94, "
                "and Gold RALLIED +1.3% to $3,820—proving BTC decoupled from rate/dollar relief and traded as a distressed high-beta/tech asset."
            ),
            "timing": "Tightening pressure throughout Nov; acute equity tech contagion Dec 4 13:30–21:00 UTC.",
            "assessment": "MODERATELY SUPPORTED",
        },
        {
            "candidate_cause": "On-Chain Large-Holder, Early-Miner & Corporate Treasury Activity",
            "classification": "2 & 7. Mixed: STH Capitulation (Supported) vs Early-Miner Dumping (Weak/Coincidental)",
            "supporting_evidence": (
                "Recent buyers (<2y) realized record $4.0B losses on Dec 3; whale exchange inflows surged; Metaplanet revised policy Dec 4 to allow selling ~15% "
                "(~6,600 BTC) and hid wallet addresses, adding psychological supply overhang."
            ),
            "contradicting_evidence": (
                "Viral Dec 3 Satoshi-era miner wakes (four 50-BTC 2009/2010 P2PK wallets; 75 mining rewards; 61 early wallets with 3,050 BTC) sent ZERO BTC to exchanges—"
                "on-chain forensics show P2PK-to-P2WSH ('bc1q') key-hygiene migration; Metaplanet's 2,100 BTC Coinbase Prime transfer was an internal Superplanet subsidiary contribution, and zero actual sales were decided."
            ),
            "timing": "Dormant wallet migrations Dec 3 08:30 UTC; Metaplanet filing Dec 4 06:00 UTC; exchange inflows Dec 3–4.",
            "assessment": "MODERATELY SUPPORTED (Recent-Holder Spot Capitulation); WEAKLY SUPPORTED (Satoshi-Era / Corporate Execution)",
        },
    ]
    return pd.DataFrame(rows)
