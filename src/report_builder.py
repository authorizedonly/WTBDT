"""Markdown and PDF publisher for the Bitcoin Market Crash investigation."""

from __future__ import annotations

import hashlib
import html
import math
import re
from pathlib import Path

import pandas as pd
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, CondPageBreak, Frame, Image, KeepTogether, LongTable, NextPageTemplate,
    PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

from src.data_exporter import export_all_datasets_and_tables
from src.event_timeline import get_causal_matrix_df
from src.price_analysis import get_cross_venue_low_comparison_df
from src.liquidation_analysis import get_liquidation_venue_and_asset_breakdown
from src.statistical_tests import (
    get_conditional_scenarios_df, get_review_audits, get_bibliography_list,
    run_hourly_microstructure_regressions,
)
from src.report_content import full_sections, headline_findings
from src.visualization import generate_all_charts


NAVY = HexColor("#0F1D33")
NAVY_2 = HexColor("#172B49")
CHARCOAL = HexColor("#252E3A")
EMERALD = HexColor("#1B7A5C")
CRIMSON = HexColor("#B83A3A")
GOLD = HexColor("#C49634")
SLATE = HexColor("#5B6878")
IVORY = HexColor("#FAFAF7")
PALE = HexColor("#EEF1F4")
GRID = HexColor("#D7DDE3")
WHITE = colors.white

REPORT_TITLE = "BITCOIN MARKET CRASH"
REPORT_SUBTITLE = "Forensic Investigation of the November–December 2026 Decline"
EXEC_TITLE = "BITCOIN MARKET CRASH"
EXEC_SUBTITLE = "Executive Intelligence Summary — November–December 2026"
AUTHOR = "Quantitative Market Research"
CUTOFF_UTC = "2026-12-05 04:00 UTC"
CUTOFF_WIB = "2026-12-05 11:00 WIB"
AS_OF_DATE = "05 December 2026"

FULL_MD = "BTC_Market_Crash_Forensic_Investigation.md"
EXEC_MD = "BTC_Market_Crash_Executive_Summary.md"
FULL_PDF = "BTC_Market_Crash_Forensic_Investigation.pdf"
EXEC_PDF = "BTC_Market_Crash_Executive_Summary.pdf"

CHART_CAPTIONS = {
    "btc_price_timeline.png": ("Figure 1 — Price reconstruction and catalyst timeline", "Hourly checkpoints and the 5-minute terminal cascade. Venue and instrument distinctions explain the different extreme prints."),
    "price_vs_spot_volume.png": ("Figure 2 — Price, spot turnover and liquidation intensity", "Volume expanded as depth deteriorated; the vertical Leg-2 candle occurred when displayed liquidity was least able to absorb forced orders."),
    "spot_flow_analysis.png": ("Figure 3 — Spot, ETF, on-chain and corporate-flow forensic separation", "Executed spot sales, fund redemptions, exchange inventory and non-sale wallet transfers are economically different observations."),
    "etf_flow_timeline.png": ("Figure 4 — U.S. spot Bitcoin ETF flows and BTC close", "November's demand vacuum and Dec. 3 redemption contrast with verified Dec. 2 inflows. Dec. 4 is explicitly provisional."),
    "open_interest_analysis.png": ("Figure 5 — Coin-denominated open interest and price", "Leveraged dip-buying expanded native-BTC open interest by 21.6% into the decline before forced reduction in the terminal hour."),
    "funding_analysis.png": ("Figure 6 — Funding, long crowding and perp/spot divergence", "Positive funding and rising retail long share coexisted with aggressive taker selling."),
    "liquidation_analysis.png": ("Figure 7 — Liquidation cascades and venue distribution", "The second wave was larger, more long-concentrated and more compressed in time than the first."),
    "gex_analysis.png": ("Figure 8 — Strike-level net gamma exposure", "Model-derived dealer positioning: the $50,000 put wall was the largest single-strike exposure, with negative-gamma pockets below."),
    "volatility_analysis.png": ("Figure 9 — DVOL and downside skew term structure", "Front-end panic repricing and 29.3% one-month put skew reached the most extreme readings since November 2022."),
    "macro_comparison.png": ("Figure 10 — Cross-asset normalized performance", "Wave 1 diverged from rising equities; Wave 2 coupled to the AI/semiconductor selloff while gold advanced and yields fell."),
    "treasury_yields_btc_comparison.png": ("Figure 11 — Bitcoin, Treasury yields and equity risk", "Yields were a November headwind, not a sufficient Dec. 4 trigger: 2-year and 10-year yields each fell seven basis points."),
    "multifactor_stress_dashboard.png": ("Figure 12 — Integrated market-stress dashboard", "The composite aligns the spot break, OI build, short-gamma regime, liquidation impulse and cross-asset divergence."),
}


def _clean_cell(value) -> str:
    if value is None:
        return "—"
    if isinstance(value, float) and math.isnan(value):
        return "—"
    return str(value).replace("|", "\\|").replace("\n", " ")


def _md_table(df: pd.DataFrame, columns: list[str] | None = None) -> str:
    out = df.copy()
    if columns:
        out = out[columns]
    return out.map(_clean_cell).to_markdown(index=False)


def _table_md(spec: dict) -> list[str]:
    return [f"**{spec.get('title', 'Data table')}**", "", _md_table(spec["df"], spec.get("columns")), ""]


