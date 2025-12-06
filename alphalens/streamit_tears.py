from typing import List, Dict

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from alphalens import performance as perf
from alphalens import utils

from . import plotly_plotting as plotting


def plotting_by_streamlit(figs: go.Figure, use_container_width: bool = True, key_prefix: str = "alphalens_chart"):
    import hashlib
    import json
    
    if not isinstance(figs, (list, tuple)):
        figs: List[go.Figure] = [figs]
    
    for i, fig in enumerate(figs):
        # 生成唯一key，基于图表内容和配置
        fig_data = {
            'data': fig.data if hasattr(fig, 'data') else [],
            'layout': fig.layout if hasattr(fig, 'layout') else {},
            'config': fig.config if hasattr(fig, 'config') else {}
        }
        fig_hash = hashlib.md5(json.dumps(fig_data, sort_keys=True, default=str).encode()).hexdigest()[:8]
        unique_key = f"{key_prefix}_{fig_hash}_{i}"
        
        st.plotly_chart(fig, use_container_width=use_container_width, key=unique_key)


def create_full_tear_sheet(
    factor_data,
    long_short=True,
    group_neutral=False,
):
    tab1, tab2, tab3 = st.tabs(
        ["Returns Analysis", "Information Analysis", "Turnover Analysis"]
    )

    with tab1:
        create_returns_tear_sheet(factor_data, long_short, group_neutral)
    with tab2:
        create_information_tear_sheet(factor_data, group_neutral)
    with tab3:
        create_turnover_tear_sheet(factor_data)


