"""
Institutional Quantitative Chart Generation Suite (Part 14 & Part 17).

Generates 12 high-resolution (300 DPI) PNG charts adhering to institutional editorial standards:
Dark navy (#0F1D33), charcoal (#222A35), muted emerald (#1B7A5C), crimson (#B83A3A),
and restrained gold (#C49634) on clean warm-ivory/off-white (#FAFAF7) figure canvases.
Note: `text.parse_math` is disabled globally so literal '$' currency symbols never trigger LaTeX math mode.
"""

from __future__ import annotations
from pathlib import Path
import textwrap
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter

from src.price_analysis import (
    build_hourly_market_reconstruction,
    build_late_friday_5m_cascade_df,
)
from src.spot_flow_analysis import (
    get_daily_etf_flows_df,
    get_dec03_fund_level_breakdown_df,
)
from src.options_gex_analysis import (
    get_strike_level_gex_profile_dec04,
    get_volatility_and_skew_term_structure_dec04,
)
from src.macro_analysis import get_daily_macro_cross_asset_df


NAVY = "#0F1D33"
CHARCOAL = "#252E3A"
EMERALD = "#1B7A5C"
CRIMSON = "#B83A3A"
GOLD = "#C49634"
SLATE = "#5B6878"
CANVAS_BG = "#FAFAF7"
PANEL_BG = "#FFFFFF"


def apply_institutional_style():
    plt.rcParams.update({
        "text.parse_math": False,  # Prevent multiple '$' currency signs from being parsed as LaTeX math!
        "figure.facecolor": CANVAS_BG,
        "axes.facecolor": PANEL_BG,
        "axes.edgecolor": "#CBD2D9",
        "axes.linewidth": 0.9,
        "axes.grid": True,
        "grid.color": "#E5E8EC",
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
        "font.family": "DejaVu Sans",
        "font.size": 9.2,
        "axes.titlesize": 10.6,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.2,
        "xtick.labelsize": 8.4,
        "ytick.labelsize": 8.4,
        "legend.fontsize": 8.2,
        "legend.frameon": True,
        "legend.facecolor": "#FFFFFF",
        "legend.edgecolor": "#D8DEE4",
    })


def _add_footer(fig: plt.Figure, source_text: str):
    wrapped = "\n".join(textwrap.wrap(source_text, width=155))
    fig.text(
        0.02,
        0.008,
        wrapped,
        fontsize=7.4,
        color=SLATE,
        ha="left",
        va="bottom",
        style="italic",
    )


def _fmt_usd_k(x, _pos):
    return f"${x:,.0f}"