def build_full_markdown() -> str:
    sections = full_sections()
    lines = [
        f"# {REPORT_TITLE}", f"## {REPORT_SUBTITLE}", "",
        f"**{AUTHOR}**  ", f"**Publication date:** {AS_OF_DATE}  ",
        f"**Evidence cutoff:** {CUTOFF_UTC} / {CUTOFF_WIB}  ",
        "**Classification:** Institutional forensic research | Educational use only | Not investment advice  ",
        "**Primary venue:** Binance BTCUSDT USDS-M perpetual | **Spot cross-check:** Binance BTCUSDT spot | **Timezone:** UTC + Asia/Jakarta (WIB)",
        "", "---", "", "## Table of Contents", "",
    ]
    for s in sections:
        lines.append(f"{s['number']}. {s['title']}")
    lines += ["", "---", ""]
    for s in sections:
        n = s["number"]
        lines += [f"## {n}. {s['title']}", "", f"*{s['kicker']}*", ""]
        for p in s.get("paragraphs", []):
            lines += [p, ""]
        for b in s.get("bullets", []):
            lines.append(b if b.startswith("- ") else f"- {b}")
        if s.get("bullets"):
            lines.append("")
        if s.get("table"):
            lines += _table_md(s["table"])
        if s.get("callout"):
            c = s["callout"]
            lines += [f"> **{c['label']}** — {c['text']}", ""]
        for sub in s.get("subsections", []):
            lines += [f"### {sub['title']}", ""]
            for p in sub.get("paragraphs", []):
                lines += [p, ""]
            for b in sub.get("bullets", []):
                lines.append(f"- {b}")
            if sub.get("bullets"):
                lines.append("")
            if sub.get("table"):
                lines += _table_md(sub["table"])
        if s.get("chart"):
            title, caption = CHART_CAPTIONS[s["chart"]]
            lines += [f"![{title}](../charts/{s['chart']})", "", f"*{title}. {caption}*", ""]
        lines += ["---", ""]
    lines += [
        "## Appendix A — Primary Deliverables", "",
        "- `data/btc_synchronized_1h_nov28_dec05_2026.csv` and `.parquet`: timestamped market reconstruction with checkpoint flags.",
        "- `data/btc_dec04_5m_liquidation_cascade.csv`: terminal 5-minute sequence.",
        "- `data/us_spot_btc_etf_daily_flows_nov_dec_2026.csv`: daily issuer flows with verification status.",
        "- `data/macro_cross_asset_daily_nov27_dec05_2026.csv`: synchronized cross-asset closes.",
        "- `outputs/tables/01_*.csv` through `22_*.csv`: full-width audit, statistical, derivatives and flow tables.",
        "- `outputs/charts/`: 12 300-DPI figures; `outputs/qa_pages/`: rendered PDF quality-assurance images.", "",
        "## Appendix B — Core Formulas", "",
        "- Percentage return = (end / start − 1) × 100.",
        "- USD open interest = native-BTC OI × BTC price; native-BTC OI avoids valuation-only changes.",
        "- Perpetual/spot spread (bps) = (perpetual price / spot price − 1) × 10,000.",
        "- Black-Scholes strike GEX ($ per 1% move) = (call OI × call gamma − put OI × put gamma) × spot² × 0.01 under standard dealer signs.",
        "- Annualized 24h realized volatility = rolling 24 × 1h return standard deviation × √(24 × 365) × 100.", "",
        "## Appendix C — Evidence Grades", "",
        "- STRONGLY SUPPORTED: multiple independent sources and timing corroborate the specified role.",
        "- MODERATELY SUPPORTED: mechanism and timing are credible, but observability or model assumptions remain material.",
        "- WEAKLY SUPPORTED: some circumstantial alignment, with important contrary evidence or missing confirmation.",
        "- INCONCLUSIVE: available evidence cannot distinguish among plausible explanations.", "",
    ]
    return "\n".join(lines)


