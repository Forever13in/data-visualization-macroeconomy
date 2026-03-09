"""
经济数据分析平台
Interactive data analysis and visualization dashboard for Chinese economic data.

Run with: streamlit run app.py
"""
import streamlit as st
from src.dashboard import init_session_state, render_sidebar, render_tabs


def main():
    """Main entry point for the Streamlit application."""
    # Page configuration
    st.set_page_config(
        page_title="经济数据分析平台",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            'About': """
            ## 经济数据分析平台
            
            中国宏观经济数据可视化分析工具
            
            数据来源: 国家统计局
            技术栈: Streamlit, Pandas, Plotly
            """
        }
    )
    
    # Initialize session state
    init_session_state()
    
    # Main title
    st.title("📊 经济数据分析平台")
    st.markdown("### 宏观经济数据可视化分析")
    
    st.divider()
    
    # Render sidebar and get selected dataset
    df, dataset_name, dataset_type = render_sidebar()
    
    if df is not None:
        # Display dataset type indicator
        type_labels = {
            'tax': '💰 财政税收',
            'gdp': '🗺️ 省级GDP',
            'cpi_main': '📊 CPI指数',
            'other': '📁 其他数据'
        }
        st.info(f"当前数据集: **{dataset_name}** ({type_labels.get(dataset_type, '未知类型')})")
        st.divider()
        
        # Render appropriate dashboard based on dataset type
        render_tabs(df, dataset_type)
    else:
        st.info("👈 请从侧边栏选择数据集开始分析。")
        st.markdown("""
        ### 使用指南
        
        1. 从侧边栏下拉菜单选择数据集
        2. 根据数据类型自动显示相应的分析面板:
           - **财政税收**: 月度税收趋势、同比增长分析
           - **省级GDP**: 省份排名、年度对比
           - **CPI指数**: 价格指数趋势、分布分析
        
        ### 可用数据集
        
        | 数据集 | 说明 | 时间范围 |
        |--------|------|----------|
        | `tax_per_mon_2012A.csv` | 财政税收月度数据 | 2012-2025 |
        | `gdp_per_province.csv` | 省级GDP数据 | 2006-2025 |
        | `cpi_per_mon_2012A.csv` | CPI月度数据 | 2021-2025 |
        
        ### 数据来源
        
        所有数据来源于国家统计局官方网站。
        """)


if __name__ == "__main__":
    main()
