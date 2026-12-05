"""
Data Persistence & Structured Table Exporter (Part 17).
Exports all synchronized forensic datasets to `data/` (CSV & Parquet) and formatted tables to `outputs/tables/`.
"""

from __future__ import annotations
from pathlib import Path
import pandas as pd

from src.event_timeline import get_event_timeline_df, get_causal_matrix_df
from src.price_analysis import (
    get_verified_crash_metrics,
    get_cross_venue_low_comparison_df,
    build_hourly_market_reconstruction,
    build_late_friday_5m_cascade_df,
)
from src.spot_flow_analysis import (
    get_daily_etf_flows_df,
    get_dec03_fund_level_breakdown_df,
    get_spot_and_onchain_evidence_df,
)
from src.derivatives_analysis import (
    evaluate_multitimeframe_derivatives,
    get_price_oi_regime_taxonomy_df,
)
from src.liquidation_analysis import get_liquidation_venue_and_asset_breakdown
from src.options_gex_analysis import (
    get_strike_level_gex_profile_dec04,
    get_volatility_and_skew_term_structure_dec04,
    get_gex_regime_evolution_df,
)
from src.macro_analysis import (
    get_daily_macro_cross_asset_df,
    get_multi_window_cross_asset_returns_df,
    get_historical_crash_comparisons_df,
    get_future_stress_monitoring_framework_df,
)
from src.statistical_tests import (
    run_hourly_microstructure_regressions,
    get_counterfactual_removal_matrix_df,
    get_conditional_scenarios_df,
    get_review_audits,
)


def export_all_datasets_and_tables(
    data_dir: str | Path = "data",
    tables_dir: str | Path = "outputs/tables",
) -> dict[str, Path]:
    d_path = Path(data_dir)
    t_path = Path(tables_dir)
    d_path.mkdir(parents=True, exist_ok=True)
    t_path.mkdir(parents=True, exist_ok=True)

    exported: dict[str, Path] = {}

    # Core synchronized market time series -> data/
    df_1h = build_hourly_market_reconstruction().reset_index(drop=True)
    p_1h_csv = d_path / "btc_synchronized_1h_nov28_dec05_2026.csv"
    p_1h_pq = d_path / "btc_synchronized_1h_nov28_dec05_2026.parquet"
    df_1h.to_csv(p_1h_csv, index=False)
    df_1h.to_parquet(p_1h_pq, index=False)
    exported["sync_1h_csv"] = p_1h_csv

    df_5m = build_late_friday_5m_cascade_df()
    p_5m = d_path / "btc_dec04_5m_liquidation_cascade.csv"
    df_5m.to_csv(p_5m, index=False)
    exported["cascade_5m_csv"] = p_5m

    df_etf = get_daily_etf_flows_df()
    p_etf = d_path / "us_spot_btc_etf_daily_flows_nov_dec_2026.csv"
    df_etf.to_csv(p_etf, index=False)
    exported["etf_daily_csv"] = p_etf

    df_macro = get_daily_macro_cross_asset_df()
    p_macro = d_path / "macro_cross_asset_daily_nov27_dec05_2026.csv"
    df_macro.to_csv(p_macro, index=False)
    exported["macro_daily_csv"] = p_macro

    # Structured Analytical Tables -> outputs/tables/
    liq_dict = get_liquidation_venue_and_asset_breakdown()
    audits = get_review_audits()

    metric_rows = []
    for section, values in get_verified_crash_metrics().items():
        if isinstance(values, dict):
            for metric, value in values.items():
                metric_rows.append({"section": section, "metric": metric, "value": value})
        else:
            metric_rows.append({"section": "reference", "metric": section, "value": values})
    metrics_tidy = pd.DataFrame(metric_rows)

    tables_map: dict[str, pd.DataFrame] = {
        "01_verified_crash_summary_metrics": metrics_tidy,
        "02_cross_exchange_trough_comparison": get_cross_venue_low_comparison_df(),
        "03_chronological_event_timeline_utc_wib": get_event_timeline_df(),
        "04_causal_attribution_matrix": get_causal_matrix_df(),
        "05_dec03_spot_etf_fund_breakdown": get_dec03_fund_level_breakdown_df(),
        "06_spot_etf_onchain_evidence_matrix": get_spot_and_onchain_evidence_df(),
        "07_multitimeframe_derivatives_evaluation": evaluate_multitimeframe_derivatives(),
        "08_price_oi_regime_taxonomy": get_price_oi_regime_taxonomy_df(),
        "09_liquidation_episodes_summary": liq_dict["by_wave"],
        "10_liquidation_venue_share_wave2": liq_dict["by_venue_wave2"],
        "11_defi_collateral_liquidations": liq_dict["defi_lending"],
        "12_deribit_strike_gex_profile_dec04": get_strike_level_gex_profile_dec04(),
        "13_deribit_iv_skew_term_structure_dec04": get_volatility_and_skew_term_structure_dec04(),
        "14_options_gex_regime_evolution": get_gex_regime_evolution_df(),
        "15_multiwindow_cross_asset_returns": get_multi_window_cross_asset_returns_df(),
        "16_historical_btc_crash_benchmarking": get_historical_crash_comparisons_df(),
        "17_hourly_statistical_regression_tests": run_hourly_microstructure_regressions(),
        "18_counterfactual_factor_removal": get_counterfactual_removal_matrix_df(),
        "19_future_stress_monitoring_framework": get_future_stress_monitoring_framework_df(),
        "20_conditional_scenarios_invalidation": get_conditional_scenarios_df(),
        "21_review_a_evidence_audit": audits["review_a"],
        "22_review_b_alternative_explanations": audits["review_b"],
    }

    for name, df in tables_map.items():
        p = t_path / f"{name}.csv"
        df.to_csv(p, index=False)
        exported[name] = p

    return exported