def build_executive_markdown() -> str:
    venues = get_cross_venue_low_comparison_df()
    causal = get_causal_matrix_df()
    liq = get_liquidation_venue_and_asset_breakdown()
    stats_df = run_hourly_microstructure_regressions()
    scenarios = get_conditional_scenarios_df()
    refs = get_bibliography_list()
    lines = [
        f"# {EXEC_TITLE}", f"## {EXEC_SUBTITLE}", "",
        f"**{AUTHOR}** | {AS_OF_DATE} | Evidence cutoff {CUTOFF_UTC} / {CUTOFF_WIB}", "",
        "> **Classification:** Educational forensic research. Not investment advice, a price forecast, or a recommendation to trade.", "",
        "## 1. Decision-Useful Finding", "",
        "The December 2026 Bitcoin crash was a **catalyst-led, leverage-amplified market-structure cascade**. The evidence does not support the claim that Bitcoin's elliptic-curve cryptography, RSA or NIST post-quantum standards were broken. Official and industry post-quantum publications changed market perception; pre-existing spot weakness, leveraged dip-buying, dealer short gamma and forced liquidations determined the depth of the decline.", "",
        "### Core numbers", "",
        "| Metric | Verified observation | Timestamp / qualification |", "|---|---:|---|",
        "| Local peak | $61,500.00 | Dec. 1 11:30 UTC / 18:30 WIB; Binance BTCUSDT |",
        "| Perpetual trough | $41,689.50 | Dec. 4 23:05 UTC / Dec. 5 06:05 WIB; Binance BTCUSDT perp |",
        "| Peak-to-perp-trough | **-32.21%** | 83.58 hours |",
        "| Binance spot trough | $42,000.00 | -31.71%; $310.50 / -73.9 bps above perp trough |",
        "| Completed Dec. 4 UTC close | ~$45,500.00 | Distinguish close from later wick and active Dec. 5 candle |",
        "| Dec. 5 active observation | $43,671.35 | 03:15 UTC / 10:15 WIB; not a daily close |",
        "| Wave-1 liquidations | ~$2.81B | Dec. 3–4; $2.19B longs |",
        "| Wave-2 liquidations | ~$3.79B | 24h to Dec. 5; 86.1% longs; $2.59B in four hours |",
        "| Native-BTC Binance perp OI build | +21.6% | 102,130 → 124,239 BTC, Dec. 3 open → Dec. 4 18:00 UTC |",
        "| Estimated Deribit net GEX | -$45.8M / 1% | Dec. 4; model-derived standard dealer-sign estimate |", "",
        "## 2. The Causal Chain", "",
        "1. **Pre-existing vulnerability (October–November).** November fell -23.16%, U.S. spot ETFs lost approximately $6.20B, and displayed depth remained impaired after the October 2025 leverage shock. Greeks.Live identified a negative-gamma regime on Nov. 14.",
        "2. **Catalyst (Dec. 2–3).** ONCD/NSA/CISA published on Dec. 2, but BTC's initial response was muted and ETFs recorded +$190.2M. The decisive break followed the Dec. 3 03:18 UTC eight-company statement and Matthew Prince's 03:25–03:41 UTC RSA/ECC posts.",
        "3. **Wave 1 (Dec. 3).** BTC fell from $58,865.80 to $52,854.80 (-10.21%), with a $50,855 intraday low. U.S. spot ETFs then recorded -$715.6M. Nasdaq rose +0.34% and S&P 500 +0.06%, rejecting a generic macro-only explanation.",
        "4. **Leverage reload (Dec. 3–4).** Traders bought the dip with leverage: Binance BTC-denominated OI rose +21.6%, funding stayed positive and retail account long share reached 81.48%. USD OI understated native leverage because the BTC price itself was collapsing.",
        "5. **Wave 2 (Dec. 4–5).** Metaplanet's policy/transfer headlines, the $50,000 put wall, -6,000 U.S. payrolls and an AI/semiconductor selloff weakened the market. The 22:45 and 23:05 UTC five-minute candles then produced the terminal liquidation air pocket.",
        "6. **Overshoot and rebound.** The 23:05 candle printed $42,000 spot and $41,689.50 perp; price rebounded to $45,250 by 23:24 UTC. That rapid mean reversion is characteristic of forced-flow overshoot in thin books.", "",
        "## 3. Causal Verdicts", "", _md_table(causal, ["candidate_cause", "classification", "assessment"]), "",
        "## 4. Four Claims That Fail the Evidence Test", "",
        "- **“Quantum computers broke Bitcoin.” — Rejected.** The cited work did not demonstrate a secp256k1 break; official statements and independent cryptographers rejected an immediate practical threat. The narrative can move markets without being technically true.",
        "- **“Satoshi-era miners dumped BTC on exchanges.” — Rejected by transaction tracing.** The viral 2009–2010 transfers moved exposed P2PK outputs to SegWit self-custody; zero coins in the examined set went to exchanges.",
        "- **“Rising coin OI proves aggressive shorting.” — Rejected as a standalone inference.** Every contract has two sides. Positive funding, 81%+ account long share and negative taker CVD indicate leveraged dip-buyers absorbing seller/hedger flow.",
        "- **“Higher Treasury yields explain the Dec. 4 flush.” — Rejected as a same-day sufficient cause.** The 2-year and 10-year yields each fell seven basis points, DXY slipped and gold rose while BTC fell. AI/semiconductor contagion was the stronger Dec. 4 cross-asset channel.", "",
        "## 5. Venue-Verified Trough", "",
        _md_table(venues, ["venue_pair", "wave2_low_dec04_usd", "low_timestamp_utc", "peak_to_low_pct", "explanation_of_variance"]), "",
        "## 6. Liquidation and Derivatives Evidence", "",
        _md_table(liq["by_wave"], ["episode", "total_crypto_liq_m", "long_share_pct", "btc_total_liq_m", "traders_liquidated"]), "",
        "The second wave's 86.1% long share and four-hour concentration are more important than the headline total alone. Binance contributed an estimated 39.1% of venue liquidations and Hyperliquid 26.0%. A single $52.40M Binance BTCUSDT long was force-closed at $43,162.69 at 23:07 UTC, after the initial 23:05 low candle had begun.", "",
        "## 7. Options and Volatility", "",
        "Under conventional dealer-sign assumptions, the Dec. 4 Deribit chain implied approximately **-$45.8M net gamma per 1% move**, with **-$16.6M at $50,000**, **-$8.4M at $45,000** and **-$7.1M at $40,000**. This created a poor environment for dip absorption. DVOL reached **95.6** and one-month 25-delta put skew **29.3%**, both the most extreme since November 2022.", "",
        "GEX is not an audited dealer ledger. OTC trades, covered-call supply and dynamic rebalancing can change actual hedge flow. The appropriate verdict is **moderately supported as an amplifier**, not proven as the initiator.", "",
        "## 8. Cross-Asset Read-Through", "",
        "| Window | BTC | Nasdaq Composite | Gold | Rates / dollar | Interpretation |", "|---|---:|---:|---:|---|---|",
        "| Dec. 3 close-to-close | -10.21% | +0.34% | +2.98% | 10Y +1 bp; DXY +0.18% | Crypto-specific Wave 1 |",
        "| Dec. 4 close-to-close | -13.92% | -2.37% | +1.30% | 2Y/10Y -7 bps; DXY -0.10% | AI/tech contagion despite lower yields |",
        "| Dec. 2 close → Dec. 4 close | -22.71% | -2.03% | +4.33% | 10Y -6 bps | BTC drawdown ~11× Nasdaq |",
        "| Nov. 30 close → Dec. 5 active | -26.74% | -1.19% | +5.01% | DXY +0.48% | Gold, not BTC, captured haven demand |", "",
        "## 9. Statistical Diagnostics — Useful but Bounded", "",
        _md_table(stats_df, ["test_id", "pearson_r", "r_squared", "p_value", "interpretation"]), "",
        "These diagnostics use a 173-hour reconstruction with verified checkpoints and interpolated intermediate values. Strong associations support the mechanism but do not establish structural causal elasticities; raw tick/order-book data and HAC/block-bootstrap inference are required for stronger econometric claims.", "",
        "## 10. Forward Monitoring Framework (Not Forecasts)", "",
        _md_table(scenarios, ["scenario", "defining_regime", "invalidating_conditions"]), "",
        "Priority monitors: (1) native-BTC OI versus price and funding; (2) finalized ETF flows plus Coinbase spot CVD; (3) ±1% order-book depth; (4) DVOL and 25-delta put skew; (5) Dec. 9 FOMC outcome; (6) Dec. 25 options expiry; (7) January 2027 Bitcoin PQC drafts; (8) actual—not authorized—corporate sales.", "",
        "## 11. Evidence Audit", "",
        "- **Dec. 4 ETF flow:** provisional on-chain estimate (-$451.8M / -8,712 BTC), not a finalized issuer table.",
        "- **Realized loss:** prefer Glassnode's entity-adjusted $4.0B over raw >$8B UTXO-inflated figures.",
        "- **GEX:** model-derived estimate under conventional signs; not observed dealer inventory.",
        "- **Metaplanet:** 2,100 BTC subsidiary contribution and unexecuted authorization, not a 2,100 BTC market sale.",
        "- **Interpolation:** intermediate hourly observations are flagged model-derived; regression p-values can be optimistic.", "",
        "## 12. Final Assessment", "",
        "A verified post-quantum policy sequence became a psychological catalyst when explicit RSA/ECC language reached an already weak market. November spot/ETF distribution created fragility; counter-trend leveraged dip-buying created fuel; negative gamma, forced liquidations and thin books created the terminal air pocket. Dec. 4 AI/semiconductor weakness helped open the second leg. The correct policy and risk lesson is to monitor **spot sponsorship and leverage structure before the headline**, then distinguish narrative shock from demonstrated technical compromise.", "",
        "## Selected Bibliography", "",
    ]
    lines += [f"[{r['id']}] {r['citation']}" for r in refs]
    lines += ["", "*Full 25-section report, chartbook, CSV/Parquet data and audit tables accompany this summary.*", ""]
    return "\n".join(lines)


