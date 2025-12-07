"""
Author: hugo2046 shen.lan123@gmail.com
Date: 2024-01-16 14:29:46
LastEditors: hugo2046 shen.lan123@gmail.com
LastEditTime: 2024-01-29 10:21:44
FilePath: 
Description: 
"""

import pandas as pd
import streamlit as st
from st_aggrid import AgGrid, JsCode
import streamlit_antd_components as sac  # 暂时禁用，使用原生组件替代
from ..utils import local_json_lottie

# Sparkline的tooltip渲染器
lineTooltipRenderer = JsCode(
    """
    function toolipRenderer(params) {
    const {xValue,yValue,context} = params;
    return `<div class='sparkline-tooltip' style='background-color: rgb(78,78,255); color: white; opacity: 0.7;'>
            <div class='tooltip-title'>${context.data.FactorName}</div>
            <div class='tooltip-content'>
            <div>value:${yValue.toFixed(2)}</div>
            <div>date:${xValue}</div>
            </div>`;}
    """
)

columnsTooltipRenderer = JsCode(
    """
    function toolipRenderer(params) {
    const {xValue,yValue,context} = params;
    return `<div class='sparkline-tooltip' style='background-color: rgb(78,78,255); color: white; opacity: 0.7;'>
            <div class='tooltip-title'>${context.data.FactorName}</div>
            <div class='tooltip-content'>
            <div>value:${(yValue*100).toFixed(2)}%</div>
            <div>group:${xValue}</div>
            </div>`;}
    """
)

# Sparkline的column Point of interest渲染器
columnFormatter = JsCode(
    """
    function columnFormatter(params){
        const {yValue} = params;

        return {
            // if yValue is negative, the column should be dark red, otherwise it should be purple
            fill: yValue < 0 ? 'green' : '#a90001',
            stroke: yValue < 0 ? 'green' : '#a90001'
        }
    }
    """
)

# Sparkline的line Point of interest渲染器
lineMarkerFormatter = JsCode(
    """
    function lineMarkerFormatter(params){
    const { last } = params;

    return {
        size: last ? 3 : 0,
        fill: last ? '#c24340' : '#98c36d',
        stroke: last ? '#c24340' : '#98c36d'
        }        
    }
    """
)

# 单元格格式化器
numberFormatter = JsCode(
    """
    function numberFormatter(params) {
    return params.value ? params.value.toFixed(3) : ''; 
    }
    """
)

percentageFormatter = JsCode(
    """
    function percentageFormatter(params) {
    if (params.value !== null && params.value !== undefined) {
        // 将值转换为百分数并保留两位小数
        return (params.value * 100).toFixed(2) + '%';
    } else {
        return '';
    }
    }"""
)

cellStyle = JsCode(
    """function cellStyle(params) {
    if (params.value > 0) {
        // 如果值大于0，字体颜色设为红色
        return { color: 'red' };
    } else if (params.value < 0) {
        // 如果值小于0，字体颜色设为绿色
        return { color: 'green' };
    } else {
        // 如果值等于0，使用默认样式
        return null;
    }
    }"""
)

def show_factor_board_table(table: pd.DataFrame) -> None:
    """
    用 Streamlit 原生组件替代 AG Grid
    只扁平化表头，保持英文列名和现有数值格式
    """
    
    # 重置索引，去掉索引列
    table = table.reset_index(drop=True)
    
    # 如果已经是多层索引，先扁平化
    if isinstance(table.columns, pd.MultiIndex):
        table.columns = ['_'.join(col).strip() for col in table.columns.values]
    
    # 处理重复的Annualvolatility列
    if 'Annualvolatility' in table.columns and 'AnnualVolatility' in table.columns:
        table = table.drop(columns=['Annualvolatility'])
    elif 'Annualvolatility' in table.columns:
        # 如果只有小写的，重命名为大写
        table = table.rename(columns={'Annualvolatility': 'AnnualVolatility'})
    
    # 对图表列进行数据转换 - 提取数值部分
    sparkline_columns = [
        'MeanReturnByQuantile', 
        'CumulativeReturnsVeiws', 
        'TopDownCumulativeReturnsVeiws', 
        'CumulativeInformationCoefficient'
    ]
    
    # 提取数值部分，只处理存在的列
    for col in sparkline_columns:
        if col in table.columns:
            table[col] = table[col].apply(
                lambda x: [item[1] for item in x] if isinstance(x, list) and x and isinstance(x[0], tuple) else []
            )
    
    # 定义列配置，保持英文列名
    column_config = {}
    
    # MeanReturnByQuantile 使用 BarChartColumn
    if "MeanReturnByQuantile" in table.columns:
        column_config["MeanReturnByQuantile"] = st.column_config.BarChartColumn(
            "MeanReturnByQuantile",
            width="medium",
            help="各分位数平均收益率"
        )
    
    # 为三个折线图列添加阴影效果
    if "CumulativeReturnsVeiws" in table.columns:
        column_config["CumulativeReturnsVeiws"] = st.column_config.LineChartColumn(
            "CumulativeReturnsVeiws",
            width="medium",
            help="因子的累计收益变化趋势"
        )
    if "TopDownCumulativeReturnsVeiws" in table.columns:
        column_config["TopDownCumulativeReturnsVeiws"] = st.column_config.LineChartColumn(
            "TopDownCumulativeReturnsVeiws",
            width="medium",
            help="多空组合的累计收益变化"
        )
    if "CumulativeInformationCoefficient" in table.columns:
        column_config["CumulativeInformationCoefficient"] = st.column_config.LineChartColumn(
            "CumulativeInformationCoefficient",
            width="medium",
            help="信息系数的累计变化"
        )
    
    # 使用原生 st.dataframe
    st.markdown("**因子看板**")
    
    # 定义样式函数：正负数颜色
    def style_value(val):
        if isinstance(val, (int, float)):
            if val > 0:
                return "color: red"
            elif val < 0:
                return "color: green"
        return ""
    
    # 构建样式，保持现有数值格式
    format_dict = {}
    numeric_columns = [
        "AnnualVolatility", "CumReturn", "AnnualReturn", 
        "MaxDrawdown", "SharpeRatio", "IR", "IC Mean"
    ]
    
    for col in numeric_columns:
        if col in table.columns:
            format_dict[col] = "{:.3%}"
    
    styled = table.style.format(format_dict, precision=3)
    
    # 应用正负颜色样式到数值列
    for col in numeric_columns:
        if col in table.columns:
            styled = styled.map(style_value, subset=[col])
    
    # 显示数据框
    st.dataframe(
        styled,
        column_config=column_config,
        width='stretch',
        hide_index=True,  # 隐藏索引
    )

def icon(x, class_=None):
    bi = f"bi bi-{x}"
    bi = bi + " " + class_ if class_ is not None else bi
    return f'<i class="{bi}"></i>'

def board_table():
    
    local_json_lottie("page/img/moon.json", height=200)
    st.header("因子看板")
    st.warning(
        f"""**Highlight**
        
1️⃣ 选择周期后,因子看板会自动更新.

2️⃣ 因子看板数据在每日23:00更新.

3️⃣ 主要用于监控因子的表现, 以及因子的趋势.

4️⃣ 因子看板数据来源于因子分析模块.
        """,
        icon="❗️"
    )
    test_df: pd.DataFrame = pd.read_pickle("data/factor_board.pkl")
    period = st.selectbox("选择周期", ("period_1", "period_5", "period_10"), index=0)
    slice_df = test_df.query("Period == @period")
    show_factor_board_table(slice_df)
