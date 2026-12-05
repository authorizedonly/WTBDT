"""Unit and integrity tests for the Bitcoin crash forensic investigation."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.event_timeline import get_event_timeline_df, get_causal_matrix_df, utc_to_wib_str
from src.price_analysis import (
    get_verified_crash_metrics,
    get_cross_venue_low_comparison_df,
    build_hourly_market_reconstruction,
    build_late_friday_5m_cascade_df,
)
from src.spot_flow_analysis import get_daily_etf_flows_df, get_dec03_fund_level_breakdown_df, get_spot_and_onchain_evidence_df
from src.derivatives_analysis import evaluate_multitimeframe_derivatives, get_price_oi_regime_taxonomy_df
from src.liquidation_analysis import get_liquidation_venue_and_asset_breakdown
from src.options_gex_analysis import bs_gamma, get_strike_level_gex_profile_dec04, get_volatility_and_skew_term_structure_dec04
from src.macro_analysis import get_daily_macro_cross_asset_df, get_historical_crash_comparisons_df
from src.statistical_tests import (
    run_hourly_microstructure_regressions,
    get_counterfactual_removal_matrix_df,
    get_conditional_scenarios_df,
    get_review_audits,
    get_bibliography_list,
)
from src.report_content import full_sections, headline_findings


ROOT = Path(__file__).resolve().parents[1]


def test_timezone_conversion_utc_to_wib():
    assert utc_to_wib_str("2026-12-04 23:05") == "2026-12-05 06:05 WIB"
    assert utc_to_wib_str("2026-12-03 03:18") == "2026-12-03 10:18 WIB"


def test_crash_metrics_and_cross_venue_spread():
    m = get_verified_crash_metrics()
    assert m["wave2_terminal_intraday_lows_dec04"]["binance_perp_low_usd"] == 41689.50
    assert m["wave2_terminal_intraday_lows_dec04"]["binance_spot_low_usd"] == 42000.00
    assert m["wave2_terminal_intraday_lows_dec04"]["perp_spot_trough_spread_usd"] == -310.50
    assert m["percentage_declines"]["peak_to_perp_trough_pct"] == pytest.approx(-32.21, abs=0.01)
    assert m["percentage_declines"]["peak_to_spot_trough_pct"] == pytest.approx(-31.71, abs=0.01)
    assert m["percentage_declines"]["ath_to_perp_trough_pct"] == pytest.approx(-66.97, abs=0.01)
    v = get_cross_venue_low_comparison_df()
    assert len(v) == 5
    assert v["wave2_low_dec04_usd"].min() == 41666.00


def test_hourly_reconstruction_index_and_checkpoints():
    df = build_hourly_market_reconstruction()
    assert len(df) == 173
    assert df.index.is_monotonic_increasing
    assert str(df.index.tz) == "UTC"
    assert df.index.min() == pd.Timestamp("2026-11-28 00:00", tz="UTC")
    assert df.index.max() == pd.Timestamp("2026-12-05 04:00", tz="UTC")
    assert int(df["is_verified_checkpoint"].sum()) >= 30
    assert np.isfinite(df[["spot_close", "perp_close", "binance_perp_oi_btc", "dvol"]]).all().all()
    assert df.loc[pd.Timestamp("2026-12-04 23:00", tz="UTC"), "spot_close"] == 45500.00
    assert df.loc[pd.Timestamp("2026-12-04 23:00", tz="UTC"), "spot_low"] == 42000.00
    assert df.loc[pd.Timestamp("2026-12-04 23:00", tz="UTC"), "perp_low"] == 41689.50
    assert df["timestamp_utc"].iloc[-1].endswith("UTC")
    assert df["timestamp_wib"].iloc[-1] == "2026-12-05 11:00 WIB"


def test_native_btc_oi_build_and_terminal_purge():
    df = build_hourly_market_reconstruction()
    start = df.loc[pd.Timestamp("2026-12-03 00:00", tz="UTC"), "binance_perp_oi_btc"]
    peak = df.loc[pd.Timestamp("2026-12-04 18:00", tz="UTC"), "binance_perp_oi_btc"]
    assert (start, peak) == (102130, 124239)
    assert (peak / start - 1) * 100 == pytest.approx(21.65, abs=0.1)
    cascade = build_late_friday_5m_cascade_df()
    oi_start = cascade.loc[cascade["time_utc"] == "2026-12-04 22:30", "binance_perp_oi_btc"].iloc[0]
    oi_end = cascade.loc[cascade["time_utc"] == "2026-12-04 23:20", "binance_perp_oi_btc"].iloc[0]
    assert oi_start - oi_end == 7927
    assert (oi_end / oi_start - 1) * 100 == pytest.approx(-6.50, abs=0.02)


def test_five_minute_cascade_extremes_and_rebound():
    df = build_late_friday_5m_cascade_df()
    low_bar = df.loc[df["time_utc"] == "2026-12-04 23:05"].iloc[0]
    assert low_bar["spot_low"] == 42000.0
    assert low_bar["perp_low"] == 41689.5
    assert low_bar["spot_close"] == 42964.16
    assert low_bar["perp_vs_spot_low_spread_usd"] == -310.5
    rebound = df.loc[df["time_utc"] == "2026-12-04 23:20", "spot_close"].iloc[0]
    assert rebound == 45250.0
    assert len(df) == 17


def test_etf_flows_monthly_total_and_december_inflection():
    df = get_daily_etf_flows_df()
    nov = df.loc[df["date"].dt.month == 11, "total_net_flow_m"]
    assert len(df) == 24
    assert nov.sum() == pytest.approx(-6180.6, abs=0.2)
    dec2 = df.loc[df["date"] == "2026-12-02", "total_net_flow_m"].iloc[0]
    dec3 = df.loc[df["date"] == "2026-12-03", "total_net_flow_m"].iloc[0]
    assert dec2 == pytest.approx(190.2)
    assert dec3 == pytest.approx(-715.6)
    dec4_note = df.loc[df["date"] == "2026-12-04", "verification_note"].iloc[0]
    assert "Provisional" in dec4_note
    funds = get_dec03_fund_level_breakdown_df()
    assert funds["net_flow_usd_m"].sum() == pytest.approx(-715.6, abs=0.01)
    assert funds.loc[funds["ticker"] == "MSBT", "net_flow_usd_m"].iloc[0] > 0


def test_event_and_causal_coverage():
    events = get_event_timeline_df()
    causes = get_causal_matrix_df()
    assert len(events) == 20
    assert events["event_id"].is_unique
    assert events["event_id"].iloc[0] == "E01"
    assert events["event_id"].iloc[-1] == "E20"
    assert len(causes) == 8
    assert set(causes["assessment"].str.contains("SUPPORTED")) == {True}
    assert "WEAKLY SUPPORTED" in " ".join(causes["assessment"])


def test_derivatives_multitimeframe_coverage():
    df = evaluate_multitimeframe_derivatives()
    assert len(df) == 6
    assert any("5M" in x for x in df["timeframe"])
    assert any("15M" in x for x in df["timeframe"])
    assert sum("1H" in x for x in df["timeframe"]) == 1
    assert sum(x.startswith("4H") for x in df["timeframe"]) == 1
    assert sum("24H" in x for x in df["timeframe"]) == 2
    tax = get_price_oi_regime_taxonomy_df()
    assert len(tax) == 3
    assert any("valuation illusion" in x.lower() for x in tax["actual_dec_2026_reality"])


def test_liquidation_totals_and_venue_reconciliation():
    out = get_liquidation_venue_and_asset_breakdown()
    waves = out["by_wave"]
    wave2 = waves.loc[waves["episode"].str.contains("Wave 2")].iloc[0]
    assert wave2["total_crypto_liq_m"] == pytest.approx(3790.0)
    assert wave2["long_liq_m"] + wave2["short_liq_m"] == pytest.approx(wave2["total_crypto_liq_m"], abs=0.02)
    assert wave2["long_share_pct"] == pytest.approx(86.12, abs=0.02)
    venues = out["by_venue_wave2"]
    assert venues["liq_24h_usd_m"].sum() == pytest.approx(3790.0)
    assert venues["market_share_pct"].sum() == pytest.approx(100.0)


def test_black_scholes_gamma_and_gex_profile():
    gamma = bs_gamma(50000, 50000, 30 / 365, 0.80)
    assert gamma > 0
    assert bs_gamma(50000, 50000, 0, 0.80) == 0
    gex = get_strike_level_gex_profile_dec04()
    assert len(gex) == 14
    assert gex["net_gex_m"].sum() == pytest.approx(-47.2)
    put_50 = gex.loc[gex["strike_usd"] == 50000, "net_gex_m"].iloc[0]
    assert put_50 == -16.6
    iv = get_volatility_and_skew_term_structure_dec04()
    assert iv["atm_iv_dec04_pct"].iloc[0] == 106.24
    assert (iv["dte_days"].diff().dropna() > 0).all()


def test_macro_rows_and_historical_coverage():
    macro = get_daily_macro_cross_asset_df()
    assert len(macro) == 7
    dec3 = macro.loc[macro["date"] == "2026-12-03"].iloc[0]
    dec4 = macro.loc[macro["date"] == "2026-12-04"].iloc[0]
    assert dec4["ust_10y_pct"] == pytest.approx(dec3["ust_10y_pct"] - 0.07)
    assert dec4["ust_2y_pct"] == pytest.approx(dec3["ust_2y_pct"] - 0.07)
    assert dec4["gold_usd"] > dec3["gold_usd"]
    hist = get_historical_crash_comparisons_df()
    assert len(hist) == 7
    assert any("FTX" in x for x in hist["episode"])


def test_statistical_diagnostics_and_review_frameworks():
    stats_df = run_hourly_microstructure_regressions()
    assert len(stats_df) == 6
    assert set(stats_df["test_id"]) == {"M1", "M2", "M3", "M4", "M5", "M6"}
    assert stats_df["pearson_r"].abs().max() <= 1.0
    assert (stats_df["r_squared"] >= 0).all() and (stats_df["r_squared"] <= 1).all()
    assert len(get_counterfactual_removal_matrix_df()) == 5
    assert len(get_conditional_scenarios_df()) == 4
    audits = get_review_audits()
    assert len(audits["review_a"]) == 5
    assert len(audits["review_b"]) == 4
    assert len(get_bibliography_list()) == 28


def test_report_has_25_sections_and_twelve_unique_figures():
    sections = full_sections()
    assert len(sections) == 25
    assert [s["number"] for s in sections] == list(range(1, 26))
    assert len(headline_findings()) == 8
    charts = [s["chart"] for s in sections if s.get("chart")]
    assert len(set(charts)) == 12


def test_all_source_modules_importable():
    modules = [
        "src.event_timeline", "src.price_analysis", "src.spot_flow_analysis",
        "src.derivatives_analysis", "src.liquidation_analysis", "src.options_gex_analysis",
        "src.macro_analysis", "src.statistical_tests", "src.visualization",
        "src.data_exporter", "src.report_content", "src.report_builder",
    ]
    for module in modules:
        assert __import__(module)


def test_paragraph_markup_is_rendered_not_exposed():
    from src.report_builder import _p, _styles
    style = _styles()["body"]
    assert "<b>" not in _p("<b>Bold</b>", style).getPlainText()
    assert "<br/>" not in _p("First<br/>Second", style).getPlainText()
    assert _p("Built *after* the release", style).getPlainText() == "Built after the release"
    assert _p("2 < 3 and 5 > 4", style).getPlainText() == "2 < 3 and 5 > 4"


def test_bibliography_refutation_authors_are_consistent():
    refs = get_bibliography_list()
    ref11 = next(r["citation"] for r in refs if r["id"] == 11)
    assert "Will DePue" in " ".join(r["citation"] for r in refs) or "DePue, Will" in ref11
    assert "Dan Roberts" in " ".join(r["citation"] for r in refs) or "Roberts, Dan" in ref11
    assert "Wang,ihan" not in " ".join(r["citation"] for r in refs)


def test_twelve_chart_artifacts_are_300dpi_and_nonempty():
    from PIL import Image
    chart_dir = ROOT / "outputs" / "charts"
    expected = {
        "btc_price_timeline.png", "price_vs_spot_volume.png", "spot_flow_analysis.png",
        "etf_flow_timeline.png", "open_interest_analysis.png", "funding_analysis.png",
        "liquidation_analysis.png", "gex_analysis.png", "volatility_analysis.png",
        "macro_comparison.png", "treasury_yields_btc_comparison.png",
        "multifactor_stress_dashboard.png",
    }
    actual = {p.name for p in chart_dir.glob("*.png")}
    assert expected <= actual
    for name in expected:
        path = chart_dir / name
        assert path.stat().st_size > 300_000
        with Image.open(path) as im:
            assert min(im.size) >= 1900
            assert abs(im.info["dpi"][0] - 300) < 0.1


def test_final_pdf_artifacts_are_navigable_and_clean():
    import pymupdf
    report_dir = ROOT / "outputs" / "reports"
    full_path = report_dir / "BTC_Market_Crash_Forensic_Investigation.pdf"
    exec_path = report_dir / "BTC_Market_Crash_Executive_Summary.pdf"
    if not full_path.exists() or not exec_path.exists():
        pytest.skip("Run main.py to build PDF artifacts first")
    full = pymupdf.open(full_path)
    exec_doc = pymupdf.open(exec_path)
    assert len(full) >= 60
    assert len(exec_doc) >= 10
    assert len(full.get_toc()) >= 35
    assert full.metadata["author"] == "Quantitative Market Research"
    assert exec_doc.metadata["author"] == "Quantitative Market Research"
    chart_pages = 0
    for doc in (full, exec_doc):
        all_text = []
        for page in doc:
            text = page.get_text()
            all_text.append(text)
            if page.get_images(full=True):
                chart_pages += 1
            assert "<br/>" not in text
            assert "<b>" not in text
            assert "*after*" not in text
            assert "*during*" not in text
        joined = "\n".join(all_text)
        assert "BITCOIN" in joined and "MARKET CRASH" in joined
        assert "Quantitative Market Research" in joined
    assert chart_pages >= 17