def _register_fonts() -> tuple[str, str]:
    regular = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    try:
        pdfmetrics.registerFont(TTFont("DVSans", regular))
        pdfmetrics.registerFont(TTFont("DVSans-Bold", bold))
        pdfmetrics.registerFontFamily("DVSans", normal="DVSans", bold="DVSans-Bold", italic="DVSans", boldItalic="DVSans-Bold")
        return "DVSans", "DVSans-Bold"
    except Exception:
        return "Helvetica", "Helvetica-Bold"


FONT_REG, FONT_BOLD = _register_fonts()


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "body": ParagraphStyle("Body", parent=base["BodyText"], fontName=FONT_REG, fontSize=8.9, leading=13.1, textColor=CHARCOAL, spaceAfter=7, allowWidows=0, allowOrphans=0),
        "small": ParagraphStyle("Small", parent=base["BodyText"], fontName=FONT_REG, fontSize=7.4, leading=10.1, textColor=SLATE, spaceAfter=5),
        "kicker": ParagraphStyle("Kicker", parent=base["BodyText"], fontName=FONT_REG, fontSize=10.1, leading=14.2, textColor=SLATE, spaceAfter=12),
        "h1": ParagraphStyle("H1", parent=base["Heading1"], fontName=FONT_BOLD, fontSize=17.5, leading=21, textColor=NAVY, spaceBefore=1, spaceAfter=8, keepWithNext=True),
        "h2": ParagraphStyle("H2", parent=base["Heading2"], fontName=FONT_BOLD, fontSize=11.1, leading=14.5, textColor=NAVY, spaceBefore=10, spaceAfter=6, keepWithNext=True),
        "h3": ParagraphStyle("H3", parent=base["Heading3"], fontName=FONT_BOLD, fontSize=9.3, leading=12.5, textColor=EMERALD, spaceBefore=7, spaceAfter=4, keepWithNext=True),
        "bullet": ParagraphStyle("Bullet", parent=base["BodyText"], fontName=FONT_REG, fontSize=8.35, leading=11.8, textColor=CHARCOAL, leftIndent=13, firstLineIndent=-9, bulletIndent=1, spaceAfter=4),
        "table": ParagraphStyle("Table", parent=base["BodyText"], fontName=FONT_REG, fontSize=6.55, leading=8.45, textColor=CHARCOAL, splitLongWords=0),
        "table_head": ParagraphStyle("TableHead", parent=base["BodyText"], fontName=FONT_BOLD, fontSize=6.45, leading=8.2, textColor=WHITE, splitLongWords=0),
        "table_title": ParagraphStyle("TableTitle", parent=base["BodyText"], fontName=FONT_BOLD, fontSize=8.2, leading=11, textColor=NAVY, spaceBefore=8, spaceAfter=5, keepWithNext=True),
        "caption": ParagraphStyle("Caption", parent=base["BodyText"], fontName=FONT_REG, fontSize=7.4, leading=10, textColor=SLATE, alignment=TA_CENTER, spaceBefore=5, spaceAfter=8),
        "callout": ParagraphStyle("Callout", parent=base["BodyText"], fontName=FONT_BOLD, fontSize=9.0, leading=13, textColor=NAVY, leftIndent=4, rightIndent=4),
        "toc_title": ParagraphStyle("TOCTitle", parent=base["Heading1"], fontName=FONT_BOLD, fontSize=21, leading=25, textColor=NAVY, spaceAfter=15),
        "cover_tag": ParagraphStyle("CoverTag", fontName=FONT_BOLD, fontSize=8.4, leading=12, textColor=GOLD),
        "cover_title": ParagraphStyle("CoverTitle", fontName=FONT_BOLD, fontSize=30, leading=33, textColor=WHITE),
        "cover_sub": ParagraphStyle("CoverSub", fontName=FONT_REG, fontSize=12.5, leading=17.5, textColor="#DCE4EF", spaceBefore=13),
        "cover_thesis": ParagraphStyle("CoverThesis", fontName=FONT_BOLD, fontSize=11.4, leading=16.3, textColor="#F3F6FA", spaceBefore=22, spaceAfter=18),
        "cover_meta": ParagraphStyle("CoverMeta", fontName=FONT_REG, fontSize=8.2, leading=12, textColor="#B9C7D8"),
        "cover_risk": ParagraphStyle("CoverRisk", fontName=FONT_REG, fontSize=6.8, leading=9.6, textColor="#92A6BC"),
        "metric": ParagraphStyle("Metric", fontName=FONT_BOLD, fontSize=13.1, leading=15.5, textColor=WHITE, alignment=TA_CENTER),
        "metric_label": ParagraphStyle("MetricLabel", fontName=FONT_REG, fontSize=6.4, leading=8.2, textColor="#C4D0DE", alignment=TA_CENTER),
    }


def _p(text, style) -> Paragraph:
    """Create a safe Paragraph while preserving the report's explicit line/bold tags."""
    safe = html.escape(str(text), quote=False).replace("**", "")
    # Narrative is escaped first; only these intentional presentational tags are restored.
    for escaped, tag in (("&lt;br/&gt;", "<br/>"), ("&lt;b&gt;", "<b>"), ("&lt;/b&gt;", "</b>")):
        safe = safe.replace(escaped, tag)
    safe = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<i>\1</i>", safe)
    return Paragraph(safe.replace("\n", "<br/>"), style)