def generate_all_charts(out_dir: str | Path = "outputs/charts") -> list[Path]:
    apply_institutional_style()
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    df_1h = build_hourly_market_reconstruction()
    df_5m = build_late_friday_5m_cascade_df()
    df_etf = get_daily_etf_flows_df()
    df_etf_dec3 = get_dec03_fund_level_breakdown_df()
    df_gex_strikes = get_strike_level_gex_profile_dec04()
    df_iv_term = get_volatility_and_skew_term_structure_dec04()
    df_macro = get_daily_macro_cross_asset_df()

    generated: list[Path] = []

    # -------------------------------------------------------------------------
    # CHART 1: BTC Price & Major News Timeline (1H + 5M Dual Panel)
    # File: btc_price_timeline.png
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(12.6, 8.3), gridspec_kw={"height_ratios": [1.45, 1.0]}
    )
    fig.subplots_adjust(hspace=0.35, top=0.90, bottom=0.09, left=0.08, right=0.96)
    fig.suptitle(
        "Figure 1: Bitcoin Price Reconstruction & Chronological Catalyst Timeline (Nov 28 - Dec 5, 2026)",
        fontsize=12.6, fontweight="bold", color=NAVY, y=0.965
    )

    ax1.plot(df_1h.index, df_1h["spot_close"], color=NAVY, lw=2.0, label="Binance BTCUSDT Spot (1H Close, USD)")
    ax1.plot(df_1h.index, df_1h["perp_close"], color=GOLD, lw=1.2, ls="--", alpha=0.9, label="Binance BTCUSDT Perp (1H Close, USD)")
    ax1.axhline(53000, color=SLATE, lw=1.0, ls=":", label="Network Realized Price (~$53,000, Glassnode)")
    ax1.axhline(50000, color=CRIMSON, lw=1.0, ls="-.", alpha=0.65, label="$50,000 Options Put Wall (-$16.6M GEX)")

    annotations = [
        ("2026-11-30 23:00", 59000, "Nov 30 22:47 UTC\nAnthropic 4 Lattice Papers\n(>2^1000 ops, benign)", (-78, -42), EMERALD),
        ("2026-12-01 11:00", 61500, "Dec 1 11:30 UTC\nLocal Peak: $61,500", (-55, 16), NAVY),
        ("2026-12-02 16:00", 60178, "Dec 2 16:00 UTC\nONCD/NSA/CISA Release\n(Muted initial move)", (-72, 22), SLATE),
        ("2026-12-03 03:00", 58720, "Dec 3 03:18-03:41 UTC\n8-Tech Statement +\nPrince Flags RSA/ECC", (8, 16), CRIMSON),
        ("2026-12-03 12:00", 50855, "Dec 3 12:15 UTC\nWave 1 Low: $50,855", (-55, -36), CRIMSON),
        ("2026-12-04 13:00", 51100, "Dec 4 13:30 UTC\nUS NFP -6K & NVDA Rout", (-68, 25), GOLD),
        ("2026-12-04 23:00", 42000, "Dec 4 23:05 UTC\nSpot $42,000 / Perp $41,689.50", (-155, 10), CRIMSON),
    ]
    for ts_str, y_val, text, offset, col in annotations:
        ts = pd.Timestamp(ts_str, tz="UTC")
        ax1.scatter([ts], [y_val], color=col, s=34, zorder=5)
        ax1.annotate(
            text, xy=(ts, y_val), xytext=offset, textcoords="offset points",
            fontsize=7.6, fontweight="bold", color=CHARCOAL,
            bbox=dict(boxstyle="round,pad=0.25", fc="#FFFFFF", ec=col, lw=0.85, alpha=0.95),
            arrowprops=dict(arrowstyle="->", color=col, lw=0.85),
        )

    ax1.set_title("Panel A: Synchronized 1H Trajectory Across Rumor, Government Advisory, Wave 1 & Wave 2", color=NAVY, loc="left")
    ax1.set_ylabel("Price (USD / USDT)")
    ax1.yaxis.set_major_formatter(FuncFormatter(_fmt_usd_k))
    ax1.set_ylim(39800, 65800)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %d\n%H:%M UTC"))
    ax1.legend(loc="lower left", ncol=2)

    ax2.plot(df_5m["ts"], df_5m["spot_low"], color=NAVY, marker="o", ms=4, lw=1.8, label="Binance Spot 5m Low (Trough: $42,000.00)")
    ax2.plot(df_5m["ts"], df_5m["perp_low"], color=CRIMSON, marker="s", ms=4, lw=1.6, ls="--", label="Binance Perp 5m Low (Trough: $41,689.50; -$310.50 spread)")
    ax2.fill_between(df_5m["ts"], df_5m["perp_low"], df_5m["spot_low"], color=CRIMSON, alpha=0.16, label="Perpetual Liquidation Overshoot Spread")

    t_leg1 = pd.Timestamp("2026-12-04 22:45", tz="UTC")
    t_refute = pd.Timestamp("2026-12-04 22:50", tz="UTC")
    t_leg2 = pd.Timestamp("2026-12-04 23:05", tz="UTC")
    ax2.annotate("22:45 UTC (05:45 WIB) Leg 1\n$47,423 -> $44,800 ($215M vol)", xy=(t_leg1, 44800), xytext=(-105, -34),
                 textcoords="offset points", fontsize=7.7, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=NAVY),
                 arrowprops=dict(arrowstyle="->", color=NAVY))
    ax2.annotate("22:52 UTC: Will DePue Refutes\nShkreli OpenAI Rumor (Yet Leg 2 Follows!)", xy=(t_refute, 45510), xytext=(-35, 22),
                 textcoords="offset points", fontsize=7.7, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=GOLD),
                 arrowprops=dict(arrowstyle="->", color=GOLD))
    ax2.annotate("23:05 UTC (06:05 WIB) Leg 2\nPerp $41,689.50 / Spot $42,000.00\n($52.4M single liq @ 23:07 UTC)", xy=(t_leg2, 41689.5), xytext=(18, -4),
                 textcoords="offset points", fontsize=7.7, fontweight="bold", bbox=dict(boxstyle="round,pad=0.25", fc="#FFF5F5", ec=CRIMSON),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON))

    ax2.set_title("Panel B: 5M Microstructure Forensics of Friday Flush (Dec 4 22:20-23:40 UTC / Dec 5 05:20-06:40 WIB)", color=NAVY, loc="left")
    ax2.set_ylabel("5M Candle Low (USD)")
    ax2.yaxis.set_major_formatter(FuncFormatter(_fmt_usd_k))
    ax2.set_ylim(40700, 49400)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M UTC"))
    ax2.legend(loc="upper right")

    _add_footer(
        fig,
        "Sources: Binance BTCUSDT Spot & USDS-M Perpetual Kline Checkpoints, Glassnode, NSA/CISA/ONCD. Data through 2026-12-05 04:00 UTC (11:00 WIB). "
        "1H series anchored to 34 verified prints with time-interpolation between checkpoints."
    )
    p1 = out_path / "btc_price_timeline.png"
    fig.savefig(p1, dpi=300)
    plt.close(fig)
    generated.append(p1)

    # -------------------------------------------------------------------------
    # CHART 2: BTC Price vs Spot Volume & Liquidity Depth
    # File: price_vs_spot_volume.png
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.2, 7.4), sharex=True, gridspec_kw={"height_ratios": [1.3, 1.0]})
    fig.subplots_adjust(hspace=0.20, top=0.89, bottom=0.11, left=0.08, right=0.91)
    fig.suptitle(
        "Figure 2: Bitcoin Spot Price vs. Spot Execution Volume & 1% Order-Book Depth (1H, Nov 28 - Dec 5, 2026)",
        fontsize=12.4, fontweight="bold", color=NAVY, y=0.96
    )

    ax1.plot(df_1h.index, df_1h["spot_close"], color=NAVY, lw=2.0, label="Binance BTCUSDT Spot Price (Left Axis)")
    ax1_r = ax1.twinx()
    ax1_r.plot(df_1h.index, df_1h["orderbook_depth_1pct_m"], color=EMERALD, lw=1.5, ls="--", label="Estimated +/-1% Order-Book Depth ($M, Right Axis)")
    ax1.set_ylabel("BTC Spot Price (USD)", color=NAVY)
    ax1_r.set_ylabel("+/-1% Book Depth ($ Millions)", color=EMERALD)
    ax1.yaxis.set_major_formatter(FuncFormatter(_fmt_usd_k))
    ax1.set_title("Panel A: Spot Price Trajectory Against Deteriorating Visible Order-Book Depth", loc="left", color=NAVY)
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax1_r.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="lower left")

    bar_colors = np.where(df_1h["ret_1h"] < 0, CRIMSON, EMERALD)
    ax2.bar(df_1h.index, df_1h["spot_vol_usd_m"], width=0.032, color=bar_colors, alpha=0.82, label="Hourly Spot Volume ($M, Red = Down Hour)")
    ax2.axhline(df_1h["spot_vol_usd_m"].median(), color=CHARCOAL, lw=1.0, ls=":", label=f"Median 1H Spot Vol (${df_1h['spot_vol_usd_m'].median():.0f}M)")
    ax2.annotate("Wave 1 Asian/EU Volume Surge\n(+537% Asian / +361% EU vs Dec 2)",
                 xy=(pd.Timestamp("2026-12-03 10:00", tz="UTC"), 1080), xytext=(-225, -24),
                 textcoords="offset points", fontsize=7.9, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=CRIMSON),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON))
    ax2.annotate("Dec 4 23:00 UTC Flush\n$438M in Two 5M Bars Alone",
                 xy=(pd.Timestamp("2026-12-04 23:00", tz="UTC"), 920), xytext=(-175, -48),
                 textcoords="offset points", fontsize=7.9, fontweight="bold", bbox=dict(boxstyle="round,pad=0.2", fc="#FFF5F5", ec=CRIMSON),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON))
    ax2.set_title("Panel B: Hourly BTCUSDT Spot Turnover ($ Millions) — Volume Climax Coincides with Depth Collapse", loc="left", color=NAVY)
    ax2.set_ylabel("Spot Volume ($M)")
    ax2.set_ylim(0, 1220)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d\n%H:%M UTC"))
    ax2.legend(loc="upper left")

    _add_footer(
        fig,
        "Sources: Binance BTCUSDT Spot Volume Checkpoints, TokenPost Liquidity Radar, Kaiko & CoinGlass +/-1% Depth Benchmarks. "
        "Timestamp: 2026-12-05 04:00 UTC (11:00 WIB). Intraday depth profile model-calibrated to observed stress regimes."
    )
    p2 = out_path / "price_vs_spot_volume.png"
    fig.savefig(p2, dpi=300)
    plt.close(fig)
    generated.append(p2)

    # -------------------------------------------------------------------------
    # CHART 3: Price & CVD Comparison (Spot vs Perp & Venue Dislocation)
    # File: spot_flow_analysis.png
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.2, 7.5), sharex=True, gridspec_kw={"height_ratios": [1.15, 1.15]})
    fig.subplots_adjust(hspace=0.22, top=0.89, bottom=0.11, left=0.08, right=0.91)
    fig.suptitle(
        "Figure 3: Cumulative Volume Delta (CVD) Dislocation — Institutional Coinbase Selling vs. Perpetual Flush",
        fontsize=12.4, fontweight="bold", color=NAVY, y=0.96
    )

    ax1.plot(df_1h.index, df_1h["spot_close"], color=NAVY, lw=2.0, label="BTCUSDT Spot Price (Left Axis)")
    ax1_r = ax1.twinx()
    ax1_r.plot(df_1h.index, df_1h["coinbase_spot_cvd_m"], color=CRIMSON, lw=1.9, label="Coinbase Spot CVD ($M, Persistent Distribution)")
    ax1_r.plot(df_1h.index, df_1h["binance_spot_cvd_m"], color=EMERALD, lw=1.7, ls="--", label="Binance Spot CVD ($M, Retail Dip Absorption Until Dec 4)")
    ax1_r.axhline(0, color=SLATE, lw=0.8, ls=":")
    ax1.set_ylabel("BTC Price (USD)", color=NAVY)
    ax1_r.set_ylabel("Venue Spot CVD ($M, Anchor Nov 28)", color=CHARCOAL)
    ax1.yaxis.set_major_formatter(FuncFormatter(_fmt_usd_k))
    ax1.set_title("Panel A: Venue-Level Spot CVD Divergence (Coinbase Institutional Selling vs. Binance Spot Absorption)", loc="left", color=NAVY)
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax1_r.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="lower left", fontsize=8.0)

    ax2.plot(df_1h.index, df_1h["agg_perp_cvd_m"] / 1000.0, color=CRIMSON, lw=2.1, label="Aggregated Perpetual Futures CVD ($ Billions, 13 Venues)")
    ax2.plot(df_1h.index, df_1h["agg_spot_cvd_m"] / 1000.0, color=NAVY, lw=1.7, ls="-.", label="Aggregated Spot CVD ($ Billions)")
    ax2.fill_between(df_1h.index, df_1h["agg_perp_cvd_m"] / 1000.0, 0, color=CRIMSON, alpha=0.12)
    ax2.annotate("Perpetual Taker Selling Dominates ~8.2x Spot\n(CoinGlass Window Perp Delta: -$4.89B vs Spot -$292.7M)",
                 xy=(pd.Timestamp("2026-12-04 23:00", tz="UTC"), df_1h.loc[pd.Timestamp("2026-12-04 23:00", tz="UTC"), "agg_perp_cvd_m"] / 1000.0),
                 xytext=(-280, 26), textcoords="offset points", fontsize=8.0, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=CRIMSON),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON))
    ax2.set_title("Panel B: Aggregated Perpetual CVD vs. Spot CVD ($ Billions, Anchored 2026-11-28 00:00 UTC)", loc="left", color=NAVY)
    ax2.set_ylabel("Cumulative Taker Delta ($B)")
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d\n%H:%M UTC"))
    ax2.legend(loc="lower left")

    _add_footer(
        fig,
        "Sources: CoinGlass Spot & Futures CVD Analytics, CryptOn Binance Hourly Taker Data, CryptoQuant. Anchor: 2026-11-28 00:00 UTC. "
        "Data through 2026-12-05 04:00 UTC (11:00 WIB). Hourly trajectory calibrated to verified venue delta totals."
    )
    p3 = out_path / "spot_flow_analysis.png"
    fig.savefig(p3, dpi=300)
    plt.close(fig)
    generated.append(p3)

    # -------------------------------------------------------------------------
    # CHART 4: U.S. Spot Bitcoin ETF Flow Timeline & Dec 3 Fund Breakdown
    # File: etf_flow_timeline.png
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.4, 7.8), gridspec_kw={"height_ratios": [1.35, 1.05]})
    fig.subplots_adjust(hspace=0.38, top=0.90, bottom=0.11, left=0.13, right=0.92)
    fig.suptitle(
        "Figure 4: U.S. Spot Bitcoin ETF Net Flows (Nov 2 - Dec 4, 2026) & Dec 3 Capitulation Breakdown",
        fontsize=12.4, fontweight="bold", color=NAVY, y=0.965
    )

    colors_etf = [EMERALD if v >= 0 else CRIMSON for v in df_etf["total_net_flow_m"]]
    bars = ax1.bar(df_etf["date"], df_etf["total_net_flow_m"], width=0.68, color=colors_etf, alpha=0.86, label="Daily Net ETF Flow ($M)")
    bars[-1].set_hatch("//")
    bars[-1].set_alpha(0.55)
    ax1.axhline(0, color=CHARCOAL, lw=0.9)

    ax1_r = ax1.twinx()
    ax1_r.plot(df_etf["date"], df_etf["cum_flow_since_nov02_m"] / 1000.0, color=NAVY, lw=2.1, marker="o", ms=3.5,
               label="Cumulative Net Flow Since Nov 2 ($B, Right Axis)")

    ax1.annotate("Nov 20: -$669.2M\n(VIX hits 35.89)", xy=(pd.Timestamp("2026-11-20"), -669.2), xytext=(-85, -24),
                 textcoords="offset points", fontsize=7.7, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=CRIMSON),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON))
    ax1.annotate("Dec 2: +$190.2M (IBIT +$221.5M\nsnaps 10-day -$4.18B streak)", xy=(pd.Timestamp("2026-12-02"), 190.2), xytext=(-175, 8),
                 textcoords="offset points", fontsize=7.7, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=EMERALD),
                 arrowprops=dict(arrowstyle="->", color=EMERALD))
    ax1.annotate("Dec 3: -$715.6M ($10.85B ETF Vol!)\nHatched Dec 4 = Provisional (-$451.8M)", xy=(pd.Timestamp("2026-12-03"), -715.6), xytext=(-225, -4),
                 textcoords="offset points", fontsize=7.7, fontweight="bold", bbox=dict(boxstyle="round,pad=0.2", fc="#FFF5F5", ec=CRIMSON),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON))

    ax1.set_title("Panel A: Daily & Cumulative Net Flows Across All 12 U.S. Spot BTC ETFs (Nov Record: -$6.20B)", loc="left", color=NAVY)
    ax1.set_ylabel("Daily Net Flow ($ Millions)")
    ax1_r.set_ylabel("Cumulative Flow Since Nov 2 ($B)", color=NAVY)
    ax1.set_ylim(-900, 430)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax1_r.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="lower left")

    sub_f = df_etf_dec3[df_etf_dec3["net_flow_usd_m"] != 0].copy()
    sub_colors = [EMERALD if v > 0 else CRIMSON for v in sub_f["net_flow_usd_m"]]
    y_pos = np.arange(len(sub_f))
    ax2.barh(y_pos, sub_f["net_flow_usd_m"], color=sub_colors, alpha=0.88, height=0.62)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([f"{r.ticker} ({r.fund_name.split()[0]})" for _, r in sub_f.iterrows()])
    ax2.invert_yaxis()
    ax2.axvline(0, color=CHARCOAL, lw=0.9)
    for i, (_, r) in enumerate(sub_f.iterrows()):
        offset_x = -8 if r.net_flow_usd_m < 0 else 6
        ha = "right" if r.net_flow_usd_m < 0 else "left"
        ax2.text(r.net_flow_usd_m + offset_x, i, f"${r.net_flow_usd_m:+.1f}M ({r.est_btc_delta:+,d} BTC)",
                 va="center", ha=ha, fontsize=7.9, fontweight="bold", color=CHARCOAL)
    ax2.set_xlim(-535, 95)
    ax2.set_xlabel("Net Flow on Thursday, December 3, 2026 ($ Millions)")
    ax2.set_title("Panel B: Fund-Level Net Flows on Dec 3, 2026 — IBIT & FBTC = 87.2% of -$715.6M Exit; MSBT Sole Inflow (+$4.5M)", loc="left", color=NAVY)

    _add_footer(
        fig,
        "Sources: Farside Investors, SoSoValue, TFTC Open Dataset (Verified through Dec 3, 2026 close; Dec 4 hatched bar -$451.8M is Lookonchain on-chain tracker "
        "estimate pending final T+1 issuer table). Retrieved 2026-12-05 UTC."
    )
    p4 = out_path / "etf_flow_timeline.png"
    fig.savefig(p4, dpi=300)
    plt.close(fig)
    generated.append(p4)

    # -------------------------------------------------------------------------
    # CHART 5: Open Interest vs Price & Retail vs Top-Trader Positioning
    # File: open_interest_analysis.png
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.2, 7.6), gridspec_kw={"height_ratios": [1.35, 1.0]})
    fig.subplots_adjust(hspace=0.35, top=0.90, bottom=0.10, left=0.08, right=0.92)
    fig.suptitle(
        "Figure 5: Counter-Trend Leveraged Dip-Buying — Binance BTCUSDT Perpetual Open Interest vs. Price",
        fontsize=12.4, fontweight="bold", color=NAVY, y=0.965
    )

    ax1.plot(df_1h.index, df_1h["spot_close"], color=NAVY, lw=2.0, label="BTCUSDT Price (Left Axis, USD)")
    ax1_r = ax1.twinx()
    ax1_r.plot(df_1h.index, df_1h["binance_perp_oi_btc"] / 1000.0, color=CRIMSON, lw=2.1,
               label="Binance BTCUSDT Perp Open Interest (Thousands BTC, Right Axis)")
    ax1_r.fill_between(df_1h.index, 95.0, df_1h["binance_perp_oi_btc"] / 1000.0, color=CRIMSON, alpha=0.09)

    ax1_r.annotate("Wed Dec 2 00:00 UTC\nOI: 102,130 BTC",
                   xy=(pd.Timestamp("2026-12-03 00:00", tz="UTC"), 102.13), xytext=(-105, -26),
                   textcoords="offset points", fontsize=7.7, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=SLATE),
                   arrowprops=dict(arrowstyle="->", color=SLATE))
    ax1_r.annotate("Fri Dec 4 18:00 UTC Peak\nOI: 124,239 BTC (+21.6%!)\nRetail buying falling knife",
                   xy=(pd.Timestamp("2026-12-04 18:00", tz="UTC"), 124.24), xytext=(-165, -8),
                   textcoords="offset points", fontsize=7.9, fontweight="bold",
                   bbox=dict(boxstyle="round,pad=0.25", fc="#FFF5F5", ec=CRIMSON),
                   arrowprops=dict(arrowstyle="->", color=CRIMSON))
    ax1_r.annotate("23:20 UTC Flush\n114,017 BTC (-7,927 BTC in 50m)",
                   xy=(pd.Timestamp("2026-12-04 23:00", tz="UTC"), 114.02), xytext=(-170, -34),
                   textcoords="offset points", fontsize=7.7, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=NAVY),
                   arrowprops=dict(arrowstyle="->", color=NAVY))

    ax1.set_title("Panel A: Divergent Regime — Coin-Denominated Open Interest Rose +22,109 BTC While Price Dropped ~$10,000", loc="left", color=NAVY)
    ax1.set_ylabel("BTC Price (USD)", color=NAVY)
    ax1_r.set_ylabel("Binance Perp OI ('000 BTC)", color=CRIMSON)
    ax1.yaxis.set_major_formatter(FuncFormatter(_fmt_usd_k))
    ax1_r.set_ylim(95, 130)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %d\n%H:%M UTC"))
    ax1.set_xticks(pd.to_datetime(["2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05"], utc=True))
    ax1.tick_params(axis="x", pad=8)
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax1_r.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="lower left")

    pos_times = pd.to_datetime([
        "2026-12-01 16:00", "2026-12-02 12:00", "2026-12-03 06:00", "2026-12-03 18:00",
        "2026-12-04 09:00", "2026-12-04 22:30", "2026-12-04 23:45", "2026-12-05 00:00"
    ], utc=True)
    retail_long = [69.0, 71.5, 75.8, 78.9, 82.0, 81.45, 77.30, 76.90]
    top_trader_long = [70.1, 69.5, 68.8, 68.4, 68.2, 68.10, 66.11, 66.20]

    ax2.plot(pos_times, retail_long, color=CRIMSON, marker="o", lw=2.0, label="All Binance Accounts Net Long % (Retail Crowd: 69.0% -> 82.0% -> 76.9%)")
    ax2.plot(pos_times, top_trader_long, color=EMERALD, marker="s", lw=2.0, ls="--", label="Top 20% Margin Accounts Long Position % (70.1% -> 66.1%)")
    ax2.fill_between(pos_times, top_trader_long, retail_long, color=GOLD, alpha=0.18, label="Retail vs. Large-Account Divergence Gap (+13.4 pts pre-crash)")
    ax2.set_ylabel("Net Long Share (%)")
    ax2.set_ylim(62, 86)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax2.set_xticks(pd.to_datetime(["2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05"], utc=True))
    ax2.set_title("Panel B: Binance Futures Positioning — Retail Accounts Leaned 81.5% Long While Top Traders Cut Risk", loc="left", color=NAVY)
    ax2.legend(loc="upper left")

    _add_footer(
        fig,
        "Sources: Binance Futures Public API (BTCUSDT Open Interest & Global/Top-Trader Long/Short Ratios), Coinperps, CoinGlass. "
        "Data through 2026-12-05 04:00 UTC (11:00 WIB)."
    )
    p5 = out_path / "open_interest_analysis.png"
    fig.savefig(p5, dpi=300)
    plt.close(fig)
    generated.append(p5)

    # -------------------------------------------------------------------------
    # CHART 6: Funding Rate & Perp-Spot Basis vs Price
    # File: funding_analysis.png
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.2, 7.3), sharex=True, gridspec_kw={"height_ratios": [1.2, 1.0]})
    fig.subplots_adjust(hspace=0.22, top=0.89, bottom=0.11, left=0.08, right=0.92)
    fig.suptitle(
        "Figure 6: Perpetual Funding Rate Persistence & Perp-vs-Spot Basis Dislocation (Nov 28 - Dec 5, 2026)",
        fontsize=12.4, fontweight="bold", color=NAVY, y=0.96
    )

    ax1.plot(df_1h.index, df_1h["spot_close"], color=NAVY, lw=2.0, label="BTCUSDT Spot Price (Left Axis)")
    ax1_r = ax1.twinx()
    ax1_r.plot(df_1h.index, df_1h["funding_8h_pct"] * 100.0, color=GOLD, lw=1.9, label="Binance 8H Funding Rate (bps per 8H, Right Axis)")
    ax1_r.axhline(1.0, color=SLATE, lw=0.9, ls=":", label="Neutral Clamped Plateau (+1.0 bp / +0.0100% per 8H = 10.95% APR)")
    ax1_r.axhline(0.0, color=CRIMSON, lw=0.9, ls="--")
    ax1.set_ylabel("BTC Price (USD)", color=NAVY)
    ax1_r.set_ylabel("8H Funding Rate (bps; + = Longs Pay)", color=CHARCOAL)
    ax1.yaxis.set_major_formatter(FuncFormatter(_fmt_usd_k))
    ax1_r.set_ylim(-0.35, 1.5)
    ax1.set_title("Panel A: Longs Paid Positive Funding Across Every 8H Binance Settlement Despite a 30% Selloff", loc="left", color=NAVY)
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax1_r.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="lower left")

    ax2.plot(df_1h.index, df_1h["perp_spread_bps"], color=CRIMSON, lw=1.7, label="Perpetual-vs-Spot Instantaneous Spread (bps)")
    ax2.axhline(0, color=CHARCOAL, lw=0.8)
    ax2.fill_between(df_1h.index, df_1h["perp_spread_bps"], 0, where=(df_1h["perp_spread_bps"] < 0), color=CRIMSON, alpha=0.22)
    ax2.annotate("Dec 4 23:05 UTC Flash Dislocation: -73.9 bps\n(Perp $41,689.50 vs Spot $42,000.00 = -$310.50)",
                 xy=(pd.Timestamp("2026-12-04 23:00", tz="UTC"), -73.9), xytext=(-265, 26),
                 textcoords="offset points", fontsize=8.0, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.25", fc="#FFF5F5", ec=CRIMSON),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON))
    ax2.set_title("Panel B: Perpetual-Minus-Spot Basis Spread (bps) — Deep Negative Spike Confirms Forced Futures Selling", loc="left", color=NAVY)
    ax2.set_ylabel("Spread (bps)")
    ax2.set_ylim(-85, 15)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d\n%H:%M UTC"))
    ax2.legend(loc="lower left")

    _add_footer(
        fig,
        "Sources: Binance USDS-M BTCUSDT Funding Settlements (00:00, 08:00, 16:00 UTC), Coinperps OI-Weighted Funding (+0.0078%/8h Dec 4), "
        "Binance 5m Kline Trough Comparison. Timestamp: 2026-12-05 04:00 UTC."
    )
    p6 = out_path / "funding_analysis.png"
    fig.savefig(p6, dpi=300)
    plt.close(fig)
    generated.append(p6)

    # -------------------------------------------------------------------------
    # CHART 7: Long & Short Liquidation Timeline + Venue Share
    # File: liquidation_analysis.png
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.4, 7.7), gridspec_kw={"height_ratios": [1.4, 1.0]})
    fig.subplots_adjust(hspace=0.36, top=0.90, bottom=0.10, left=0.08, right=0.95)
    fig.suptitle(
        "Figure 7: Multi-Wave Derivatives Liquidation Cascade — $2.81B Wave 1 & $3.79B Wave 2 Purge",
        fontsize=12.4, fontweight="bold", color=NAVY, y=0.965
    )

    ax1.bar(df_1h.index, df_1h["liq_long_usd_m"], width=0.034, color=CRIMSON, alpha=0.88, label="Forced Long Liquidations ($M / 1H)")
    ax1.bar(df_1h.index, -df_1h["liq_short_usd_m"], width=0.034, color=EMERALD, alpha=0.85, label="Forced Short Liquidations (-$M / 1H, Inverted)")
    ax1.axhline(0, color=CHARCOAL, lw=0.9)

    ax1.annotate("Dec 1 Relief Squeeze\n~$246M Shorts Liquidated", xy=(pd.Timestamp("2026-12-01 11:00", tz="UTC"), -168),
                 xytext=(-105, 42), textcoords="offset points", fontsize=7.7,
                 bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=EMERALD), arrowprops=dict(arrowstyle="->", color=EMERALD))
    ax1.annotate("Wave 1 Peak Hour (Dec 3 09-10 UTC)\n$944M Total ($262M BTC on Hyperliquid)", xy=(pd.Timestamp("2026-12-03 10:00", tz="UTC"), 944),
                 xytext=(-220, -4), textcoords="offset points", fontsize=7.8, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=CRIMSON), arrowprops=dict(arrowstyle="->", color=CRIMSON))
    ax1.annotate("Wave 2 Climax (Dec 4 20:00-00:00 UTC)\n$2.59B in 4H ($2.29B Longs; 519,793 Traders in 24H)",
                 xy=(pd.Timestamp("2026-12-04 23:00", tz="UTC"), 1280), xytext=(-275, -6),
                 textcoords="offset points", fontsize=7.9, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.25", fc="#FFF5F5", ec=CRIMSON), arrowprops=dict(arrowstyle="->", color=CRIMSON))

    ax1.set_title("Panel A: Hourly Forced Liquidations Across Global Crypto Derivatives ($ Millions; Longs Positive, Shorts Negative)", loc="left", color=NAVY)
    ax1.set_ylabel("Hourly Liquidations ($M)")
    ax1.set_ylim(-290, 1480)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %d\n%H:%M UTC"))
    ax1.legend(loc="upper left")

    venues = ["Binance\n(39.1%)", "Hyperliquid\n(26.0%)", "Bybit\n(13.8%)", "OKX\n(11.8%)", "Others / DeFi\n(9.3%)"]
    vals_v = [1481.9, 985.4, 523.0, 447.2, 352.5]
    cols_v = [NAVY, CRIMSON, CHARCOAL, SLATE, GOLD]
    bars_v = ax2.bar(venues, vals_v, width=0.52, color=cols_v, alpha=0.9)
    for b, v in zip(bars_v, vals_v):
        ax2.text(b.get_x() + b.get_width() / 2.0, v + 28, f"${v:,.1f}M", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=CHARCOAL)
    ax2.set_ylim(0, 1730)
    ax2.set_ylabel("24H Liquidations ($ Millions)")
    ax2.set_title("Panel B: Exchange Attribution in $3.79B Wave 2 Cascade (BTC = $2.18B [85% Longs], ETH = $606.8M, SOL = $149.1M)", loc="left", color=NAVY)

    _add_footer(
        fig,
        "Sources: CoinGlass 24h & 4h Liquidation Feeds, Bitquery On-Chain Hyperliquid & Morpho Base Forensics, OKX Forced-Order API, liquidation.lol. "
        "Data through 2026-12-05 04:00 UTC."
    )
    p7 = out_path / "liquidation_analysis.png"
    fig.savefig(p7, dpi=300)
    plt.close(fig)
    generated.append(p7)

    # -------------------------------------------------------------------------
    # CHART 8: Net GEX, Strike-Level Put Walls & Gamma Flip Timeline
    # File: gex_analysis.png
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 6.4), gridspec_kw={"width_ratios": [1.15, 1.15]})
    fig.subplots_adjust(wspace=0.22, top=0.86, bottom=0.14, left=0.07, right=0.94)
    fig.suptitle(
        "Figure 8: Options Dealer Gamma Exposure (GEX) — Strike Put-Wall Accelerants & Negative-Gamma Regime",
        fontsize=12.4, fontweight="bold", color=NAVY, y=0.955
    )

    s_cols = [EMERALD if g >= 0 else CRIMSON for g in df_gex_strikes["net_gex_m"]]
    y_s = df_gex_strikes["strike_usd"] / 1000.0
    ax1.barh(y_s, df_gex_strikes["net_gex_m"], height=1.65, color=s_cols, alpha=0.88)
    ax1.axvline(0, color=CHARCOAL, lw=1.0)
    ax1.axhline(50.3, color=NAVY, lw=1.3, ls="--", label="Dec 4 Morning Spot ($50,300)")
    ax1.axhline(42.0, color=GOLD, lw=1.3, ls="-.", label="Dec 4 23:05 UTC Spot Trough ($42,000)")
    ax1.axhline(66.0, color=EMERALD, lw=1.1, ls=":", label="Dec 25 Max Pain ($66,000)")

    ax1.annotate("Primary Put Wall: $50K\n(-$16.6M GEX / 1% move)", xy=(-16.6, 50.0), xytext=(-18.5, 55.5),
                 fontsize=7.9, fontweight="bold", bbox=dict(boxstyle="round,pad=0.2", fc="#FFF5F5", ec=CRIMSON),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON))
    ax1.annotate("Next Accelerants:\n$45K (-$8.4M) & $40K (-$7.1M)", xy=(-8.4, 45.0), xytext=(-18.5, 36.2),
                 fontsize=7.8, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=CRIMSON),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON))

    ax1.set_xlim(-19.8, 7.0)
    ax1.set_xticks([-15, -10, -5, 0, 5])
    ax1.set_xlabel("Dealer Net GEX ($ Millions per 1% BTC Move)\n14 displayed strikes: -$47.2M | Full-chain reference: -$45.8M", fontsize=8.5)
    ax1.set_ylabel("Option Strike Price ($ Thousands)")
    ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:.0f}K"))
    ax1.tick_params(axis="x", pad=8)
    ax1.set_title("Panel A: Strike-Level Net GEX ($M per 1% Move)", loc="left", color=NAVY)
    ax1.legend(loc="upper left", fontsize=7.6)

    ax2.plot(df_1h.index, df_1h["spot_close"] / 1000.0, color=NAVY, lw=2.0, label="BTC Spot Price ($K, Left Axis)")
    ax2.plot(df_1h.index, df_1h["gamma_flip_usd"] / 1000.0, color=EMERALD, lw=1.7, ls="--", label="Estimated Gamma Flip Level ($K, Left Axis)")
    ax2.fill_between(df_1h.index, df_1h["spot_close"] / 1000.0, df_1h["gamma_flip_usd"] / 1000.0, color=CRIMSON, alpha=0.10,
                     label="Short-Gamma Zone (Dealers Sell Into Drops)")

    ax2_r = ax2.twinx()
    ax2_r.plot(df_1h.index, df_1h["net_gex_m"], color=CRIMSON, lw=1.7, ls=":", label="Aggregate Net GEX ($M / 1%, Right Axis)")
    ax2.set_ylabel("BTC Price & Gamma Flip ($ Thousands)", color=NAVY)
    ax2_r.set_ylabel("Aggregate Net GEX ($M / 1% Move)", color=CRIMSON)
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:.0f}K"))
    ax2.set_ylim(38, 74)
    ax2_r.set_ylim(-60, 5)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax2.set_title("Panel B: Sub-Flip Regime & Deepening Negative GEX", loc="left", color=NAVY)
    l1, lb1 = ax2.get_legend_handles_labels()
    l2, lb2 = ax2_r.get_legend_handles_labels()
    ax2.legend(l1 + l2, lb1 + lb2, loc="lower left", fontsize=7.6)

    _add_footer(
        fig,
        "Sources: Deribit Option Chain Black-Scholes GEX Calculation (Dec 4, 2026), Greeks.Live (Nov 14 Flip ~$73K). "
        "Note: GEX is model-derived under standard dealer-sign convention (dealer long calls, short puts), not audited dealer inventory."
    )
    p8 = out_path / "gex_analysis.png"
    fig.savefig(p8, dpi=300)
    plt.close(fig)
    generated.append(p8)

    # -------------------------------------------------------------------------
    # CHART 9: Implied (DVOL) vs Realized Volatility & 25-Delta Put Skew
    # File: volatility_analysis.png
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.4, 7.7), gridspec_kw={"height_ratios": [1.25, 1.0]})
    fig.subplots_adjust(hspace=0.36, top=0.90, bottom=0.11, left=0.08, right=0.92)
    fig.suptitle(
        "Figure 9: Volatility Regime Explosion — Deribit DVOL (45.6 -> 95.6), Realized Vol & Put Skew Inversion",
        fontsize=12.4, fontweight="bold", color=NAVY, y=0.965
    )

    ax1.plot(df_1h.index, df_1h["dvol"], color=CRIMSON, lw=2.2, label="Deribit 30D Implied Volatility Index (DVOL, %)")
    ax1.plot(df_1h.index, np.minimum(df_1h["rv_24h_ann"], 185.0), color=NAVY, lw=1.7, ls="--", label="24H Rolling Annualized Realized Volatility (%, Capped @ 185%)")
    ax1_r = ax1.twinx()
    ax1_r.plot(df_1h.index, df_1h["put_skew_25d_pct"], color=GOLD, lw=1.8, ls="-.", label="30D 25-Delta Put-Call Skew (%, Right Axis)")

    ax1.annotate("Dec 1-2 Compressed Calm\nDVOL = 45.6", xy=(pd.Timestamp("2026-12-02 00:00", tz="UTC"), 45.6),
                 xytext=(-75, 22), textcoords="offset points", fontsize=7.9,
                 bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=SLATE), arrowprops=dict(arrowstyle="->", color=SLATE))
    ax1.annotate("Dec 4 Peak: DVOL = 95.6 & 1M Put Skew = 29.3%\n(Both Highest Since Nov 2022 FTX Collapse;\nImplies +/-26% Monthly / +/-5.0% Daily 1-Sigma Move)",
                 xy=(pd.Timestamp("2026-12-04 23:00", tz="UTC"), 95.6), xytext=(-315, 28),
                 textcoords="offset points", fontsize=7.9, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.25", fc="#FFF5F5", ec=CRIMSON), arrowprops=dict(arrowstyle="->", color=CRIMSON))

    ax1.set_title("Panel A: Implied Volatility Confirmed Rather Than Predicted Price Breaks — Doubling From 45.6 to 95.6 in 48H", loc="left", color=NAVY)
    ax1.set_ylabel("Annualized Volatility (%)")
    ax1_r.set_ylabel("30D 25d Put Skew (Vol Pts)", color=GOLD)
    ax1.set_ylim(10, 195)
    ax1_r.set_ylim(0, 36)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %d\n%H:%M UTC"))
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax1_r.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="upper left")

    x_t = np.arange(len(df_iv_term))
    w = 0.36
    ax2.bar(x_t - w/2, df_iv_term["atm_iv_24h_prior_pct"], width=w, color=SLATE, alpha=0.75, label="ATM IV — 24H Prior (%)")
    ax2.bar(x_t + w/2, df_iv_term["atm_iv_dec04_pct"], width=w, color=NAVY, alpha=0.92, label="ATM IV — Dec 4, 2026 06:10 UTC (%)")
    ax2_r = ax2.twinx()
    ax2_r.plot(x_t, df_iv_term["put_skew_25d_dec04_pct"], color=CRIMSON, marker="D", lw=2.0, label="25d Put-Call Skew — Dec 4 (Vol Pts, Right Axis)")
    ax2.set_xticks(x_t)
    ax2.set_xticklabels(df_iv_term["expiry"], rotation=10, ha="right")
    ax2.set_ylabel("At-The-Money Implied Vol (%)")
    ax2_r.set_ylabel("25d Put-Call Skew (Vol Pts)", color=CRIMSON)
    ax2.set_ylim(0, 122)
    ax2_r.set_ylim(0, 88)
    ax2.set_title("Panel B: Deribit IV & 25d Skew Term Structure (Dec 4, 06:10 UTC) — Severe Backwardation (1D IV 106.2%, Skew +77.3)", loc="left", color=NAVY)
    l1, lb1 = ax2.get_legend_handles_labels()
    l2, lb2 = ax2_r.get_legend_handles_labels()
    ax2.legend(l1 + l2, lb1 + lb2, loc="upper right")

    _add_footer(
        fig,
        "Sources: Deribit DVOL Index, Pandabull Deribit IV Surface Snapshot (2026-12-04 06:10 UTC), Glassnode, BasisCharts. "
        "Realized vol computed from 24h rolling 1H log returns (peak unclipped 24h RV reached ~198% during Wave 2)."
    )
    p9 = out_path / "volatility_analysis.png"
    fig.savefig(p9, dpi=300)
    plt.close(fig)
    generated.append(p9)

    # -------------------------------------------------------------------------
    # CHART 10: DXY & Cross-Asset Performance Comparison vs BTC
    # File: macro_comparison.png
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.2, 7.4), sharex=True, gridspec_kw={"height_ratios": [1.1, 1.25]})
    fig.subplots_adjust(hspace=0.22, top=0.89, bottom=0.11, left=0.08, right=0.92)
    fig.suptitle(
        "Figure 10: Cross-Asset & U.S. Dollar Index (DXY) Comparison (Indexed Nov 30, 2026 = 100)",
        fontsize=12.4, fontweight="bold", color=NAVY, y=0.96
    )

    ax1.plot(df_macro["date"], df_macro["btc_spot_usd"], color=NAVY, marker="o", lw=2.2, label="Bitcoin Spot Close (USD, Left Axis)")
    ax1_r = ax1.twinx()
    ax1_r.plot(df_macro["date"], df_macro["dxy"], color=CRIMSON, marker="s", lw=1.9, ls="--", label="U.S. Dollar Index (DXY, Right Axis)")
    ax1.annotate("Dec 4: DXY Touches 21M High (105.31)\nThen Slips to 104.94 on -6K NFP,\nYet BTC Crashes -13.9% Anyway!",
                 xy=(pd.Timestamp("2026-12-04"), 45500), xytext=(-225, 18),
                 textcoords="offset points", fontsize=7.9, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=CRIMSON),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON))
    ax1.set_ylabel("BTC Price (USD)", color=NAVY)
    ax1_r.set_ylabel("DXY Index", color=CRIMSON)
    ax1.yaxis.set_major_formatter(FuncFormatter(_fmt_usd_k))
    ax1_r.set_ylim(104.1, 105.4)
    ax1.set_title("Panel A: Bitcoin vs. DXY — Dollar Strength Pressured Nov, But Dec 4 BTC Plunge Ignored DXY Pullback", loc="left", color=NAVY)
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax1_r.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="lower left")

    ax2.plot(df_macro["date"], df_macro["gold_usd_idx"], color=GOLD, marker="^", lw=2.1, label="Gold Futures (+5.01% to $3,820.10 — True Quantum/Rate Hedge)")
    ax2.plot(df_macro["date"], df_macro["sp500_idx"], color=EMERALD, marker="o", lw=1.8, label="S&P 500 (-0.65% Week; +0.06% on Dec 3)")
    ax2.plot(df_macro["date"], df_macro["nasdaq_100_idx"], color=SLATE, marker="d", lw=1.8, ls="--", label="Nasdaq-100 (-0.63% Week; -2.59% on Dec 4 AI/NVDA Rout)")
    ax2.plot(df_macro["date"], df_macro["btc_spot_usd_idx"], color=CRIMSON, marker="s", lw=2.3, label="Bitcoin (-26.74% to Dec 5 Morning)")
    ax2.axhline(100, color=CHARCOAL, lw=0.8, ls=":")
    ax2.annotate("Dec 3 Divergence:\nNasdaq +0.34% & Cyber Stocks +13%\nWhile BTC Plunges -10.2%",
                 xy=(pd.Timestamp("2026-12-03"), 88.66), xytext=(-170, -28),
                 textcoords="offset points", fontsize=7.9, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=NAVY), arrowprops=dict(arrowstyle="->", color=NAVY))

    ax2.set_ylabel("Rebased Index (Nov 30, 2026 = 100)")
    ax2.set_ylim(68, 109)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d, %Y"))
    ax2.set_title("Panel B: Synchronized Multi-Asset Performance (Nov 30 = 100; TradFi Flat/Mixed vs. Severe Crypto Decoupling)", loc="left", color=NAVY)
    ax2.legend(loc="lower left", ncol=2, fontsize=8.0)

    _add_footer(
        fig,
        "Sources: Reuters, Goodman Macro, Globicus, FRED, Binance (Daily closes Nov 27 - Dec 4, 2026; Dec 5 shows Saturday 03:15 UTC BTC vs Friday TradFi settlement)."
    )
    p10 = out_path / "macro_comparison.png"
    fig.savefig(p10, dpi=300)
    plt.close(fig)
    generated.append(p10)

    # -------------------------------------------------------------------------
    # CHART 11: U.S. Treasury Yields (2Y, 10Y, 10Y TIPS Real) & BTC Comparison
    # File: treasury_yields_btc_comparison.png
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.2, 7.3), sharex=True, gridspec_kw={"height_ratios": [1.2, 1.0]})
    fig.subplots_adjust(hspace=0.22, top=0.89, bottom=0.11, left=0.08, right=0.92)
    fig.suptitle(
        "Figure 11: U.S. Treasury Yields (2Y & 10Y), Fed Rate-Hike Repricing & Bitcoin Decoupling",
        fontsize=12.4, fontweight="bold", color=NAVY, y=0.96
    )

    ax1.plot(df_macro["date"], df_macro["ust_10y_pct"], color=CRIMSON, marker="o", lw=2.1, label="U.S. 10-Year Nominal Yield (%) — Breached 5.05% Dec 1")
    ax1.plot(df_macro["date"], df_macro["ust_2y_pct"], color=GOLD, marker="s", lw=1.9, ls="--", label="U.S. 2-Year Yield (%) — Pricing Dec 9 25bp Fed Hike (~95%)")
    ax1_r = ax1.twinx()
    ax1_r.plot(df_macro["date"], df_macro["btc_spot_usd"], color=NAVY, marker="^", lw=2.1, label="Bitcoin Spot Price (USD, Right Axis)")

    ax1.annotate("Dec 1: 10Y Jumps +12 bps to 5.06%\n(Squeezes CME Cash-and-Carry Basis)",
                 xy=(pd.Timestamp("2026-12-01"), 5.06), xytext=(-145, -34),
                 textcoords="offset points", fontsize=7.8, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=CRIMSON),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON))
    ax1.annotate("Dec 4: -6K NFP Drops 10Y & 2Y by -7 bps\n(5.08%->5.01%; 2027 Hikes Trimmed 3->2),\nYet BTC Accelerates Downward",
                 xy=(pd.Timestamp("2026-12-04"), 5.01), xytext=(-215, 12),
                 textcoords="offset points", fontsize=7.8, fontweight="bold", bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=NAVY),
                 arrowprops=dict(arrowstyle="->", color=NAVY))

    ax1.set_ylabel("Treasury Yield (%)", color=CHARCOAL)
    ax1_r.set_ylabel("BTC Price (USD)", color=NAVY)
    ax1_r.yaxis.set_major_formatter(FuncFormatter(_fmt_usd_k))
    ax1.set_ylim(4.60, 5.22)
    ax1_r.set_ylim(42000, 62500)
    ax1.set_title("Panel A: U.S. 2Y & 10Y Constant-Maturity Treasury Yields vs. Bitcoin Price", loc="left", color=NAVY)
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax1_r.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="lower left", fontsize=7.9)

    ax2.plot(df_macro["date"], df_macro["mstr_usd"], color=NAVY, marker="o", lw=2.0, label="Strategy Inc. (MSTR) Share Price (USD, Left Axis; mNAV ~0.67x-0.85x)")
    ax2_r = ax2.twinx()
    ax2_r.plot(df_macro["date"], df_macro["vix"], color=EMERALD, marker="d", lw=1.8, ls="--", label="CBOE S&P 500 Volatility Index (VIX, Right Axis)")
    ax2.set_ylabel("MSTR Share Price (USD)", color=NAVY)
    ax2_r.set_ylabel("CBOE VIX", color=EMERALD)
    ax2.set_ylim(58, 94)
    ax2_r.set_ylim(15, 27)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d, %Y"))
    ax2.set_title("Panel B: Corporate BTC Proxy (MSTR -24.3% Week) vs. Contained Equity VIX (21.67 vs. Nov 20 Peak 35.89)", loc="left", color=NAVY)
    l1, lb1 = ax2.get_legend_handles_labels()
    l2, lb2 = ax2_r.get_legend_handles_labels()
    ax2.legend(l1 + l2, lb1 + lb2, loc="lower left")

    _add_footer(
        fig,
        "Sources: Federal Reserve H.15 / FRED (DGS10, DGS2), U.S. Treasury End-of-Day Yield Curve (10Y TIPS Real Yield 2.95%->2.90% Dec 4), "
        "CME FedWatch, Nasdaq (MSTR), CBOE VIX."
    )
    p11 = out_path / "treasury_yields_btc_comparison.png"
    fig.savefig(p11, dpi=300)
    plt.close(fig)
    generated.append(p11)

    # -------------------------------------------------------------------------
    # CHART 12: Multi-Factor Market Stress Dashboard (6-Panel Composite)
    # File: multifactor_stress_dashboard.png
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(3, 2, figsize=(13.5, 9.5), sharex=True)
    fig.subplots_adjust(hspace=0.28, wspace=0.18, top=0.90, bottom=0.10, left=0.07, right=0.97)
    fig.suptitle(
        "Figure 12: Institutional Multi-Factor Market Stress Dashboard (Synchronized 1H, Nov 28 - Dec 5, 2026)",
        fontsize=12.8, fontweight="bold", color=NAVY, y=0.965
    )

    s_oi = (df_1h["binance_perp_oi_btc"] - 98800) / (124239 - 98800)
    s_gex = (-df_1h["net_gex_m"] - 14.0) / (52.6 - 14.0)
    s_iv = (df_1h["dvol"] - 45.6) / (95.6 - 45.6)
    s_depth = (65.0 - df_1h["orderbook_depth_1pct_m"]) / (65.0 - 16.5)
    composite_stress = np.clip(25 * s_oi + 25 * s_gex + 25 * s_iv + 25 * s_depth, 0, 100)

    axes[0, 0].plot(df_1h.index, df_1h["spot_close"], color=NAVY, lw=1.9)
    axes[0, 0].axhline(50000, color=CRIMSON, lw=0.9, ls="--")
    axes[0, 0].set_title("1. BTCUSDT Spot Price & $50K Put Wall (USD)", loc="left", fontsize=10, color=NAVY)
    axes[0, 0].yaxis.set_major_formatter(FuncFormatter(_fmt_usd_k))

    axes[0, 1].plot(df_1h.index, df_1h["binance_perp_oi_btc"] / 1000.0, color=CRIMSON, lw=1.9)
    axes[0, 1].axhline(115, color=GOLD, lw=0.9, ls="--")
    axes[0, 1].set_title("2. Binance Perp Open Interest ('000 BTC — Leverage Fuel)", loc="left", fontsize=10, color=NAVY)

    axes[1, 0].plot(df_1h.index, df_1h["net_gex_m"], color=CRIMSON, lw=1.9)
    axes[1, 0].fill_between(df_1h.index, df_1h["net_gex_m"], -35, where=(df_1h["net_gex_m"] < -35), color=CRIMSON, alpha=0.2)
    axes[1, 0].axhline(-35, color=GOLD, lw=0.9, ls="--")
    axes[1, 0].set_title("3. Dealer Net GEX ($M / 1% Move — Model-Derived)", loc="left", fontsize=10, color=NAVY)

    axes[1, 1].plot(df_1h.index, df_1h["dvol"], color=NAVY, lw=1.9, label="DVOL")
    axes[1, 1].plot(df_1h.index, df_1h["put_skew_25d_pct"] * 2.5, color=GOLD, lw=1.4, ls="--", label="25d Skew x 2.5")
    axes[1, 1].axhline(80, color=CRIMSON, lw=0.9, ls=":")
    axes[1, 1].set_title("4. Deribit DVOL (%) & Scaled 25d Put Skew", loc="left", fontsize=10, color=NAVY)
    axes[1, 1].legend(loc="upper left", fontsize=7.5)

    axes[2, 0].plot(df_1h.index, df_1h["orderbook_depth_1pct_m"], color=EMERALD, lw=1.8)
    axes[2, 0].axhline(35, color=CRIMSON, lw=0.9, ls="--")
    axes[2, 0].set_title("5. Visible +/-1% Order-Book Depth ($M — Liquidity Buffer)", loc="left", fontsize=10, color=NAVY)
    axes[2, 0].xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))

    axes[2, 1].plot(df_1h.index, composite_stress, color=CRIMSON, lw=2.1)
    axes[2, 1].fill_between(df_1h.index, composite_stress, 70, where=(composite_stress >= 70), color=CRIMSON, alpha=0.25, label="Extreme Cascade Zone (>=70)")
    axes[2, 1].axhspan(45, 70, color=GOLD, alpha=0.10, label="Elevated Fragility (45-70)")
    axes[2, 1].set_ylim(0, 105)
    axes[2, 1].set_title("6. Composite Microstructure Fragility Index (0-100, Experimental)", loc="left", fontsize=10, color=NAVY)
    axes[2, 1].xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    axes[2, 1].legend(loc="upper left", fontsize=7.5)

    _add_footer(
        fig,
        "Sources: Synchronized 1H reconstruction combining Binance, Deribit, CoinGlass, and Kaiko benchmarks (2026-11-28 to 2026-12-05 04:00 UTC / 11:00 WIB). "
        "Panel 6 Composite Fragility Index weights Coin OI Divergence, Negative GEX, DVOL, and Depth Thinning equally (25% each; labeled experimental)."
    )
    p12 = out_path / "multifactor_stress_dashboard.png"
    fig.savefig(p12, dpi=300)
    plt.close(fig)
    generated.append(p12)

    return generated
