"""
Author: hugo2046 shen.lan123@gmail.com
Date: 2024-01-08 14:52:22
LastEditors: hugo2046 shen.lan123@gmail.com
LastEditTime: 2024-01-08 15:04:29
FilePath: 
Description: 
"""
from typing import Dict, List, Tuple,Union

import numpy as np
import pandas as pd
import streamlit as st
from analyzer.streamlit_analyze import FactorAnalyzer
from data_service import Loader

from ..factor_flow.factor_report import fetch_factor_data
from ..factor_flow.factor_select import factor_selector
from .utils import get_factor_board, merge_table

if "alphalens_params" not in st.session_state:
    st.session_state["alphalens_params"] = {}


def show_board(analyze_dict: Dict,sel_period:Union[int,str]) -> None:
    def style_negative(v):
        return np.where(v.values > 0, "color:red;", "color:green;")

    # 画时序
    board: pd.DataFrame = get_factor_board(analyze_dict).reset_index()

    if sel_period == "All":
        # 按FactorName分组，然后在每个FactorName组内按Period数字部分排序
        def sort_periods(x):
            import re
            match = re.search(r"(\d+)", str(x))
            return int(match.group()) if match else 0
        
        try:
            # 先获取所有因子名和周期
            factor_names = board['FactorName'].unique()
            periods = board['Period'].unique()
            sorted_periods = sorted(periods, key=sort_periods)
            
            # 创建排序后的DataFrame
            sorted_rows = []
            for factor_name in factor_names:
                for period in sorted_periods:
                    period_data = board[(board['FactorName'] == factor_name) & (board['Period'] == period)]
                    if not period_data.empty:
                        sorted_rows.append(period_data)
            
            if sorted_rows:
                query_board = pd.concat(sorted_rows, ignore_index=True)
            else:
                query_board = board
                
        except (TypeError, KeyError):
            # 如果排序失败，使用原始数据
            query_board = board
    else:
        query_board: pd.DataFrame = board.query(f"Period == '{sel_period}'")

    subset: List[str] = [
        "AnnualVolatility",
        "CumReturn",
        "AnnualReturn",
        "MaxDrawdown",
        "SharpeRatio",
        "MinimumQuantileAverageReturn",
        "MaximumQuantileAverageReturn",
        "IR",
        "IC Mean",
    ]
    column_config = {
        "CumulativeReturnsVeiws": st.column_config.LineChartColumn(
            "CumulativeReturnsVeiws"
        ),
        "TopDownCumulativeReturnsVeiws": st.column_config.LineChartColumn(
            "TopDownCumulativeReturnsVeiws"
        ),
        "CumulativeInformationCoefficient": st.column_config.LineChartColumn(
            "CumulativeInformationCoefficient"
        ),
    }
    st.markdown("**因子看板**")
    st.dataframe(
        query_board.style.apply(style_negative, subset=subset[:-2])
        .format("{:.3%}", subset=subset[:-2])
        .format("{:.3}", subset=subset[-2:]),
        column_config=column_config,
        hide_index=True,
    )


def show_table(analyze_dict: Dict,sel_period:Union[str,int]) -> None:
    # 画table
    tables_names: Tuple = {
        "plot_returns_table": "因子收益表",
        "plot_tstats_table": "T统计量表",
        "plot_information_table": "信息比率(IC)相关表",
    }

    dfs: Dict = {}
    for table_method, table_name in tables_names.items():
        for k, factor_analyze in analyze_dict.items():
            dfs[k] = getattr(factor_analyze, table_method)(make_pretty=False)

        all_factor_frame: pd.DataFrame = merge_table(dfs, sel_period)
        all_factor_frame: pd.DataFrame = all_factor_frame.stack(level=0)
        all_factor_frame.index.names = ["Metric", "Period"]
        
        if sel_period == "All":
            # All情况：先按Metric分组，然后在每个Metric组内按Period数字部分排序
            def sort_periods(x):
                import re
                match = re.search(r"(\d+)", str(x))
                return int(match.group()) if match else 0
            
            try:
                # 获取所有Metric和Period
                metrics = all_factor_frame.index.get_level_values('Metric').unique()
                periods = all_factor_frame.index.get_level_values('Period').unique()
                sorted_periods = sorted(periods, key=sort_periods)
                
                # 创建新的MultiIndex，确保Metric分组，Period在组内排序
                new_index = pd.MultiIndex.from_product(
                    [metrics, sorted_periods], 
                    names=['Metric', 'Period']
                )
                
                # 重新索引DataFrame
                query_board = all_factor_frame.reindex(new_index)
                
            except (TypeError, KeyError):
                # 如果排序失败，使用原始数据
                query_board = all_factor_frame
        else:
            # 单个Period情况：直接过滤
            query_board: pd.DataFrame = all_factor_frame.query(f"Period == '{sel_period}'")
        
        # 将MultiIndex转换为普通列，以便隐藏index时保留Metric和Period信息
        query_board = query_board.reset_index()

        st.markdown(f"**{table_name}**")

        if query_board.shape[1] > 0:
            # st.markdown(
            #     highlight_by_group(all_factor_frame).to_html(), unsafe_allow_html=True
            # )

            st.dataframe(
                query_board.style.background_gradient(
                    cmap="RdYlGn_r", axis=1
                ).format(precision=3),
                hide_index=True,
            )
        else:
            st.dataframe(query_board.style.format(precision=3), hide_index=True)


def mult_factor_report(loader: Loader) -> FactorAnalyzer:
    if (
        st.session_state.get("alphalens_params", None) is None
        or st.session_state["alphalens_params"].get("factor_name", None) is None
    ):
        st.warning("请先选择因子!", icon="🚨")
        st.stop()

    # 调试信息
    selected_factors = st.session_state["alphalens_params"].get("factor_name", [])
    st.info(f"正在分析的因子: {selected_factors}")

    status_placeholder = st.empty()

    with status_placeholder.status("因子分析中...", expanded=False) as status:
        analyze_dict: Dict = fetch_factor_data(loader, True)
        status.update(label="分析完毕!", state="complete", expanded=True)
        

    status_placeholder.empty()
    st.toast("分析完毕!", icon="🎉")
    
    # 调试信息
    st.success(f"完成分析，共分析了 {len(analyze_dict)} 个因子")
    
    board: pd.DataFrame = get_factor_board(analyze_dict).reset_index()
    period: List[str] = board["Period"].unique().tolist()
    
    # 调试信息
    st.write(f"可用周期: {period}")

    sel_period: str = st.selectbox(
        "选择所需查看的周期", ["All"] + period, index=1, key="SelBoradPeriod"
    )

    show_board(analyze_dict,sel_period)
    show_table(analyze_dict,sel_period)
    


def main(params: Dict):
    factor_selector(params["factor_names"])
    mult_factor_report(params["loader"])