def _header_footer(canvas, doc, landscape_page=False):
    canvas.saveState()
    w, h = landscape(A4) if landscape_page else A4
    canvas.setFillColor(IVORY)
    canvas.rect(0, 0, w, h, stroke=0, fill=1)
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.55)
    canvas.line(42, h - 40, w - 42, h - 40)
    canvas.setFont(FONT_BOLD, 6.7)
    canvas.setFillColor(NAVY)
    canvas.drawString(42, h - 31, "QUANTITATIVE MARKET RESEARCH  /  BITCOIN MARKET CRASH")
    canvas.setFont(FONT_REG, 6.5)
    canvas.setFillColor(SLATE)
    label = "EXECUTIVE SUMMARY" if getattr(doc, "executive", False) else "FORENSIC INVESTIGATION"
    canvas.drawRightString(w - 42, h - 31, f"{label}  •  05 DEC 2026")
    canvas.line(42, 34, w - 42, 34)
    canvas.setFont(FONT_REG, 6.4)
    canvas.drawString(42, 23, f"Educational research only  |  Evidence cutoff {CUTOFF_UTC} / {CUTOFF_WIB}")
    canvas.setFont(FONT_BOLD, 6.8)
    canvas.setFillColor(NAVY)
    canvas.drawRightString(w - 42, 23, f"PAGE {doc.page}")
    canvas.restoreState()


def _cover(canvas, doc):
    w, h = A4
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, w, h, stroke=0, fill=1)
    canvas.setFillColor(NAVY_2)
    canvas.circle(w + 20, h - 160, 260, stroke=0, fill=1)
    canvas.setStrokeColor(GOLD)
    canvas.setLineWidth(3)
    canvas.line(46, h - 72, 46, 64)
    pts = [(360, 676), (388, 664), (416, 671), (444, 626), (472, 638), (500, 580), (528, 601), (556, 542)]
    canvas.setStrokeColor(HexColor("#35506F"))
    canvas.setLineWidth(1.2)
    for a, b in zip(pts[:-1], pts[1:]):
        canvas.line(a[0], a[1], b[0], b[1])
    for x, y in pts:
        canvas.setFillColor(GOLD if (x, y) == pts[-1] else HexColor("#6E86A2"))
        canvas.circle(x, y, 3.1, stroke=0, fill=1)
    canvas.setFont(FONT_REG, 6.5)
    canvas.setFillColor(HexColor("#8198B2"))
    canvas.drawRightString(w - 42, 42, "FORENSIC RESEARCH  /  EVIDENCE CUTOFF 05 DEC 2026 04:00 UTC")
    canvas.restoreState()


class InvestigationDocTemplate(BaseDocTemplate):
    def __init__(self, filename, executive=False, **kwargs):
        super().__init__(filename, pagesize=A4, leftMargin=42, rightMargin=42, topMargin=55, bottomMargin=47, **kwargs)
        self.executive = executive
        self.allowSplitting = 1
        portrait = Frame(42, 47, A4[0] - 84, A4[1] - 102, id="portrait", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        lw, lh = landscape(A4)
        land = Frame(38, 43, lw - 76, lh - 88, id="landscape", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        cover = Frame(66, 64, A4[0] - 118, A4[1] - 132, id="cover", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate(id="cover", frames=[cover], onPage=_cover, pagesize=A4),
            PageTemplate(id="body", frames=[portrait], onPage=lambda c, d: _header_footer(c, d, False), pagesize=A4),
            PageTemplate(id="chart_landscape", frames=[land], onPage=lambda c, d: _header_footer(c, d, True), pagesize=landscape(A4)),
        ])

    def afterFlowable(self, flowable):
        if not isinstance(flowable, Paragraph):
            return
        if flowable.style.name not in {"H1", "H2"}:
            return
        text = flowable.getPlainText()
        level = 0 if flowable.style.name == "H1" else 1
        digest = hashlib.md5(text.encode("utf-8")).hexdigest()[:10]
        key = f"{flowable.style.name.lower()}-{digest}"
        self.canv.bookmarkPage(key)
        if level == 0:
            self.canv.addOutlineEntry(text, key, level=0, closed=False)
        self.notify("TOCEntry", (level, text, self.page, key))


def _table_exhibit(spec: dict, styles, landscape_mode=True, trailing_break=True, prefix_flowables=None) -> list:
    """Start a table on a clean landscape exhibit page; leave template set to body after it."""
    content = []
    if landscape_mode:
        content += [NextPageTemplate("chart_landscape"), PageBreak()]
    if prefix_flowables:
        content += list(prefix_flowables)
    content += [
        _p(spec.get("title", "Data table"), styles["table_title"]),
        _styled_data_table(spec["df"], spec.get("columns"), styles, landscape_mode=landscape_mode),
        Spacer(1, 6),
    ]
    if landscape_mode:
        content += [NextPageTemplate("body")]
        if trailing_break:
            content += [PageBreak()]
    return content


def _styled_data_table(df, columns, styles, landscape_mode=True):
    use = df.copy()
    if columns:
        use = use[columns]
    use = use.head(120)
    headers = [str(c).replace("_", " ").upper() for c in use.columns]
    data = [[_p(h, styles["table_head"]) for h in headers]]
    for row in use.itertuples(index=False, name=None):
        data.append([_p(_clean_cell(v), styles["table"]) for v in row])
    available = (landscape(A4)[0] - 76) if landscape_mode else (A4[0] - 84)

    # Allocate width from actual content, while protecting the widest unbreakable token.
    # This prevents event IDs and ISO timestamps from being squeezed into vertical text.
    raw_widths, min_widths = [], []
    long_text_cols = {
        "event", "citation", "candidate_cause", "classification", "timing", "assessment",
        "observed_value", "interpretation", "diagnostic_interpretation", "counterevidence_or_limit",
        "evidence_against", "evidence_for", "key_similarity_or_difference", "primary_catalyst",
        "actual_dec_2026_reality", "naive_textbook_label", "diagnostic_cross_check", "metric",
        "normal_range", "elevated_condition", "extreme_condition", "verification_note",
        "economic_interpretation", "decisive_evidence", "expected_trajectory_without_factor",
        "what_the_factor_uniquely_explained", "counterfactual_verdict", "naive_claim_challenged",
        "audit_finding", "report_correction_applied", "testable_prediction", "empirical_test_result",
        "audit_verdict", "confirming_indicators", "invalidating_conditions", "defining_regime",
        "observation", "economic_meaning", "entity_or_actor", "event_phase", "instrument_type",
    }
    for col in use.columns:
        vals = use[col].astype(str).head(45)
        header = str(col).replace("_", " ").upper()
        tokens = []
        for text in list(vals) + [header]:
            tokens.extend(str(text).replace("\n", " ").split())
        longest_token = max((pdfmetrics.stringWidth(t, FONT_REG, 6.55) for t in tokens), default=20)
        min_w = min(max(longest_token + 9, 28), 100)
        lengths = vals.map(len)
        p85 = float(lengths.quantile(0.85)) if len(lengths) else 12
        raw = min(max(p85 * 3.45 + 12, min_w), 245)
        if col in long_text_cols:
            raw = max(raw, min_w, 105)
        if col in {"event", "citation"}:
            raw = max(raw, 215)
        if col in {"event_id", "id", "test_id"}:
            raw = min(max(min_w, 34), 48)
        if col in {"time_utc", "time_wib"}:
            raw = max(raw, 86)
        if col in {"date", "sample_n"}:
            raw = max(raw, min_w)
        raw_widths.append(raw)
        min_widths.append(min_w)
    total = sum(raw_widths)
    widths = [available * w / total for w in raw_widths]
    # First pass preserves minimums; second pass distributes any residual to narrative columns.
    widths = [max(w, min_w) for w, min_w in zip(widths, min_widths)]
    overflow = sum(widths) - available
    if overflow > 0:
        flexible = [i for i, w in enumerate(widths) if w > min_widths[i] + 1]
        while overflow > 0.1 and flexible:
            share = overflow / len(flexible)
            changed = False
            for i in list(flexible):
                reducible = min(share, widths[i] - min_widths[i])
                widths[i] -= reducible
                overflow -= reducible
                if widths[i] <= min_widths[i] + 0.5:
                    flexible.remove(i)
                if reducible > 0:
                    changed = True
            if not changed:
                break
    if overflow > 0.1:
        scale = available / sum(widths)
        widths = [w * scale for w in widths]
    table = LongTable(data, colWidths=widths, repeatRows=1, splitByRow=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, IVORY]),
        ("GRID", (0, 0), (-1, -1), 0.35, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def _callout(callout, styles):
    table = Table([[_p(f"{callout['label']} — {callout['text']}", styles["callout"])]], colWidths=[A4[0] - 84])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), HexColor("#EEF3F1")),
        ("BOX", (0, 0), (-1, -1), 0.7, EMERALD),
        ("LINEBEFORE", (0, 0), (0, -1), 4, GOLD),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return table


