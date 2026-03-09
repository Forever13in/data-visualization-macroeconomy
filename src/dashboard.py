"""Dashboard controller module connecting UI with core modules."""
from typing import Dict, List, Optional, Tuple
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from .data_loader import load_dataset_by_name, get_available_datasets, get_dataset_info
from .data_processor import (
    load_tax_data, 
    load_gdp_data, 
    load_cpi_main, 
    get_dataset_by_name,
    get_available_processed_datasets
)
from .data_analysis import (
    get_summary_stats, 
    analyze_missing_values, 
    get_correlation_matrix, 
    detect_outliers,
    get_value_counts
)
from .visualization import (
    create_chart,
    create_correlation_heatmap
)


# Dataset type constants
DATASET_TAX = 'tax'
DATASET_GDP = 'gdp'
DATASET_CPI = 'cpi_main'
DATASET_OTHER = 'other'


def init_session_state():
    """Initialize Streamlit session state variables."""
    if 'dataset_name' not in st.session_state:
        st.session_state.dataset_name = None
    if 'df' not in st.session_state:
        st.session_state.df = None
    if 'dataset_type' not in st.session_state:
        st.session_state.dataset_type = None


def get_dataset_type(dataset_name: str) -> str:
    """Determine dataset type from filename."""
    name_lower = dataset_name.lower()
    if 'tax' in name_lower:
        return DATASET_TAX
    elif 'gdp' in name_lower:
        return DATASET_GDP
    elif 'cpi' in name_lower:
        return DATASET_CPI
    return DATASET_OTHER


def render_sidebar() -> Tuple[Optional[pd.DataFrame], Optional[str], str]:
    """
    Render the sidebar with dataset selector and controls.
    
    Returns:
        Tuple of (DataFrame, dataset_name, dataset_type)
    """
    st.sidebar.title("📊 数据控制")
    
    # Get processed datasets
    processed_datasets = get_available_processed_datasets()
    dataset_names = [d[0] for d in processed_datasets]
    
    # Also get any other CSV files
    other_datasets = [d for d in get_available_datasets() if d not in dataset_names]
    all_datasets = dataset_names + other_datasets
    
    if not all_datasets:
        st.sidebar.warning("No datasets found in data/ directory")
        return None, None, DATASET_OTHER
    
    # Dataset selector with descriptions
    dataset_display = {d[0]: f"{d[0]} - {d[1]}" for d in processed_datasets}
    dataset_display.update({d: d for d in other_datasets})
    
    dataset_name = st.sidebar.selectbox(
        "选择数据集",
        all_datasets,
        index=0,
        key='dataset_selector',
        format_func=lambda x: dataset_display.get(x, x)
    )
    
    # Determine dataset type and load accordingly
    dataset_type = get_dataset_type(dataset_name)
    
    if dataset_type == DATASET_TAX:
        df = load_tax_data()
    elif dataset_type == DATASET_GDP:
        df = load_gdp_data()
    elif dataset_type == DATASET_CPI:
        df = load_cpi_main()
    else:
        df = load_dataset_by_name(dataset_name)
    
    st.sidebar.divider()
    
    # Display dataset info
    st.sidebar.subheader("📁 数据集信息")
    info = get_dataset_info(df)
    
    st.sidebar.metric("记录数", f"{info['rows']:,}")
    st.sidebar.metric("字段数", info['columns'])
    
    # Show date range for time series data
    if dataset_type in [DATASET_TAX, DATASET_CPI] and 'date' in df.columns:
        date_range = f"{df['date'].min().strftime('%Y-%m')} 至 {df['date'].max().strftime('%Y-%m')}"
        st.sidebar.metric("时间范围", date_range)
    elif dataset_type == DATASET_GDP and 'year' in df.columns:
        year_range = f"{df['year'].min()} - {df['year'].max()}"
        st.sidebar.metric("年份范围", year_range)
    
    return df, dataset_name, dataset_type