def create_returns_tear_sheet(
    factor_data: pd.DataFrame, long_short: bool = True, group_neutral: bool = False
):
    st.markdown("Quantiles Statistics")
    st.dataframe(plotting.plot_quantile_statistics_table(factor_data))

    factor_returns: pd.DataFrame = perf.factor_returns(
        factor_data, long_short, group_neutral
    )

    mean_quant_ret, _ = perf.mean_return_by_quantile(
        factor_data,
        by_group=False,
        demeaned=long_short,
        group_adjust=group_neutral,
    )

    mean_quant_rateret: pd.DataFrame = mean_quant_ret.apply(
        utils.rate_of_return, axis=0, base_period=mean_quant_ret.columns[0]
    )

    mean_quant_ret_bydate, std_quant_daily = perf.mean_return_by_quantile(
        factor_data,
        by_date=True,
        by_group=False,
        demeaned=long_short,
        group_adjust=group_neutral,
    )

    mean_quant_rateret_bydate: pd.DataFrame = mean_quant_ret_bydate.apply(
        utils.rate_of_return,
        axis=0,
        base_period=mean_quant_ret_bydate.columns[0],
    )

    compstd_quant_daily: pd.DataFrame = std_quant_daily.apply(
        utils.std_conversion, axis=0, base_period=std_quant_daily.columns[0]
    )

    alpha_beta: pd.DataFrame = perf.factor_alpha_beta(
        factor_data, factor_returns, long_short, group_neutral
    )

    mean_ret_spread_quant, std_spread_quant = perf.compute_mean_returns_spread(
        mean_quant_rateret_bydate,
        factor_data["factor_quantile"].max(),
        factor_data["factor_quantile"].min(),
        std_err=compstd_quant_daily,
    )

    returns_table: pd.DataFrame = plotting.plot_returns_table(
        alpha_beta, mean_quant_rateret, mean_ret_spread_quant
    )

    st.markdown("Returns Analysis")
    st.dataframe(returns_table)

    import hashlib
    import json
    
    # 为 quantile_returns_bar 图生成唯一 key
    fig1 = plotting.plot_quantile_returns_bar(
        mean_quant_rateret,
        by_group=False,
        ylim_percentiles=None,
    )
    fig1_data = {
        'data': fig1.data if hasattr(fig1, 'data') else [],
        'layout': fig1.layout if hasattr(fig1, 'layout') else {},
        'config': fig1.config if hasattr(fig1, 'config') else {}
    }
    fig1_hash = hashlib.md5(json.dumps(fig1_data, sort_keys=True, default=str).encode()).hexdigest()[:8]
    
    st.plotly_chart(
        fig1,
        use_container_width=True,
        key=f"quantile_returns_bar_{fig1_hash}"
    )

    # 为 quantile_returns_violin 图生成唯一 key
    fig2 = plotting.plot_quantile_returns_violin(
        mean_quant_rateret_bydate, ylim_percentiles=(1, 99)
    )
    fig2_data = {
        'data': fig2.data if hasattr(fig2, 'data') else [],
        'layout': fig2.layout if hasattr(fig2, 'layout') else {},
        'config': fig2.config if hasattr(fig2, 'config') else {}
    }
    fig2_hash = hashlib.md5(json.dumps(fig2_data, sort_keys=True, default=str).encode()).hexdigest()[:8]
    
    st.plotly_chart(
        fig2,
        use_container_width=True,
        key=f"quantile_returns_violin_{fig2_hash}"
    )

    trading_calendar = factor_data.index.levels[0].freq
    if trading_calendar is None:
        trading_calendar = pd.tseries.offsets.BDay()
        st.warning(
            "'freq' not set in factor_data index: assuming business day", icon="⚠️"
        )

    # Compute cumulative returns from daily simple returns, if '1D'
    # returns are provided.
    if "1D" in factor_returns:
        title = (
            "Factor Weighted "
            + ("Group Neutral " if group_neutral else "")
            + ("Long/Short " if long_short else "")
            + "Portfolio Cumulative Return (1D Period)"
        )

        # 为 cumulative_returns 图生成唯一 key
        fig3 = plotting.plot_cumulative_returns(
            factor_returns["1D"], period="1D", title=title
        )
        fig3_data = {
            'data': fig3.data if hasattr(fig3, 'data') else [],
            'layout': fig3.layout if hasattr(fig3, 'layout') else {},
            'config': fig3.config if hasattr(fig3, 'config') else {}
        }
        fig3_hash = hashlib.md5(json.dumps(fig3_data, sort_keys=True, default=str).encode()).hexdigest()[:8]
        
        st.plotly_chart(
            fig3,
            use_container_width=True,
            key=f"cumulative_returns_{fig3_hash}"
        )

        # 为 cumulative_returns_by_quantile 图生成唯一 key
        fig4 = plotting.plot_cumulative_returns_by_quantile(
            mean_quant_ret_bydate["1D"],
            period="1D",
        )
        fig4_data = {
            'data': fig4.data if hasattr(fig4, 'data') else [],
            'layout': fig4.layout if hasattr(fig4, 'layout') else {},
            'config': fig4.config if hasattr(fig4, 'config') else {}
        }
        fig4_hash = hashlib.md5(json.dumps(fig4_data, sort_keys=True, default=str).encode()).hexdigest()[:8]
        
        st.plotly_chart(
            fig4,
            use_container_width=True,
            key=f"cumulative_returns_by_quantile_{fig4_hash}"
        )

    figs: List[go.Figure] = plotting.plot_mean_quantile_returns_spread_time_series(
        mean_ret_spread_quant,
        std_err=std_spread_quant,
        bandwidth=0.5,
    )

    plotting_by_streamlit(figs, use_container_width=True)