def _figure(filename, charts_dir, styles):
    path = Path(charts_dir) / filename
    if not path.exists():
        return [_p(f"Figure unavailable: {filename}", styles["small"])]
    title, caption = CHART_CAPTIONS[filename]
    with PILImage.open(path) as im:
        px_w, px_h = im.size
    max_w, max_h = landscape(A4)[0] - 76, landscape(A4)[1] - 176
    scale = min(max_w / px_w, max_h / px_h)
    img = Image(str(path), width=px_w * scale, height=px_h * scale)
    img.hAlign = "CENTER"
    return [
        NextPageTemplate("chart_landscape"), PageBreak(),
        _p(title, styles["h1"]), img,
        _p(caption + f" Source: {filename}; 300 DPI. Model-derived elements and provisional observations are labeled in the figure and accompanying text.", styles["caption"]),
        NextPageTemplate("body"), PageBreak(),
    ]


def _cover_story(executive, styles):
    subtitle = EXEC_SUBTITLE if executive else REPORT_SUBTITLE
    if executive:
        thesis = "A verified post-quantum policy shock met a pre-weakened spot market. Leveraged dip-buyers supplied the fuel; negative gamma, forced liquidations and thin books produced the terminal air pocket."
        metrics = [("-32.21%", "PEAK TO PERP TROUGH"), ("$41,689.50", "BINANCE PERP LOW"), ("$3.79B", "WAVE-2 LIQUIDATIONS")]
    else:
        thesis = "A 25-section institutional reconstruction of price, spot/ETF flows, derivatives, options gamma, on-chain evidence, macro transmission and competing causal explanations."
        metrics = [("-32.21%", "PEAK TO PERP TROUGH"), ("+21.6%", "BTC-OI DIP-BUYING BUILD"), ("-$45.8M", "EST. NET GEX / 1%")]
    story = [
        Spacer(1, 48), _p("FORENSIC MARKET STRUCTURE RESEARCH  /  05 DECEMBER 2026", styles["cover_tag"]),
        Spacer(1, 21), _p("BITCOIN<br/>MARKET CRASH", styles["cover_title"]),
        _p(subtitle, styles["cover_sub"]), Spacer(1, 7), _p(thesis, styles["cover_thesis"]),
    ]
    cells = [[_p(v, styles["metric"]), _p(lbl, styles["metric_label"])] for v, lbl in metrics]
    mt = Table([cells], colWidths=[(A4[0] - 134) / 3] * 3, rowHeights=[58])
    mt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY_2), ("BOX", (0, 0), (-1, -1), 0.65, HexColor("#3B516D")),
        ("INNERGRID", (0, 0), (-1, -1), 0.45, HexColor("#3B516D")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story += [
        mt, Spacer(1, 21), _p(f"<b>{AUTHOR}</b>", styles["cover_meta"]), Spacer(1, 6),
        _p(f"Publication date {AS_OF_DATE}<br/>Evidence cutoff {CUTOFF_UTC} / {CUTOFF_WIB}<br/>Primary venue Binance BTCUSDT perpetual | Spot reference Binance BTCUSDT<br/>Timestamp convention UTC + Asia/Jakarta (WIB, UTC+7)", styles["cover_meta"]),
        Spacer(1, 17),
        _p("EDUCATIONAL RESEARCH ONLY. This document is not investment, legal, tax or security advice and contains no recommendation to buy, sell, hedge or size any position. Conditional scenarios are monitoring frameworks, not forecasts or price targets.", styles["cover_risk"]),
        NextPageTemplate("body"), PageBreak(),
    ]
    return story


def build_full_pdf(pdf_path, charts_dir):
    styles = _styles()
    doc = InvestigationDocTemplate(str(pdf_path), executive=False, title=REPORT_TITLE, author=AUTHOR, subject=REPORT_SUBTITLE)
    story = _cover_story(False, styles)
    story += [
        _p("Contents", styles["toc_title"]),
        _p("The report is organized into 25 evidence-linked sections, followed by appendices in the Markdown edition. PDF bookmarks and the live table below provide direct navigation.", styles["body"]),
        Spacer(1, 8),
    ]
    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle(name="TOC1", fontName=FONT_BOLD, fontSize=9.1, leading=15, leftIndent=0, firstLineIndent=0, textColor=NAVY, spaceBefore=3),
        ParagraphStyle(name="TOC2", fontName=FONT_REG, fontSize=7.4, leading=11, leftIndent=18, firstLineIndent=0, textColor=SLATE),
    ]
    toc.dotsMinLevel = 0
    story += [toc, PageBreak()]
    story += [
        _p("Reader Guide & Evidence Labels", styles["h1"]),
        _p("Observed prints are not given the same evidentiary weight as model estimates or social-media claims. The full methodology is in Section 3. USD figures are nominal dollars; BTC OI is native units unless explicitly labeled otherwise. All WIB conversions use UTC+7.", styles["body"]),
        _p("Core finding", styles["h2"]), _p(headline_findings()[0], styles["body"]),
        _p("Price measure", styles["h2"]), _p(headline_findings()[1], styles["body"]),
        _p("Research boundary", styles["h2"]),
        _p("The cutoff is Dec. 5 04:00 UTC. Later developments are not used. The report does not claim access to private dealer books, undisclosed AP hedge instructions, exchange margin-engine source code or any non-public Bitcoin cryptographic vulnerability.", styles["body"]),
        PageBreak(),
    ]
    for section in full_sections():
        n = section["number"]
        story += [_p(f"{n}. {section['title']}", styles["h1"]), _p(section["kicker"], styles["kicker"])]
        for p in section.get("paragraphs", []):
            story.append(_p(p, styles["body"]))
        for b in section.get("bullets", []):
            story.append(Paragraph(f"• {html.escape(b, quote=False)}", styles["bullet"]))
        if section.get("table") and section.get("callout"):
            story += [Spacer(1, 3), _callout(section["callout"], styles), Spacer(1, 7)]
        if section.get("table"):
            subsections = section.get("subsections", [])
            next_is_landscape_table = bool(subsections and subsections[0].get("table"))
            later_body_content = bool(subsections) and not next_is_landscape_table
            # When portrait body content follows, return immediately. Consecutive exhibit
            # pages need only one transition break; the next exhibit supplies it.
            story += _table_exhibit(
                section["table"], styles, landscape_mode=True,
                trailing_break=later_body_content,
            )
        if section.get("callout") and not section.get("table"):
            story += [Spacer(1, 5), _callout(section["callout"], styles), Spacer(1, 7)]
        subsections = section.get("subsections", [])
        for sub_idx, sub in enumerate(subsections):
            # Keep a subsection heading with its explanatory paragraphs; isolated one-line
            # carry-over pages are not acceptable in the institutional edition.
            group = [_p(sub["title"], styles["h2"])]
            for p in sub.get("paragraphs", []):
                group.append(_p(p, styles["body"]))
            for b in sub.get("bullets", []):
                group.append(Paragraph(f"• {html.escape(b, quote=False)}", styles["bullet"]))
            if sub.get("table"):
                has_next_subsection = sub_idx < len(subsections) - 1
                next_is_landscape_table = has_next_subsection and bool(subsections[sub_idx + 1].get("table"))
                story += _table_exhibit(
                    sub["table"], styles, landscape_mode=True,
                    trailing_break=has_next_subsection and not next_is_landscape_table,
                    prefix_flowables=[KeepTogether(group)],
                )
            else:
                story.append(KeepTogether(group))
        if section.get("chart"):
            story.extend(_figure(section["chart"], charts_dir, styles))
        else:
            story += [Spacer(1, 9), PageBreak()]
    story += [
        _p("Appendix — Publication & Risk Notice", styles["h1"]),
        _p("This publication is a research artifact assembled from public information available by the stated cutoff. Prices can differ by venue and sampling convention. On-chain provider methodologies differ. Options GEX and reconstructed intraday series are model-derived. Provisional data are labeled. No representation is made that future observations will follow any scenario.", styles["body"]),
        _p("Reproducibility", styles["h2"]),
        _p("The accompanying repository includes modular Python source, CSV and Parquet datasets, 22 audit tables, 12 chart files, unit tests, methodology notes and PDF render-QA output. Running main.py regenerates the deliverables from the packaged observations.", styles["body"]),
        _p("Required citation", styles["h2"]),
        _p("Quantitative Market Research (2026). Bitcoin Market Crash: Forensic Investigation of the November–December 2026 Decline. Evidence cutoff Dec. 5, 2026 04:00 UTC.", styles["body"]),
        Spacer(1, 14),
        _callout({"label": "FINAL ASSESSMENT", "text": "Narrative shock determined timing; spot distribution determined fragility; leveraged dip-buying determined fuel; short gamma and forced liquidation determined terminal depth."}, styles),
    ]
    doc.multiBuild(story)