def render_tax_dashboard(df: pd.DataFrame):
    """Render specialized dashboard for tax revenue data."""
    st.subheader("💰 财政税收月度分析")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    latest = df[df['date'] == df['date'].max()].iloc[0]
    total_2024 = df[df['date'].dt.year == 2024]['tax_revenue'].max()
    
    with col1:
        st.metric("最新月份", latest['date'].strftime('%Y年%m月'))
    with col2:
        st.metric("累计税收(亿元)", f"{latest['tax_revenue']:,.0f}")
    with col3:
        st.metric("同比增长(%)", f"{latest['tax_growth']:.1f}%")
    with col4:
        st.metric("2024年全年(亿元)", f"{total_2024:,.0f}")
    
    st.divider()
    
    # Time series chart
    st.subheader("📈 税收收入趋势")
    
    # Year filter
    years = sorted(df['date'].dt.year.unique())
    selected_years = st.multiselect(
        "选择年份",
        years,
        default=years[-3:],
        key='tax_year_filter'
    )
    
    if selected_years:
        filtered_df = df[df['date'].dt.year.isin(selected_years)]
        
        # Create line chart
        fig = go.Figure()
        
        for year in selected_years:
            year_data = filtered_df[filtered_df['date'].dt.year == year]
            fig.add_trace(go.Scatter(
                x=year_data['date'].dt.month,
                y=year_data['tax_revenue'],
                mode='lines+markers',
                name=f'{year}年',
                hovertemplate='月份: %{x}<br>税收: %{y:,.0f}亿元<extra></extra>'
            ))
        
        fig.update_layout(
            xaxis_title='月份',
            yaxis_title='累计税收(亿元)',
            hovermode='x unified',
            template='plotly_white',
            legend=dict(orientation='h', yanchor='bottom', y=1.02)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Growth rate chart
    st.subheader("📊 同比增长率")
    
    fig2 = go.Figure()
    fig2.add_trace(go.Bar(
        x=df['date'],
        y=df['tax_growth'],
        marker_color=df['tax_growth'].apply(lambda x: '#00CC96' if x >= 0 else '#EF553B')
    ))
    
    fig2.update_layout(
        xaxis_title='日期',
        yaxis_title='同比增长率(%)',
        template='plotly_white',
        showlegend=False
    )
    
    st.plotly_chart(fig2, use_container_width=True)
    
    # Data table
    st.divider()
    st.subheader("📋 详细数据")
    display_df = df.copy()
    display_df['日期'] = display_df['date'].dt.strftime('%Y年%m月')
    st.dataframe(
        display_df[['日期', 'tax_revenue', 'tax_growth']].tail(24),
        use_container_width=True,
        hide_index=True,
        column_config={
            'tax_revenue': st.column_config.NumberColumn('累计税收(亿元)', format='%.1f'),
            'tax_growth': st.column_config.NumberColumn('同比增长(%)', format='%.1f')
        }
    )


def render_gdp_dashboard(df: pd.DataFrame):
    """Render specialized dashboard for provincial GDP data."""
    st.subheader("🗺️ 省级GDP分析")
    
    # Year selector
    years = sorted(df['year'].unique())
    selected_year = st.selectbox("选择年份", years, index=len(years)-1)
    
    year_data = df[df['year'] == selected_year].sort_values('gdp', ascending=False)
    
    # Key metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("统计年份", selected_year)
    with col2:
        st.metric("省份数量", len(year_data))
    with col3:
        st.metric("全国GDP(亿元)", f"{year_data['gdp'].sum():,.0f}")
    
    st.divider()
    
    # Top 10 provinces bar chart
    st.subheader(f"🏆 {selected_year}年GDP前十省份")
    
    top10 = year_data.head(10)
    
    fig = px.bar(
        top10,
        x='gdp',
        y='province',
        orientation='h',
        color='gdp',
        color_continuous_scale='Blues',
        text='gdp'
    )
    
    fig.update_traces(texttemplate='%{text:,.0f}', textposition='outside')
    fig.update_layout(
        xaxis_title='GDP(亿元)',
        yaxis_title='',
        yaxis=dict(autorange='reversed'),
        template='plotly_white',
        showlegend=False,
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Province comparison over time
    st.subheader("📈 省份GDP变化趋势")
    
    # Province selector
    provinces = df['province'].unique()
    selected_provinces = st.multiselect(
        "选择省份",
        provinces,
        default=list(provinces[:5]),
        key='gdp_province_filter'
    )
    
    if selected_provinces:
        province_data = df[df['province'].isin(selected_provinces)]
        
        fig2 = px.line(
            province_data,
            x='year',
            y='gdp',
            color='province',
            markers=True
        )
        
        fig2.update_layout(
            xaxis_title='年份',
            yaxis_title='GDP(亿元)',
            template='plotly_white',
            legend=dict(orientation='h', yanchor='bottom', y=1.02)
        )
        
        st.plotly_chart(fig2, use_container_width=True)
    
    # Data table
    st.divider()
    st.subheader("📋 详细数据")
    st.dataframe(
        year_data[['province', 'gdp']].rename(columns={'province': '省份', 'gdp': 'GDP(亿元)'}),
        use_container_width=True,
        hide_index=True
    )


def render_cpi_dashboard(df: pd.DataFrame):
    """Render specialized dashboard for CPI data."""
    st.subheader("📊 CPI月度分析")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    latest = df[df['date'] == df['date'].max()].iloc[0]
    prev_month = df[df['date'] < df['date'].max()].iloc[-1]
    avg_cpi = df['cpi'].mean()
    
    with col1:
        st.metric("最新月份", latest['date'].strftime('%Y年%m月'))
    with col2:
        cpi_change = latest['cpi'] - 100
        st.metric("当月CPI", f"{latest['cpi']:.1f}", 
                  delta=f"{cpi_change:.1f}% (上年同月=100)")
    with col3:
        st.metric("环比变化", f"{latest['cpi'] - prev_month['cpi']:.1f}%")
    with col4:
        st.metric("平均CPI", f"{avg_cpi:.1f}")
    
    st.divider()
    
    # CPI trend chart
    st.subheader("📈 CPI变化趋势")
    
    # Add reference line at 100
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['cpi'],
        mode='lines+markers',
        name='CPI',
        line=dict(color='#636EFA'),
        hovertemplate='日期: %{x|%Y年%m月}<br>CPI: %{y:.1f}<extra></extra>'
    ))
    
    # Add 100 reference line
    fig.add_hline(
        y=100,
        line_dash='dash',
        line_color='gray',
        annotation_text='基准线(100)'
    )
    
    fig.update_layout(
        xaxis_title='日期',
        yaxis_title='CPI (上年同月=100)',
        template='plotly_white',
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # CPI distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 CPI分布")
        fig2 = px.histogram(df, x='cpi', nbins=20, color_discrete_sequence=['#636EFA'])
        fig2.add_vline(x=100, line_dash='dash', line_color='red')
        fig2.update_layout(template='plotly_white', showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)
    
    with col2:
        st.subheader("📊 月度统计")
        monthly_stats = df.groupby(df['date'].dt.month)['cpi'].agg(['mean', 'min', 'max']).reset_index()
        monthly_stats.columns = ['月份', '平均值', '最小值', '最大值']
        st.dataframe(monthly_stats, use_container_width=True, hide_index=True)
    
    # Data table
    st.divider()
    st.subheader("📋 详细数据")
    display_df = df.copy()
    display_df['日期'] = display_df['date'].dt.strftime('%Y年%m月')
    st.dataframe(
        display_df[['日期', 'cpi']].tail(24),
        use_container_width=True,
        hide_index=True,
        column_config={
            'cpi': st.column_config.NumberColumn('CPI', format='%.1f')
        }
    )


def render_data_tab(df: pd.DataFrame):
    """Render the Data Preview tab."""
    st.subheader("📋 数据预览")
    
    info = get_dataset_info(df)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("记录数", f"{info['rows']:,}")
    with col2:
        st.metric("字段数", info['columns'])
    with col3:
        st.metric("数值字段", len(info['numeric_columns']))
    with col4:
        st.metric("分类字段", len(info['categorical_columns']))
    
    st.divider()
    
    # Column types
    with st.expander("📑 字段类型", expanded=False):
        type_df = pd.DataFrame({
            '字段': info['column_names'],
            '类型': [info['column_types'][c] for c in info['column_names']]
        })
        st.dataframe(type_df, use_container_width=True, hide_index=True)
    
    # Data table
    st.subheader("📊 原始数据")
    
    rows_to_show = st.selectbox(
        "显示行数",
        [10, 25, 50, 100, 500],
        index=1,
        key='rows_display'
    )
    
    st.dataframe(
        df.head(rows_to_show),
        use_container_width=True,
        hide_index=True
    )


def render_analysis_tab(df: pd.DataFrame):
    """Render the Analysis tab."""
    st.subheader("📈 统计分析")
    
    stats_df = get_summary_stats(df)
    st.dataframe(stats_df, use_container_width=True)
    
    st.divider()
    
    st.subheader("❓ 缺失值分析")
    
    missing_df = analyze_missing_values(df)
    
    if missing_df['missing_count'].sum() > 0:
        st.dataframe(missing_df, use_container_width=True, hide_index=True)
    else:
        st.success("数据集中无缺失值!")
    
    st.divider()
    
    st.subheader("🎯 异常值检测")
    
    col1, col2 = st.columns(2)
    
    with col1:
        method = st.selectbox(
            "检测方法",
            ['iqr', 'zscore'],
            key='outlier_method'
        )
    
    with col2:
        threshold = st.slider(
            "阈值",
            min_value=1.0,
            max_value=5.0,
            value=1.5 if method == 'iqr' else 3.0,
            step=0.5,
            key='outlier_threshold'
        )
    
    outlier_df = detect_outliers(df, method=method, threshold=threshold)
    st.dataframe(outlier_df, use_container_width=True, hide_index=True)


def render_viz_tab(df: pd.DataFrame):
    """Render the Visualization tab for generic datasets."""
    st.subheader("🎨 交互式可视化")
    
    info = get_dataset_info(df)
    
    chart_type = st.selectbox(
        "选择图表类型",
        ['line', 'scatter', 'bar', 'histogram', 'box', 'pie'],
        key='chart_type'
    )
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        x_col = st.selectbox(
            "X轴",
            list(df.columns),
            key='x_axis'
        )
    
    y_col = None
    color_col = None
    
    if chart_type in ['line', 'scatter', 'bar', 'box', 'pie']:
        with col2:
            if chart_type == 'pie':
                y_options = info['numeric_columns'] if info['numeric_columns'] else list(df.columns)
                y_col = st.selectbox("数值", y_options, key='y_axis')
            else:
                y_col = st.selectbox("Y轴", ['Count'] + list(df.columns), key='y_axis')
    
    with col3:
        color_options = ['None'] + list(df.columns)
        color_sel = st.selectbox("颜色分组", color_options, key='color_by')
        color_col = None if color_sel == 'None' else color_sel
    
    try:
        if chart_type == 'histogram':
            fig = create_chart(chart_type, df, x=x_col, color=color_col, title=f"{x_col}分布")
        elif chart_type == 'box':
            fig = create_chart(
                chart_type, df,
                y=y_col if y_col != 'Count' else x_col,
                x=x_col if y_col != 'Count' else None,
                color=color_col,
                title="箱线图"
            )
        elif chart_type == 'bar' and y_col == 'Count':
            fig = create_chart(chart_type, df, x=x_col, color=color_col, title=f"{x_col}计数")
        elif chart_type == 'pie':
            pie_df = df.groupby(x_col).agg({y_col: 'sum'}).reset_index()
            fig = create_chart(chart_type, pie_df, x=x_col, y=y_col, title=f"{x_col}分布")
        else:
            fig = create_chart(
                chart_type, df,
                x=x_col,
                y=y_col if y_col != 'Count' else None,
                color=color_col,
                title=f"{chart_type.title()}图"
            )
        
        st.plotly_chart(fig, use_container_width=True)
        
    except Exception as e:
        st.error(f"创建图表时出错: {str(e)}")
        st.info("请尝试选择其他字段组合。")


def render_correlation_tab(df: pd.DataFrame):
    """Render the Correlation tab."""
    st.subheader("🔗 相关性分析")
    
    info = get_dataset_info(df)
    numeric_cols = info['numeric_columns']
    
    if len(numeric_cols) < 2:
        st.warning("需要至少2个数值字段进行相关性分析")
        return
    
    method = st.selectbox(
        "相关系数方法",
        ['pearson', 'kendall', 'spearman'],
        key='corr_method'
    )
    
    corr_matrix = get_correlation_matrix(df, method=method)
    
    st.subheader("🌡️ 相关性热力图")
    
    fig = create_correlation_heatmap(corr_matrix, title=f"{method.title()}相关性")
    st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    st.subheader("📊 相关系数矩阵")
    st.dataframe(corr_matrix, use_container_width=True)


def render_tabs(df: pd.DataFrame, dataset_type: str):
    """
    Render the main tab navigation based on dataset type.
    
    Args:
        df: pandas DataFrame to display
        dataset_type: Type of dataset (tax, gdp, cpi, or other)
    """
    if dataset_type == DATASET_TAX:
        render_tax_dashboard(df)
    elif dataset_type == DATASET_GDP:
        render_gdp_dashboard(df)
    elif dataset_type == DATASET_CPI:
        render_cpi_dashboard(df)
    else:
        # Generic dashboard for other datasets
        tab1, tab2, tab3, tab4 = st.tabs([
            "📊 数据预览",
            "📈 统计分析", 
            "🎨 可视化",
            "🔗 相关性"
        ])
        
        with tab1:
            render_data_tab(df)
        
        with tab2:
            render_analysis_tab(df)
        
        with tab3:
            render_viz_tab(df)
        
        with tab4:
            render_correlation_tab(df)