def create_information_tear_sheet(
    factor_data: pd.DataFrame, group_neutral: bool = False
):
    ic: pd.DataFrame = perf.factor_information_coefficient(factor_data, group_neutral)

    st.markdown("Information Analysis")

    st.dataframe(plotting.plot_information_table(ic))

    figs = plotting.plot_ic_ts(ic)

    plotting_by_streamlit(plotting.plot_ic_ts(ic), use_container_width=True)

    ic_hist_figs: List[go.Figure] = plotting.plot_ic_hist(ic)
    ic_qq_figs: List[go.Figure] = plotting.plot_ic_qq(ic)

    if len(ic_hist_figs) != len(ic_qq_figs):
        raise ValueError("ic_hist_figs and ic_qq_figs must have the same length")

    fr_cols: int = len(ic.columns)

    for i in range(fr_cols):
        col1, col2 = st.columns(2)

        with col1:
            # 为 IC 直方图生成唯一 key
            ic_hist_data = {
                'data': ic_hist_figs[i].data if hasattr(ic_hist_figs[i], 'data') else [],
                'layout': ic_hist_figs[i].layout if hasattr(ic_hist_figs[i], 'layout') else {},
                'config': ic_hist_figs[i].config if hasattr(ic_hist_figs[i], 'config') else {}
            }
            ic_hist_hash = hashlib.md5(json.dumps(ic_hist_data, sort_keys=True, default=str).encode()).hexdigest()[:8]
            
            st.plotly_chart(ic_hist_figs[i], use_container_width=True, key=f"ic_hist_{ic_hist_hash}_{i}")

        with col2:
            # 为 IC QQ 图生成唯一 key
            ic_qq_data = {
                'data': ic_qq_figs[i].data if hasattr(ic_qq_figs[i], 'data') else [],
                'layout': ic_qq_figs[i].layout if hasattr(ic_qq_figs[i], 'layout') else {},
                'config': ic_qq_figs[i].config if hasattr(ic_qq_figs[i], 'config') else {}
            }
            ic_qq_hash = hashlib.md5(json.dumps(ic_qq_data, sort_keys=True, default=str).encode()).hexdigest()[:8]
            
            st.plotly_chart(ic_qq_figs[i], use_container_width=True, key=f"ic_qq_{ic_qq_hash}_{i}")

    mean_monthly_ic = perf.mean_information_coefficient(
        factor_data,
        group_adjust=group_neutral,
        by_group=False,
        by_time="M",
    )
    plotting_by_streamlit(
        plotting.plot_monthly_ic_heatmap(mean_monthly_ic),
        use_container_width=True,
    )


def create_turnover_tear_sheet(factor_data: pd.DataFrame, turnover_periods=None):
    if turnover_periods is None:
        input_periods: np.ndarray = utils.get_forward_returns_columns(
            factor_data.columns,
            require_exact_day_multiple=True,
        ).values
        turnover_periods: List[int] = utils.timedelta_strings_to_integers(input_periods)
    else:
        turnover_periods: List[int] = utils.timedelta_strings_to_integers(
            turnover_periods,
        )

    quantile_factor: pd.Series = factor_data["factor_quantile"]

    quantile_turnover: Dict = {
        p: pd.concat(
            [
                perf.quantile_turnover(quantile_factor, q, p)
                for q in quantile_factor.sort_values().unique().tolist()
            ],
            axis=1,
        )
        for p in turnover_periods
    }

    autocorrelation: pd.DataFrame = pd.concat(
        [
            perf.factor_rank_autocorrelation(factor_data, period)
            for period in turnover_periods
        ],
        axis=1,
    )

    st.markdown("Turnover Analysis")

    turnover_table, auto_corr = plotting.plot_turnover_table(
        autocorrelation, quantile_turnover
    )

    st.dataframe(
        turnover_table,
        # use_container_width=True,
    )

    st.dataframe(
        auto_corr,
        # use_container_width=True,
    )

    for period in turnover_periods:
        if quantile_turnover[period].empty:
            continue
        
        # 为换手率图生成唯一 key
        turnover_fig = plotting.plot_top_bottom_quantile_turnover(
            quantile_turnover[period], period=period
        )
        turnover_data = {
            'data': turnover_fig.data if hasattr(turnover_fig, 'data') else [],
            'layout': turnover_fig.layout if hasattr(turnover_fig, 'layout') else {},
            'config': turnover_fig.config if hasattr(turnover_fig, 'config') else {}
        }
        turnover_hash = hashlib.md5(json.dumps(turnover_data, sort_keys=True, default=str).encode()).hexdigest()[:8]
        
        st.plotly_chart(
            turnover_fig,
            use_container_width=True,
            key=f"turnover_{turnover_hash}_{period}"
        )

    for period in autocorrelation:
        if autocorrelation[period].empty:
            continue
        
        # 为自相关图生成唯一 key
        autocorr_fig = plotting.plot_factor_rank_auto_correlation(
            autocorrelation[period], period=period
        )
        autocorr_data = {
            'data': autocorr_fig.data if hasattr(autocorr_fig, 'data') else [],
            'layout': autocorr_fig.layout if hasattr(autocorr_fig, 'layout') else {},
            'config': autocorr_fig.config if hasattr(autocorr_fig, 'config') else {}
        }
        autocorr_hash = hashlib.md5(json.dumps(autocorr_data, sort_keys=True, default=str).encode()).hexdigest()[:8]
        
        st.plotly_chart(
            autocorr_fig,
            use_container_width=True,
            key=f"autocorr_{autocorr_hash}_{period}"
        )