def build_executive_pdf(pdf_path, charts_dir):
    styles = _styles()
    doc = InvestigationDocTemplate(str(pdf_path), executive=True, title=EXEC_TITLE, author=AUTHOR, subject=EXEC_SUBTITLE)
    story = _cover_story(True, styles)
    story += [_p("Executive Intelligence Summary", styles["h1"]),
              _p("Decision-useful findings with explicit evidence grades. Full methodology, tables and source notes appear in the companion 25-section forensic report.", styles["kicker"])]
    for finding in headline_findings():
        story.append(Paragraph(f"• {html.escape(finding, quote=False)}", styles["bullet"]))
    story.append(_callout({"label": "PRIMARY VERDICT", "text": "A verified policy/industry sequence became a psychological catalyst. Leverage and dealer short convexity—not a demonstrated cryptographic failure—explain the terminal $41,689.50 print."}, styles))
    story += [PageBreak(), _p("1. Verified Price & Venue Map", styles["h1"])]
    venues = get_cross_venue_low_comparison_df()
    story += [_p("Table E1 — Venue-specific lows", styles["table_title"]),
              _styled_data_table(venues, ["venue_pair", "wave2_low_dec04_usd", "low_timestamp_utc", "peak_to_low_pct"], styles, landscape_mode=False),
              _p("Peak $61,500 at Dec. 1 11:30 UTC; perpetual trough $41,689.50 at Dec. 4 23:05 UTC (-32.21%). Binance spot low $42,000 (-31.71%). Completed Dec. 4 close approximately $45,500; Dec. 5 03:15 UTC observation $43,671.35.", styles["body"])]
    story.extend(_figure("btc_price_timeline.png", charts_dir, styles))
    story += [_p("2. Causal Chain", styles["h1"])]
    steps = [
        ("1 / PRE-EXISTING FRAGILITY", "October 2025 depth damage, -23.16% November, -$6.20B monthly ETF outflow, short-term-holder losses and negative GEX from Nov. 14."),
        ("2 / DEC. 2–3 CATALYST", "Official PQC release on Dec. 2 had a muted initial session and +$190.2M ETF inflow. The Dec. 3 industry statement and Prince RSA/ECC posts preceded the decisive break."),
        ("3 / WAVE 1", "$50,855 low; -10.21% close; -$715.6M ETF outflow; equities rose. This was crypto-specific, not universal risk-off."),
        ("4 / LEVERAGE RELOAD", "Native-BTC OI +21.6%, funding positive, 81.48% account long share. USD OI masked the leverage build as price fell."),
        ("5 / WAVE 2", "$50,000 put wall, Metaplanet headlines, -6k payrolls and AI/semiconductor rout set up the Friday flush."),
        ("6 / TERMINAL OVERSHOOT", "$42,000 spot and $41,689.50 perp in the 23:05 candle, then $45,250 by 23:24. Forced flow dominated a thin book."),
    ]
    for label, text in steps:
        story += [_p(label, styles["h2"]), _p(text, styles["body"])]
    story.extend(_figure("spot_flow_analysis.png", charts_dir, styles))
    story += [_p("3. Leverage & Liquidation Proof", styles["h1"])]
    liq = get_liquidation_venue_and_asset_breakdown()
    story += [_p("Table E2 — Liquidation episodes", styles["table_title"]),
              _styled_data_table(liq["by_wave"], ["episode", "total_crypto_liq_m", "long_share_pct", "btc_total_liq_m", "traders_liquidated"], styles, landscape_mode=False),
              _p("Wave 2 concentrated $2.59B in four hours. Binance and Hyperliquid were the largest venues; a $52.40M Binance BTCUSDT long was force-closed at $43,162.69 at 23:07 UTC.", styles["body"])]
    story.extend(_figure("liquidation_analysis.png", charts_dir, styles))
    story += [_p("4. Macro Boundary Conditions", styles["h1"]),
              _p("Wave 1 rejected a macro-only account: BTC -10.21%, Nasdaq +0.34%, S&P 500 +0.06%. Wave 2 supported an AI/semiconductor channel: NVDA -7.81%, Nasdaq -2.37%, S&P 500 -1.47%. But the 2-year and 10-year Treasury yields each fell seven basis points and gold rose to $3,820.10, so 'higher yields caused Friday's flush' is inconsistent with the data.", styles["body"])]
    story.extend(_figure("macro_comparison.png", charts_dir, styles))
    story += [_p("5. Evidence Audit & Alternative Explanations", styles["h1"])]
    audits = get_review_audits()
    for r in audits["review_a"].itertuples(index=False):
        story.append(KeepTogether([
            _p(r.audit_item, styles["h2"]),
            _p(r.audit_finding, styles["body"]),
            _p(f"Correction: {r.report_correction_applied}", styles["small"]),
        ]))
    story += [PageBreak(), _p("6. Conditional Scenarios — Not Forecasts", styles["h1"])]
    for r in get_conditional_scenarios_df().itertuples(index=False):
        story.append(KeepTogether([
            _p(r.scenario, styles["h2"]), _p(r.defining_regime, styles["body"]),
            _p(f"Confirming indicators: {r.confirming_indicators}", styles["small"]),
            _p(f"Invalidation: {r.invalidating_conditions}", styles["small"]),
        ]))
    story.extend(_figure("multifactor_stress_dashboard.png", charts_dir, styles))
    story += [
        _p("7. Final Assessment", styles["h1"]),
        _p("The evidence supports a layered account. The official/industry post-quantum sequence supplied the timing shock; November spot and ETF distribution supplied fragility; reactive leveraged dip-buying supplied fuel; negative dealer gamma, illiquidity and forced liquidations supplied acceleration; Dec. 4 AI/semiconductor weakness helped open the second leg.", styles["body"]),
        _p("It does not support a demonstrated break of secp256k1, RSA, NIST standards or Bitcoin consensus. Dormant-miner transfers were key hygiene, raw realized-loss figures require entity adjustment, and Dec. 4 ETF data remain provisional at the cutoff.", styles["body"]),
        _callout({"label": "RESEARCH USE", "text": "Monitor native-BTC OI versus price, funding and CVD; finalized ETF flows and spot depth; DVOL/put skew; macro catalysts; and actual corporate sale filings. No scenario is a price target or trade recommendation."}, styles),
        Spacer(1, 12), _p("Selected Primary & Market Sources", styles["h2"]),
    ]
    for r in get_bibliography_list()[:20]:
        story.append(_p(f"[{r['id']}] {r['citation']}", styles["small"]))
    doc.multiBuild(story)


def build_all_reports(reports_dir="outputs/reports", charts_dir="outputs/charts", regenerate_charts=True, regenerate_data=True):
    r_path, c_path = Path(reports_dir), Path(charts_dir)
    r_path.mkdir(parents=True, exist_ok=True)
    c_path.mkdir(parents=True, exist_ok=True)
    if regenerate_charts:
        generate_all_charts(c_path)
    if regenerate_data:
        export_all_datasets_and_tables()
    paths = {"full_md": r_path / FULL_MD, "exec_md": r_path / EXEC_MD, "full_pdf": r_path / FULL_PDF, "exec_pdf": r_path / EXEC_PDF}
    paths["full_md"].write_text(build_full_markdown(), encoding="utf-8")
    paths["exec_md"].write_text(build_executive_markdown(), encoding="utf-8")
    build_full_pdf(paths["full_pdf"], c_path)
    build_executive_pdf(paths["exec_pdf"], c_path)
    return paths


if __name__ == "__main__":
    for key, path in build_all_reports().items():
        print(f"{key}: {path} ({path.stat().st_size:,} bytes)")
